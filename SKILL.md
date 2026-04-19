---
name: us-stock-researcher
description: US Stock Investment Research Assistant. Two workflows. (A) SEC 10-K/10-Q deep research via Gemini Deep Research or Claude Native (7-Phase + GoT) — final report MUST include the growth-stock framework evaluation (14 criteria + 10 don'ts). (B) Weekly stock news summary — covers price action, events, bullish/bearish analysis, sector + market view, and analyst reactions when earnings drop. Both workflows MUST cite every conclusion with [N] markers and end with a `## 参考文献` section per citation-and-reference-rules.md.
allowed-tools: Read, Write, WebSearch, Bash(python3.11:*)
---

# US Stock Researcher

Institutional-grade US stock research with two workflows that share the same citation discipline:

- **Workflow A — SEC Filing Deep Research** (10-K / 10-Q / 6-K / 20-F): institutional-grade fundamental analysis with mandatory **Layer Three Growth-Stock Evaluation** (14 criteria + 10 don'ts).
- **Workflow B — Weekly Stock News Summary**: weekly price action, event timeline, bullish/bearish breakdown, deep-dive on big events (财报场景下的分析师反应), 板块视角, 大盘视角, 下周关注点.

**Mandatory output requirements (BOTH workflows)**:
1. Every conclusion-bearing sentence must end with `[N]` references (per `citation-and-reference-rules.md`).
2. Every report ends with a `## 参考文献` section listing all sources by 作者/机构 + 标题 + 平台 + YYYY-MM-DD + URL + 等级.
3. Bidirectional consistency: no orphan `[N]` and no orphan reference.
4. Workflow A reports additionally produce a dedicated section "成长股投资框架评判" per `growth-stock-evaluation-framework.md`.

---

## Workflow Selection

| Trigger | Use |
| :--- | :--- |
| "Analyze AAPL 10-K" / "research MSFT filing" / "财报深度研究" | **Workflow A** |
| "AAPL 上周新闻总结" / "weekly summary" / "周报" / "past week price + news" | **Workflow B** |

If user request is ambiguous, ask which workflow they want.

---

## Workflow A: SEC Filing Deep Research

### Research Mode Selection

| Mode | When to Use | Requirements |
|------|-------------|--------------|
| **Gemini Mode** | Default when GEMINI_API_KEY is configured | GEMINI_API_KEY environment variable |
| **Claude Native Mode** | When no Gemini API or user requests | WebSearch tool access |

### Path Variables

- `<project_root>`: The user's current working directory (where the agent session started). All output files go here.
- `<skill_dir>`: The directory containing this SKILL.md file. Use absolute paths.

**Always use absolute paths when running scripts. Never `cd` into the skill directory.**

### A.Step 1: Determine Filing Period

If user did NOT specify a period, use WebSearch to find the latest filing:
```
WebSearch: "{company_name} latest 10-K 10-Q SEC filing"
```

**Always analyze the MOST RECENT filing by date, regardless of type.** Inform user: "根据搜索，{TICKER} 最新的财报是 {10-K/10-Q}（截至 {period}），将分析该期财报"

### A.Step 2: Download Filing

```bash
python3.11 <skill_dir>/scripts/download_sec_filings.py --ticker <TICKER> --type <10-K|10-Q|6-K> --limit 1 --project-root <project_root>
```

Output: `<project_root>/investment-research/{TICKER}/tmp/sec_filings/cleaned.txt`

### A.Step 3: Dynamic Framework Generation

1. Read first 5000 characters of filing
2. Identify company industry
3. Select modules from `<skill_dir>/industry-analysis-modules.md`
4. Merge with `<skill_dir>/financial-analysis-framework.md`
5. **Append** the full text of `<skill_dir>/growth-stock-evaluation-framework.md` (so the analyzer has the 14-criteria + 10-don'ts rubric inline; required because Layer Three is mandatory)
6. **Append** the full text of `<skill_dir>/citation-and-reference-rules.md` (so the analyzer applies `[N]` + References discipline)
7. Save to `<project_root>/investment-research/<TICKER>/tmp/analysis-framework-YYYY-MM-DD.md`

### A.Step 4: Execute Deep Research

**Gemini Mode (full two-phase analysis):**
```bash
python3.11 <skill_dir>/scripts/gemini_deep_research.py \
  --input <project_root>/investment-research/<TICKER>/tmp/sec_filings/cleaned.txt \
  --prompt <project_root>/investment-research/<TICKER>/tmp/analysis-framework-YYYY-MM-DD.md \
  --output-dir <project_root>/investment-research/<TICKER> \
  --ticker <TICKER> \
  --company <Company Name> \
  --phase all
```

(`--phase` accepts only `all`, `local`, `web`. Do NOT use `1` or `2`.)

**Claude Native Mode:** Follow `<skill_dir>/prompts/claude-deep-research-protocol.md` for complete 7-phase execution. The protocol includes Branch F (Growth-Stock Soft Signals) for Glassdoor / Form 4 / NRR / R&D output / succession-plan evidence, and a global source ledger that becomes the final `## 参考文献`.

### A.Step 5: Format and Save

1. Merge Phase 1 + Phase 2 per `<skill_dir>/prompts/report-merge-prompt.md` (mandatory Section 8 = 成长股投资框架评判, mandatory Section 10 = 参考文献).
2. Apply formatting rules from `<skill_dir>/markdown-formatter-rules.md` (clean Gemini's malformed bare-number footnotes, but **keep** the structured `[N]` + References per citation rules).
3. Run citation self-check (`citation-and-reference-rules.md` § 六).
4. Save to `<project_root>/investment-research/{TICKER}/{TICKER}-Investment-Report-YYYY-MM-DD.md`.

**Final-rating rule**: `Final Rating = MIN(Layer Two valuation rating, Layer Three growth-stock rating)`. Any 10-don'ts ⛔ trigger forces 🔴 regardless of all other scores.

### A. Final Report Section Order

1. Executive Summary (with growth-stock headline: 14 总分 + 10-don'ts 触发数)
2. Company Overview
3. Financial Analysis (Layer One)
4. Business Model & Moat (Layer Zero)
5. Valuation Analysis (Layer Two)
6. **成长股投资框架评判 (Layer Three)** — MANDATORY
7. Industry-Specific Analysis
8. Risk Assessment
9. Management Assessment
10. Investment Recommendation (= MIN(Layer Two, Layer Three); 10-don'ts ⛔ forces 🔴)
11. **参考文献 (References)** — MANDATORY LAST SECTION

---

## Workflow B: Weekly Stock News Summary

### B.Step 1: Parse Inputs

- `ticker` (required)
- Time window (default: previous Mon–Fri ET; ISO week label `YYYY-Www`)
- Optional benchmarks (default: `^GSPC ^IXIC` + sector ETF)

### B.Step 2: Fetch Price + Volume

```bash
python3.11 <skill_dir>/scripts/fetch_weekly_price.py \
  --ticker <TICKER> \
  --start <YYYY-MM-DD> \
  --end <YYYY-MM-DD> \
  --benchmarks ^GSPC ^IXIC <SECTOR_ETF> \
  --output <project_root>/investment-research/<TICKER>/weekly/<YYYY-WW>/price.json
```

Sector ETF mapping (use WebSearch `"{TICKER} GICS sector ETF"` if unsure):
- Tech / Semis / Software → `XLK` or `SOXX`
- Communication / Internet → `XLC` or `FDN`
- Health Care → `XLV` or `IBB`
- Financials → `XLF`
- Energy → `XLE`
- Consumer Staples / Discretionary → `XLP` / `XLY`
- Industrials / Materials / Real Estate / Utilities → `XLI` / `XLB` / `XLRE` / `XLU`

### B.Step 3: Pull Week's 8-K Filings (if any)

```bash
python3.11 <skill_dir>/scripts/download_sec_filings.py \
  --ticker <TICKER> \
  --type 8-K \
  --after <YYYY-MM-DD> \
  --before <YYYY-MM-DD> \
  --limit 10 \
  --project-root <project_root>
```

### B.Step 4: Multi-Source News Sweep (WebSearch matrix)

Follow `<skill_dir>/prompts/weekly-news-protocol.md` § Step 2. Required source categories:

| Category | Tier | Notes |
| :--- | :---: | :--- |
| Reuters / Bloomberg / WSJ / CNBC / Newswire | C | Required: ≥ 1 query each |
| Analyst ratings (TipRanks / StreetInsider / direct bank reports) | B | Required: ≥ 5 banks if earnings week |
| Earnings call transcripts (Seeking Alpha / Motley Fool / company IR) | B | Required if earnings week |
| X (Twitter) — 公司 / CEO / KOL | D | Required: ≥ 1 query, evidence-tier D only |
| YouTube — 财报回放 / CEO 访谈 / 分析师评论 | D | Required: ≥ 1 query, evidence-tier D only |
| 监管 / 诉讼 (SEC / FTC / DOJ / 国会 / 海外监管) | A–B | Always check |
| 三大指数 / 板块 ETF 资金流 / 宏观事件 / 情绪指标 (VIX / AAII / Fear-Greed) | B | Required for §7 |
| 同行对比 (3 个核心同行) | C | Required for §6 |

Maintain a source ledger throughout (`tmp/weekly/<TICKER>/<YYYY-WW>/sources.md`).

### B.Step 5: Write the Report

Strictly per `<skill_dir>/weekly-news-framework.md` § 四 — 10 sections, every conclusion ends with `[N]`, ends with `## 参考文献`.

Output path:
```
<project_root>/investment-research/<TICKER>/weekly/<YYYY-WW>/<TICKER>-weekly-<YYYY-MM-DD>-to-<YYYY-MM-DD>.md
```

### B.Step 6: Self-Check

- Citation integrity per `citation-and-reference-rules.md` § 六.
- Coverage rubric per `weekly-news-framework.md` § 六. Pass threshold: ≥ 21 / 24 across 8 dimensions.
- If any new event would trigger the Workflow A "10 不原则" (e.g. SEC enforcement, large insider sells), flag in Section 9.3 and recommend re-running Workflow A.

---

## Reference Documents

| Document | Purpose |
|----------|---------|
| [citation-and-reference-rules.md](citation-and-reference-rules.md) | **MANDATORY** `[N]` inline + `## 参考文献` format spec for all reports |
| [financial-analysis-framework.md](financial-analysis-framework.md) | Workflow A base framework (Layer 0–3, with Layer Three referencing growth-stock rubric) |
| [growth-stock-evaluation-framework.md](growth-stock-evaluation-framework.md) | **Mandatory** 14 criteria + 10 don'ts rubric, scoring rules, output templates |
| [industry-analysis-modules.md](industry-analysis-modules.md) | Industry-specific analysis modules |
| [markdown-formatter-rules.md](markdown-formatter-rules.md) | Report formatting rules (defers to citation rules for the final report) |
| [weekly-news-framework.md](weekly-news-framework.md) | Workflow B 10-section structure + coverage rubric |
| [prompts/claude-deep-research-protocol.md](prompts/claude-deep-research-protocol.md) | Workflow A Claude Native 7-phase guide (6 GoT branches + citation tracking) |
| [prompts/report-merge-prompt.md](prompts/report-merge-prompt.md) | Workflow A Gemini Phase 1 + Phase 2 integration rules |
| [prompts/weekly-news-protocol.md](prompts/weekly-news-protocol.md) | Workflow B 5-step execution protocol |

---

## Output Locations

```
<project_root>/investment-research/{TICKER}/
├── tmp/
│   ├── sec_filings/cleaned.txt
│   ├── analysis-framework-YYYY-MM-DD.md
│   ├── phase1-YYYY-MM-DD.md            # Workflow A Gemini local-phase output
│   └── phase2-YYYY-MM-DD.md            # Workflow A Gemini web-phase output
├── {TICKER}-Investment-Report-YYYY-MM-DD.md   # Workflow A final (with Layer Three + References)
└── weekly/
    └── {YYYY-WW}/
        ├── price.json                   # Workflow B price data
        ├── sources.md                   # Workflow B running source ledger
        ├── 8k/                          # Workflow B optional 8-K dump
        └── {TICKER}-weekly-{start}-to-{end}.md   # Workflow B final report
```

---

## Usage Examples

**Workflow A**:
- "Analyze AAPL's latest 10-K annual report"
- "Deep research MSFT's 10-K filing"
- "Analyze JPM's latest annual report" (auto-selects Financial module)
- "Research PFE's financial report" (auto-selects Pharma module)

**Workflow B**:
- "NVDA 上周新闻总结"
- "Generate a weekly summary for TSLA covering 2026-04-13 to 2026-04-17"
- "帮我写一份 META 周报，重点看这周财报和分析师反应"
- "AAPL weekly news + price recap"
