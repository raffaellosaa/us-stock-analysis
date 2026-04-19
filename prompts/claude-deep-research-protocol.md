# Claude Deep Research Protocol for Investment Analysis

Complete 7-phase execution guide with Graph of Thoughts (GoT) enhancement for institutional-grade financial analysis.

Based on [Claude-Code-Deep-Research](https://github.com/AnkitClassicVision/Claude-Code-Deep-Research) methodology.

---

## Overview

This protocol guides Claude through a systematic deep research process for analyzing SEC filings (10-K/10-Q) without requiring external APIs. It combines:

- **7-Phase Deep Research Process**: Structured methodology from question to final report
- **Graph of Thoughts (GoT)**: Multi-branch exploration for comprehensive coverage
- **WebSearch Integration**: Real-time verification of filing claims
- **Chain-of-Verification**: Quality assurance for hallucination prevention
- **Growth-Stock Framework Evaluation**: Mandatory final scoring per 14 criteria + 10 don'ts (see `growth-stock-evaluation-framework.md`)
- **Structured Citation System**: Mandatory `[N]` inline + `## 参考文献` section per `citation-and-reference-rules.md`

---

## Phase 1: Question Scoping

### Objective
Clarify the research question and define success criteria.

### Actions

1. **Parse User Request**
   - Extract ticker symbol (e.g., AAPL, TSLA)
   - Identify filing type (10-K annual / 10-Q quarterly / 6-K foreign)
   - Note any specific focus areas requested
   - Check if user specified a specific period (e.g., "2024 Q3", "FY2024", "最新")

2. **Determine Filing Period** (if not specified by user)

   If user did NOT specify a specific filing period, use WebSearch to find the latest filing:

   ```
   WebSearch: "{company_name} latest 10-K 10-Q SEC filing 2025"
   WebSearch: "{ticker} earnings report latest quarter"
   ```

   Inform user which period will be analyzed:
   > "根据搜索结果，{TICKER} 最新的 {10-K/10-Q} 财报是 {FY2024/2024 Q3}，将下载并分析该期财报。"

3. **Download SEC Filing**
   ```bash
   python3.11 scripts/download_sec_filings.py --ticker <TICKER> --type <10-K|10-Q|6-K> --limit 1
   ```

4. **Initialize Source Ledger**
   - Create an in-memory source ledger (or scratchpad) for tracking citations from this point forward
   - Schema: `N | Title | Author | Platform | Date | URL | Tier (A/B/C/D)`
   - Entry [1] is typically the SEC filing itself

5. **Define Output Format**
   - Investment research report in Chinese (简体中文)
   - Structure per `financial-analysis-framework.md`
   - **Mandatory final section**: 成长股投资框架评判 per `growth-stock-evaluation-framework.md`
   - **Mandatory citation system**: per `citation-and-reference-rules.md` (`[N]` + `## 参考文献`)
   - Save to `investment-research/{TICKER}/`

### Output
- Confirmed analysis scope with specific period identified
- Downloaded and cleaned filing at `tmp/sec_filings/cleaned.txt`
- Initialized source ledger with [1] = filing

---

## Phase 2: Retrieval Planning

### Objective
Break down the research question into actionable subtopics and create a research plan.

### Actions

1. **Read Filing Summary**
   - Read first 5000 characters of `cleaned.txt`
   - Identify company's main business and industry

2. **Select Industry Module**
   Based on identification, select from `industry-analysis-modules.md`:

   | Industry Type | Module |
   |---------------|--------|
   | Software/Internet/Cloud | Tech/TMT Module |
   | Banking/Insurance/Asset Management | Financial/Banking Module |
   | Retail/Consumer Goods/F&B | Consumer/Retail Module |
   | Pharma/Biotech/Healthcare | Pharma/Bio Module |
   | Machinery/Auto/Chemical | Industrial/Manufacturing Module |

3. **Generate Research Plan**
   Define 6 research branches for GoT exploration:

   - **Branch A**: Financial Data Analysis (filing-based) — feeds growth-stock criteria 5, 6, 10, 13
   - **Branch B**: Competitive Landscape (web research) — feeds criteria 1, 11
   - **Branch C**: Industry Trends (web research) — feeds criteria 1, 12
   - **Branch D**: Management Verification (web research) — feeds criteria 8, 9, 14
   - **Branch E**: Risk Factors (web research) — feeds 10-don'ts checks 6, 10
   - **Branch F**: Growth-Stock Soft Signals (web research) — feeds criteria 2, 3, 4, 7, 14 (Glassdoor, R&D output, NRR, sales motion, Form 4 insider trading, lawsuits)

4. **Map Branches to Growth-Stock Framework**

   Before executing branches, produce a mapping table that confirms every one of the 14 criteria and 10 don'ts has at least one branch responsible for sourcing its evidence. Any criterion without a planned source must be explicitly noted as "❓ likely insufficient — to be flagged in self-check".

### Output
- Industry classification
- Selected analysis modules
- 6-branch research plan
- Branch-to-criteria coverage map

---

## Phase 3: Iterative Querying (GoT Generate)

### Objective
Execute parallel research branches using GoT Generate operation; capture every source into the ledger.

### Research Branches Overview

| Branch | Method | Focus | WebSearch Query Pattern |
|--------|--------|-------|------------------------|
| A | Read filing | Financial data (revenue, margins, cash flow, balance sheet) | N/A |
| B | WebSearch | Competitive landscape | `"{company} competitors market share"` |
| C | WebSearch | Industry trends, TAM | `"{industry} TAM growth forecast"` |
| D | WebSearch | Management verification | `"{company} management guidance accuracy"`, `"{company} CEO succession plan"` |
| E | WebSearch | Risk factors | `"{company} lawsuit regulatory risk"` |
| F | WebSearch | Growth-stock soft signals | `"{company} Glassdoor rating"`, `"{ticker} insider selling Form 4"`, `"{company} R&D pipeline output"`, `"{company} NRR net revenue retention"` |

**For detailed output templates, see:** `got-research-templates.md`

### Branch Execution Guidelines

1. **Branch A (Financial)**: Analyze filing directly, extract all financial metrics; tag every metric with the growth-stock criterion it supports.
2. **Branch B–F (Web Research)**: Execute 3–5 WebSearch queries per branch, collect sources with citation.
3. Each branch should produce a self-contained analysis with sources cited and an explicit list of which growth-stock criteria / don'ts items it supplied evidence for.
4. **Source Ledger Maintenance**: Every WebSearch result that yields usable evidence must be added to the source ledger immediately:
   - Get a fresh `N` for new URL; reuse existing `N` for already-seen URL
   - Capture: title, author/publisher, URL, publish date (if visible), tier (A–D)
   - In-branch analyses use `[N]` inline rather than full URLs

### Branch F Specifics — Growth-Stock Soft Signals

Required minimum queries per company:
- `"{company} Glassdoor rating reviews"` → criterion 7
- `"{ticker} Form 4 insider trading {year}"` → criterion 14
- `"{company} CEO succession plan executive turnover"` → criteria 8, 9
- `"{company} R&D output new product pipeline {year}"` → criterion 3
- `"{company} net revenue retention NRR customer churn"` → criterion 4
- `"{company} share dilution stock based compensation history"` → criterion 13
- `"{company} SEC enforcement restatement"` → criterion 14, don't 1

---

## Phase 4: Source Triangulation (GoT Score + KeepBestN)

### Objective
Evaluate information quality and cross-validate findings.

### GoT Scoring Criteria (0-10)

| Criterion | Weight | Description |
|-----------|--------|-------------|
| Source Authority | 30% | SEC filing > Analyst reports > News > Blogs |
| Recency | 20% | Information from last 12 months preferred |
| Specificity | 25% | Specific numbers/data > General statements |
| Corroboration | 25% | Multiple sources confirm claim |

### Cross-Validation Process

For each key claim from the filing:

1. **Extract Claim**: Quote the specific statement from 10-K/10-Q
2. **Search Evidence**: Use WebSearch to find supporting/contradicting evidence
3. **Mark Status**:
   - ✅ **Verified**: Multiple credible sources confirm
   - ⚠️ **Questionable**: Contradicting evidence found
   - ❓ **Unable to Verify**: Insufficient external data
4. **Cite Both Sides**: filing claim cites `[N]` to filing; web evidence cites `[M]` to web source

### Verification Table Template

| Filing Claim | Source | Verification Status | Web Evidence |
|--------------|--------|---------------------|--------------|
| "Revenue grew 30% YoY" [1] | 10-K p.45 | ✅ Verified | Analyst consensus confirms [4] |
| "Market leader in segment X" [1] | MD&A | ⚠️ Questionable | Competitor claims same [7] |
| "New product launch Q2" [1] | Forward-looking | ❓ Unable to Verify | No external confirmation |

### Output
- Scored research branches
- Verification status for key claims
- Identified contradictions to address
- Updated source ledger with all verification sources

---

## Phase 5: Knowledge Synthesis (GoT Aggregate)

### Objective
Synthesize findings into a structured investment report — with mandatory `[N]` citations on every conclusion and a final `## 参考文献` section.

### Report Structure (per financial-analysis-framework.md + growth-stock-evaluation-framework.md + citation-and-reference-rules.md)

#### Executive Summary
- One-sentence investment thesis [N]
- Investment rating: 🟢 Buy / 🟡 Hold / 🔴 Sell
- 3-5 key findings, each with `[N]`
- **Growth-stock framework headline**: 14-criteria total score + 10-don'ts trigger count

#### Layer Zero: Business Model & Moat
- Revenue structure breakdown (table format with 来源 column carrying `[N]`)
- Business trend analysis
- Competitive positioning

#### Layer One: Financial Quality
- GAAP vs Non-GAAP reconciliation
- Cash flow quality assessment
- Balance sheet health scorecard (cell-level `[N]`)

#### Layer Two: Valuation
- Growth sustainability scenarios (Bull/Base/Bear) — `[N]` per scenario assumption
- Peer valuation comparison
- PEG analysis

#### Layer Three: 成长股投资框架评判 — MANDATORY

Strictly per `growth-stock-evaluation-framework.md`:

- **3.1 十四条核心标准评分表** — full 14-row table; for each row provide:
  - 证据 with `[N]` citing Branch A filing or Branches B–F web sources
  - 判断逻辑 (one sentence)
  - 结论 (✅ / 🟡 / 🔴 / ❓)
  - 置信度 (高 / 中 / 低)
- **3.2 十不原则一票否决检查表** — full 10-row checklist; explicit ⛔ / ✅ for each, 关键证据列 with `[N]`
- **3.3 总评与最终建议**:
  - 14 条总得分 (XX.X / 100)
  - 十不原则触发数 (N / 10)
  - 本框架结论 (🟢 强烈推荐 / 🟢 推荐 / 🟡 观望 / 🔴 不建议 / 🔴 一票否决)
  - 与 Layer Two 估值结论协调结论 (一句话, with `[N]`)
  - 信息不足条目自检清单
- **3.4 数据缺失说明**：列出本轮无法取证的条目并提出后续验证路径

#### Industry-Specific Analysis
- Apply selected industry module metrics

#### Investment Decision Memo
- Investment Thesis (The Thesis) [N][M]
- Key Risks (The Pre-Mortem) — each risk with `[N]`
- Research Quality Self-Check (含 growth-stock ❓ items + citation coverage stats)
- Final Rating = MIN(Layer Two valuation rating, Layer Three growth-stock rating); 10-don'ts ⛔ forces 🔴

#### 参考文献 (References) — MANDATORY LAST SECTION
- Per `citation-and-reference-rules.md` § 二
- Numbered 1, 2, 3, ..., by first-mention order
- Each entry: `[N] 作者/机构. "标题". 平台. YYYY-MM-DD. URL [tier]`
- No content allowed after this section

### Integration Rules

1. **Preserve All Data**: Never omit financial numbers
2. **Show Verification**: Include verification status for claims with both `[N]` (filing) and `[M]` (web) where applicable
3. **Cite Sources**: Reference filing page numbers and web sources via `[N]`
4. **Acknowledge Gaps**: Note information that couldn't be verified
5. **Never skip the 14 criteria or 10 don'ts**: missing data → mark ❓, do not omit row
6. **Never let valuation override a 10-don'ts ⛔**
7. **Build References from ledger**: dump deduplicated source ledger as final `## 参考文献`

### Output
- Draft investment report following framework structure with mandatory Layer Three section + `## 参考文献`

---

## Phase 6: Quality Assurance (GoT Refine + Chain-of-Verification)

### Objective
Verify accuracy, eliminate hallucinations, and verify citation integrity.

### Chain-of-Verification Process

1. **Claim Extraction**: List all factual claims in report
2. **Source Check**: Verify each claim has a traceable `[N]` and the corresponding entry exists in `## 参考文献`
3. **Number Validation**: Cross-check all numbers against filing
4. **Consistency Check**: Ensure no contradictions within report
5. **Gap Acknowledgment**: Mark any unverified claims
6. **Growth-Stock Coverage Check**: Confirm all 14 criteria + 10 don'ts have an explicit verdict (✅ / 🟡 / 🔴 / ❓ for criteria; ⛔ / ✅ for don'ts) and each has a `[N]` evidence
7. **Citation Integrity Check** (per `citation-and-reference-rules.md` § 六):
   - No orphan `[N]` (cited but missing from References)
   - No orphan reference (in References but never cited in body)
   - Sequential numbering 1, 2, 3, ... no gaps
   - Each entry has full URL or "无公开 URL" marker
   - `[N]` markers use square brackets, not bare numbers
   - Multi-citations use `[3][7]` not `[3, 7]` or `[3-7]`

