# US Stock Researcher - Technical Documentation

This document contains technical implementation details, environment configuration, and installation guide for the US Stock Research Assistant.

## Workflows

This skill supports **two complementary workflows**:

| Workflow | Description | Output |
|----------|-------------|--------|
| **A — SEC Filing Deep Research** | Institutional-grade fundamental research on 10-K / 10-Q / 8-K / 6-K / 20-F | `{TICKER}-Investment-Report-YYYY-MM-DD.md` (含 Layer Three 成长股评判) |
| **B — Weekly Stock News Summary** | Weekly recap: price, events, bullish/bearish, sector, market, next-week watchlist | `{TICKER}-weekly-{start}-to-{end}.md` |

Both workflows enforce a **mandatory structured citation system** (per `citation-and-reference-rules.md`):
1. Every conclusion-bearing sentence ends with `[N]` markers
2. Every report ends with a `## 参考文献` section listing all sources by 作者/机构 + 标题 + 平台 + YYYY-MM-DD + URL + 等级
3. Bidirectional consistency: no orphan `[N]` and no orphan reference

## Workflow A: Research Modes

| Mode | Description | Requirements |
|------|-------------|--------------|
| **Gemini Mode** | Uses Gemini Deep Research Agent for filing analysis and web search | GEMINI_API_KEY |
| **Claude Native Mode** | Uses Claude with 7-Phase Deep Research + Graph of Thoughts | WebSearch tool only |

### When to Use Each Mode

- **Gemini Mode**: Default when GEMINI_API_KEY is configured. Recommended for production use.
- **Claude Native Mode**: Use when no Gemini API key is available, or when you prefer Claude's native analysis with GoT multi-branch exploration.