### Quality Checklist

- [ ] Every financial number matches source document
- [ ] All percentages correctly calculated
- [ ] Revenue/profit figures use consistent units (Billion / Million)
- [ ] Verification status shown for key claims
- [ ] No claims without `[N]` sources
- [ ] Contradictions explained
- [ ] Limitations acknowledged
- [ ] Layer Three contains all 14 criteria rows with 4 columns + `[N]` in 证据
- [ ] Layer Three contains all 10 don'ts rows with explicit ⛔ / ✅ + `[N]` in 关键证据
- [ ] Final rating correctly applies MIN(valuation, growth-stock) rule and 10-don'ts veto
- [ ] All ❓ criterion items echoed in Research Quality Self-Check
- [ ] `## 参考文献` section exists, is the last section, has bidirectional consistency with body `[N]` markers

### Hallucination Prevention

**Red Flags to Check**:
- Numbers not found in filing
- Competitor data without web source `[N]`
- Future predictions presented as facts
- Industry statistics without citation
- Growth-stock criterion marked ✅ without explicit cited `[N]` evidence
- 10-don'ts item marked ✅ without checking the underlying criterion
- Conclusion sentence with no `[N]`
- `[N]` pointing to a missing entry

**Fix Protocol**:
1. If number unverifiable → Remove or mark as "unverified"
2. If claim contradicted → Present both perspectives
3. If source unclear → Add "Source needed" note and remove from `[N]` ledger
4. If criterion lacks evidence → downgrade to ❓ 信息不足 and add to self-check
5. If 10-don'ts trigger detected → force final rating 🔴 regardless of other scores
6. If orphan `[N]` → either find/add the source or remove the claim
7. If orphan reference → either cite it in body or remove from References

### Output
- Quality-verified report
- Verification checklist completed
- Citation integrity passed

---

## Phase 7: Output Packaging

### Objective
Format and deliver the final report.

### Formatting Rules

**Apply rules from `markdown-formatter-rules.md`** — note that for the **final** report:
- Rule 1 (remove Gemini's bottom auto-citation block) does NOT apply to your own structured `## 参考文献` section
- Rule 2 (remove "Data source:" lines) applies — those were Gemini's malformed cells, not yours
- Rule 3 (convert bare-number footnotes to `[N]`) — by Phase 6 you should already be using `[N]`
- Rule 4 — formula formatting
- Rule 5 — verify final citation block (you've just done this in Phase 6)

**Do NOT** strip the in-row 证据来源 column inside the Layer Three growth-stock tables — that evidence is part of the structured output.

**Do NOT** remove the final `## 参考文献` section — it is mandatory.

### File Output

Save to: `<project_root>/investment-research/{TICKER}/{TICKER}-Investment-Report-YYYY-MM-DD.md`

### Output Language

**All content must be in Chinese (简体中文)**. References entries may keep original-language titles.

---

## Quick Reference: GoT Operations

| Operation | When to Use | Example |
|-----------|-------------|---------|
| Generate(k) | Phase 3: Create k research branches | Generate 6 parallel research paths |
| Score | Phase 4: Evaluate information quality | Rate each source 0-10 |
| KeepBestN(n) | Phase 4: Retain top findings | Keep top 3 sources per topic |
| Aggregate | Phase 5: Merge branches | Combine all findings into report (with `[N]`) |
| Refine | Phase 6: Improve quality | Fix errors, add missing sources, verify citation integrity |

---

## Execution Checklist

- [ ] Phase 1: Question scoped, filing downloaded, source ledger initialized with [1]
- [ ] Phase 2: Industry identified, 6-branch plan created with criteria coverage map
- [ ] Phase 3: All 6 branches researched, ledger updated with each new source
- [ ] Phase 4: Sources scored, claims verified
- [ ] Phase 5: Report synthesized per framework, including mandatory Layer Three and `## 参考文献`
- [ ] Phase 6: Quality checks passed, including 14+10 coverage and citation integrity
- [ ] Phase 7: Formatted and saved

---

## Source Quality Ratings

| Rating | Description | Examples |
|--------|-------------|----------|
| **A** | Primary regulatory documents | SEC filings, audit reports |
| **B** | Professional analysis | Analyst reports, earnings calls |
| **C** | Quality journalism | WSJ, Bloomberg, Reuters, CNBC |
| **D** | General news | Industry news, company press releases, Glassdoor (for employee sentiment only) |
| **E** | Unverified | Social media, forums, speculation |

Always prefer A/B sources. Use C/D for supplementary context (Glassdoor is acceptable D-tier evidence specifically for criterion 7). Avoid E sources for core conclusions.

Each `[N]` entry in `## 参考文献` should include its tier label `[A]`/`[B]`/`[C]`/`[D]` at the end of the line.