Both modes produce a final report that includes a **mandatory growth-stock framework evaluation** section per `growth-stock-evaluation-framework.md` (14 core criteria + 10-don'ts veto checklist + final scoring) AND a mandatory `## 参考文献` section.

---

## Requirements

### Environment Variables

```bash
# Required for SEC EDGAR API
export SEC_EDGAR_COMPANY_NAME="YourCompany"
export SEC_EDGAR_EMAIL="your@email.com"

# Optional - only for Gemini Mode (Workflow A)
export GEMINI_API_KEY="your_gemini_api_key"
```

### Install Dependencies

```bash
pip3.11 install --user -r scripts/requirements.txt
```

**Note**: Python 3.11+ required. `yfinance` is needed for Workflow B price fetching. Gemini dependencies only needed if using Gemini Mode in Workflow A.

---

## Script Parameter Details

### download_sec_filings.py (Workflow A + B)

```bash
python3.11 scripts/download_sec_filings.py --help
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--ticker` | Stock ticker (required) | - |
| `--type` | Filing type: 10-K, 10-Q, 8-K, DEF 14A, 20-F, 6-K | 10-K |
| `--limit` | Max number of filings to download | 1 |
| `--output` | Output directory | `<project_root>/investment-research/{TICKER}/tmp/sec_filings` |
| `--no-clean` | Don't auto-clean | False |
| `--after` | Only download filings filed on or after YYYY-MM-DD | - |
| `--before` | Only download filings filed on or before YYYY-MM-DD | - |
| `--project-root` | Project root for default output path | cwd |

Workflow B usage example (download a week's worth of 8-K):
```bash
python3.11 scripts/download_sec_filings.py --ticker NVDA --type 8-K \
  --after 2026-04-13 --before 2026-04-19 --limit 10
```

### fetch_weekly_price.py (Workflow B)

```bash
python3.11 scripts/fetch_weekly_price.py --help
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--ticker` | Primary ticker (required) | - |
| `--start` / `--end` | Date window YYYY-MM-DD | last week's Mon–Fri ET |
| `--benchmarks` | Benchmark tickers (space-separated) | `^GSPC ^IXIC` |
| `--output` | Output JSON path (required for downstream analysis) | stdout |

Output JSON includes:
- Week open / high / low / close / change% / total volume / avg daily volume
- Daily OHLCV array
- 4-week prior reference volume + `volume_vs_4w_pct`
- For benchmarks: `excess_vs_primary_pct` (primary − benchmark)

### gemini_deep_research.py (Workflow A, Gemini Mode)

```bash
python3.11 scripts/gemini_deep_research.py --help
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input` | SEC filing file path (required) | - |
| `--prompt` | Analysis framework file path (required) | - |
| `--output-dir` | Output directory (required) | - |
| `--ticker` | Company ticker (required) | - |
| `--company` | Company name | Uses ticker |
| `--phase` | Execution phase: all, local, web | all |
| `--phase1-output` | Phase 1 output path (only needed when phase=web) | - |
| `--poll-interval` | Polling interval (seconds) | 30 |
| `--max-wait` | Maximum wait time (seconds) | 1800 |

#### Smart File Input Mode

The script automatically selects optimal processing method based on file token count:

- **Small files** (≤ 80,000 tokens / ~320KB): Pass directly via prompt, skip upload step, saves 15-30 seconds
- **Large files** (> 80,000 tokens): Upload to File Search Store, supports extra-long file analysis

Token estimation method: character count / 4 (simple estimation, no extra dependencies)

### clean_sec_filing.py (internal helper)

```bash
python3.11 scripts/clean_sec_filing.py --help
```

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input` | Input file path (required) | - |
| `--output` | Output file path | cleaned.txt in same directory |

---

## Technical Notes

### SEC File Cleaning

SEC EDGAR's `full-submission.txt` is in SGML format, containing:
- HTML tags (`<div>`, `<font>`, `<table>`, etc.)
- uuencode-encoded binary data (images, PDFs, etc.)
- XBRL data files

`clean_sec_filing.py` cleaning functions:
1. Remove uuencode-encoded binary data blocks
2. Extract plain text from HTML (preserve table structure)
3. Decode HTML entities (`&amp;` → `&`)
4. Extract hidden text (e.g., white small font data in slides)
5. Clean excess whitespace, optimize readability

Typical compression ratio: 90-99% (depends on image count)

### Two-Phase Prompt Design (Workflow A, Gemini Mode)

**Phase 1 Prompt (Local Filing)**:
- Conduct comprehensive deep analysis based on uploaded SEC filing
- Strictly output according to dynamically generated industry framework
- Draft Layer Three growth-stock criteria using filing-derived evidence; mark items requiring web verification as ❓
- Maintain a source ledger from page 1
- Extract 3-5 key questions requiring web verification at report end

**Phase 2 Prompt (Web Search)**:
- Competitor latest updates comparison (criterion 1, 11)
- Industry trend verification (criterion 1, 12)
- Management credibility cross-verification (criterion 8, 9, 14)
- Risk event search (don'ts 6, 10)
- Growth-stock soft signals: Glassdoor, Form 4 insider trading, NRR, R&D output (criteria 2, 3, 4, 7, 13, 14)
- Tag every found URL into the source ledger for `[N]` mapping

---

## Workflow A Details — Claude Native Mode

### 7-Phase Deep Research Process

Based on [Claude-Code-Deep-Research](https://github.com/AnkitClassicVision/Claude-Code-Deep-Research):

| Phase | Name | Description |
|-------|------|-------------|
| 1 | Question Scoping | Define analysis goals, download filing, init source ledger |
| 2 | Retrieval Planning | Identify industry, create 6-branch plan, map branches → 14 criteria + 10 don'ts |
| 3 | Iterative Querying | Execute GoT branches (filing + web); add every source to ledger |
| 4 | Source Triangulation | Cross-validate findings |
| 5 | Knowledge Synthesis | Aggregate into structured report (incl. mandatory Layer Three + `[N]` citations) |
| 6 | Quality Assurance | Chain-of-Verification + 14+10 coverage check + citation integrity |
| 7 | Output Packaging | Format, dump References from ledger, save report |

### Graph of Thoughts (GoT) Branches

| Branch | Focus | Method | Feeds Growth-Stock |
|--------|-------|--------|--------------------|
| A | Financial Data | Read filing directly | criteria 5, 6, 10, 13 |
| B | Competitive Landscape | WebSearch | criteria 1, 11 |
| C | Industry Trends | WebSearch | criteria 1, 12 |
| D | Management Verification | WebSearch | criteria 8, 9, 14 |
| E | Risk Assessment | WebSearch | don'ts 6, 10 |
| F | Growth-Stock Soft Signals (Glassdoor, Form 4, NRR, R&D output, succession plan) | WebSearch | criteria 2, 3, 4, 7, 14 |

### Key Differences from Gemini Mode

| Aspect | Gemini Mode | Claude Native Mode |
|--------|-------------|-------------------|
| API Requirement | GEMINI_API_KEY | None |
| Execution | Async polling (30s intervals) | Synchronous |
| Web Search | Gemini built-in | WebSearch tool |
| Research Depth | Single agent | GoT multi-branch (6 branches) |
| Context | Split (Gemini + Claude) | Unified (Claude only) |
| Citation Tracking | Captured in source ledger during integration | Source ledger maintained continuously since Phase 1 |

---

## Workflow B Details — Weekly Stock News Summary

### 5-Step Execution

| Step | Action | Tool / Script |
|------|--------|---------------|
| 1 | Parse inputs (ticker, time window, benchmarks) | — |
| 2 | Fetch price + volume + benchmark comparison | `scripts/fetch_weekly_price.py` |
| 3 | Pull week's 8-K filings (if any) | `scripts/download_sec_filings.py --type 8-K --after --before` |
| 4 | Multi-source news sweep (8 categories) via WebSearch | WebSearch matrix per `prompts/weekly-news-protocol.md` |
| 5 | Write 10-section report + self-check (citation + coverage) | per `weekly-news-framework.md` |

### Data Source Matrix (Workflow B)

| Category | Tier | Notes |
|----------|------|-------|
| Reuters / Bloomberg / WSJ / CNBC / Newswire | C | Required ≥ 1 query each |
| Analyst ratings (TipRanks / StreetInsider / direct bank reports) | B | Required ≥ 5 banks if earnings week |
| Earnings call transcripts (Seeking Alpha / Motley Fool / company IR) | B | Required if earnings week |
| X (Twitter) — 公司 / CEO / KOL | D | Required ≥ 1 query, supplementary only |
| YouTube — 财报回放 / CEO 访谈 / 分析师评论 | D | Required ≥ 1 query, supplementary only |
| 监管 / 诉讼 (SEC / FTC / DOJ / 国会 / 海外) | A–B | Always check |
| 三大指数 / 板块 ETF 资金流 / 宏观 / VIX / AAII / Fear-Greed | B | Required for §7 |
| 同行对比 (3 个核心同行) | C | Required for §6 |

### Coverage Rubric

8 dimensions × 0–3 each = max 24. Pass threshold ≥ 21 / 24:

- 价格 / 成交量数据完整
- 事件汇总数量
- 利好 / 利空对称分析
- 重大事件深度（如适用）
- 板块视角
- 大盘视角
- 下周关注点
- 引用完整性

### Workflow B Reference Documents

- **Framework**: `weekly-news-framework.md` — 10-section structure + coverage rubric
- **Protocol**: `prompts/weekly-news-protocol.md` — 5-step execution + WebSearch matrix templates
- **Citation rules**: `citation-and-reference-rules.md` — `[N]` + References enforcement (shared with Workflow A)

---

## Reference Documents

| Document | Purpose |
|----------|---------|
| `citation-and-reference-rules.md` | **MANDATORY** `[N]` inline + `## 参考文献` format spec for all reports |
| `financial-analysis-framework.md` | Workflow A base framework (Layer 0–3) |
| `growth-stock-evaluation-framework.md` | Workflow A mandatory Layer Three: 14 criteria + 10 don'ts |
| `industry-analysis-modules.md` | Industry-specific analysis modules |
| `markdown-formatter-rules.md` | Output cleanup rules (defers to citation rules for the final report) |
| `weekly-news-framework.md` | Workflow B 10-section structure + rubric |
| `prompts/claude-deep-research-protocol.md` | Workflow A Claude Native 7-phase guide |
| `prompts/report-merge-prompt.md` | Workflow A Gemini Phase 1 + Phase 2 integration |
| `prompts/weekly-news-protocol.md` | Workflow B 5-step execution protocol |

---

## Output Directory Structure Details

```
<project_root>/investment-research/
├── AAPL/
│   ├── tmp/
│   │   ├── sec_filings/
│   │   │   └── sec-edgar-filings/AAPL/10-K/
│   │   │       └── <accession-number>/
│   │   │           ├── full-submission.txt
│   │   │           └── cleaned.txt
│   │   ├── analysis-framework-2026-04-19.md
│   │   ├── phase1-2026-04-19.md
│   │   └── phase2-2026-04-19.md
│   ├── AAPL-Investment-Report-2026-04-19.md     # Workflow A: with Layer Three + References
│   └── weekly/
│       └── 2026-W16/
│           ├── price.json                        # Workflow B price data
│           ├── sources.md                        # Workflow B running source ledger
│           ├── 8k/                               # Workflow B optional 8-K dump
│           └── AAPL-weekly-2026-04-13-to-2026-04-17.md
└── TSM/
    └── ...
```

**Note**: The `investment-research/` directory is located at the project root, not within the skill folder.

---

## Final Report Layout (Workflow A, post-refactor)

Every final `*-Investment-Report-YYYY-MM-DD.md` must contain — in order:

1. Executive Summary (含成长股 14 条总分 + 十不原则触发数, 每条带 `[N]`)
2. Company Overview
3. Financial Analysis (Layer One)
4. Business Model & Moat (Layer Zero)
5. Valuation Analysis (Layer Two)
6. **成长股投资框架评判 (Layer Three) — MANDATORY**
   - 6.1 十四条核心标准评分表（每条证据列含 `[N]`）
   - 6.2 十不原则一票否决检查表（每条关键证据列含 `[N]`）
   - 6.3 总评与最终建议（结论附 `[N]`）
7. Industry-Specific Analysis
8. Risk Assessment
9. Management Assessment
10. Investment Recommendation (= MIN(Layer Two, Layer Three); 10-don'ts ⛔ forces 🔴)
11. **参考文献 (References) — MANDATORY LAST SECTION**

The integration step (`prompts/report-merge-prompt.md`) and Claude protocol (`prompts/claude-deep-research-protocol.md`) both enforce this structure.

---

## Final Report Layout (Workflow B)

Every final `*-weekly-{start}-to-{end}.md` must contain — in order, per `weekly-news-framework.md`:

1. 一周价格表现 (price + volume + benchmark comparison + tech read)
2. 本周事件汇总 (chronological table)
3. 利好分析 (with importance ratings)
4. 利空分析 (with importance ratings)
5. 重大事件深度分析 (财报场景下含分析师反应表)
6. 板块视角 (sector ETF + ≥ 3 peers + capital flows)
7. 大盘视角 (3 indices + macro events + sentiment indicators)
8. 下周关注点 (公司 / 行业 / 宏观 / 技术位)
9. 综合判断 (复盘 + 短期展望 + 持仓建议)
10. **参考文献 (References) — MANDATORY LAST SECTION**

Plus a **覆盖度自检** block (8 dimensions × 0–3 = max 24, pass ≥ 21).
