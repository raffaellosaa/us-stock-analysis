# Investment Research Report Integration Guide

## Integration Objective

Merge Phase 1 (SEC Filing Deep Analysis) and Phase 2 (Web Research Verification) into a complete investment research report with **mandatory structured citations** per `citation-and-reference-rules.md`.

---

## Core Principles

### 1. Content Completeness (Highest Priority)

- **Do not omit any key financial data** (revenue, profit, gross margin, guidance, etc.)
- **Do not omit any important risk warnings**
- **Retain all specific numbers and percentages**
- Better to be detailed than overly simplified

### 2. Smart Deduplication

- Only merge **completely duplicate** content (e.g., both reports mention the same competitor data)
- If two reports analyze the same topic from different angles, **keep both**
- When deduplicating, prioritize keeping the more detailed, data-supported version
- When deduplicating sources, also deduplicate citation `[N]` entries (same URL → same N)

### 3. Cross-Verification Presentation

- Present management statements from filings alongside web verification results
- Clearly mark verification results (✅ Verified / ⚠️ Questionable / ❓ Unable to Verify)
- Establish "Filing Discovery → Web Verification → Investment Conclusion" chain of reasoning
- Each verification row carries a `[N]` for the filing source and a `[M]` for the web source

### 4. Structured Output

- Reorganize sections logically, not just concatenate
- Ensure the report has a clear narrative thread
- Place investment conclusions in prominent positions

### 5. Mandatory Growth-Stock Framework Evaluation

- The integrated report **MUST** contain a dedicated section "成长股投资框架评判" (Growth-Stock Framework Evaluation), constructed strictly per `growth-stock-evaluation-framework.md`.
- Phase 1 will typically have draft content for many criteria; Phase 2 web research must be used to fill in items needing external evidence (Glassdoor, Form 4, analyst consensus, SEC EDGAR, market size, etc.).
- For any criterion still lacking evidence after merge, mark ❓ 信息不足 — never fabricate.
- The 10-don'ts checklist is **non-negotiable**: any single ⛔ trigger forces final recommendation = 🔴 回避, overriding both growth score and valuation conclusion.

### 6. Mandatory Citation System (per `citation-and-reference-rules.md`)

- Every conclusion-bearing sentence in the integrated report ends with `[N]` (or multiple `[N][M]`).
- Tables' "证据"或"来源"列 use `[N]` only (no inline URLs).
- The integrated report ends with a `## 参考文献` section listing all sources by their full metadata (作者/机构 + 标题 + 平台 + YYYY-MM-DD + URL + 等级).
- Source numbering starts at 1 and is sequential, by first-mention order.
- Bidirectional consistency: every `[N]` in body has a matching `[N]` in References, and vice versa.

---

## Output Structure

The integrated report should contain the following sections:

### 1. Executive Summary
- One-sentence investment thesis (with `[N]` for the supporting evidence)
- Investment rating (Strong Buy / Buy / Hold / Sell)
- 3-5 key finding highlights (each with `[N]`)
- Target price range (if available, with `[N]`)
- **Growth-stock framework headline**: 14-criteria total score + 10-don'ts trigger count

### 2. Company Overview
- Basic company information (from Phase 1, with `[N]`)
- Brief business model description

### 3. Financial Analysis
- **Fully retain all financial data from Phase 1**
- Revenue analysis (by business / region / customer) — table cells carry `[N]`
- Margin analysis (gross / operating / net) — `[N]` per cell
- Cash flow analysis — `[N]` per claim
- Balance sheet highlights — `[N]` per claim
- Management guidance and historical accuracy (from Phase 2, `[N]`)

### 4. Competitive Landscape
- Integrate competitor analysis from both reports (`[N]` per data point)
- Phase 1 filing competitive positioning + Phase 2 web latest updates
- Market share change trends

### 5. Risk Assessment
- Integrate risk analysis from both reports
- Mark cross-verification status for each risk
- Risk matrix (Probability × Impact) — `[N]` per evidence

### 6. Management Assessment
- Filing statements (Phase 1) vs Web verification (Phase 2) comparison table — both columns carry `[N]`
- Historical guidance accuracy analysis
- Management credibility score (feeds into Growth-Stock criterion 14)

### 7. Valuation Analysis
- Valuation data from Phase 2 (with `[N]`)
- PE / PB historical percentile
- Peer valuation comparison
- Analyst target price consensus (each analyst's PT carries `[N]` to its source report)

### 8. 成长股投资框架评判 (Growth-Stock Framework Evaluation) — MANDATORY

Strictly per `growth-stock-evaluation-framework.md`:

- **8.1 十四条核心标准评分表** — full 14-row table with 证据 / 判断逻辑 / 结论 / 置信度 columns; 每条"证据"必须含 `[N]`
- **8.2 十不原则一票否决检查表** — full 10-row checklist with 关键证据 ([N]) and ⛔ / ✅ for each
- **8.3 总评与最终建议**:
  - 14 条总得分 (XX.X / 100)
  - 十不原则触发数 (N / 10)
  - 本框架结论 (🟢 强烈推荐 / 🟢 推荐 / 🟡 观望 / 🔴 不建议 / 🔴 一票否决)
  - 与 Section 7 估值结论协调后的最终建议（带 `[N]`）
  - 信息不足条目自检

### 9. Investment Recommendation
- Final comprehensive investment rating = MIN(Section 7 valuation conclusion, Section 8 growth-stock conclusion)
- Any 10-don'ts ⛔ trigger forces 🔴
- Buy / Sell trigger conditions (each condition with `[N]`)
- Position sizing suggestion
- Key monitoring metrics (must include items marked ❓ in Section 8)

### 10. 参考文献 (References) — MANDATORY LAST SECTION

Per `citation-and-reference-rules.md` § 二:

```
## 参考文献

[1] 作者/机构. "标题". 平台. YYYY-MM-DD. https://... [来源等级A/B/C/D]
[2] ...
[3] ...
...
```

- Numbering 1, 2, 3, ... by first-mention order in body
- No content allowed after this section
- Same URL = same N (no duplicates)

---

## Citation Workflow During Merge

1. **Build Source Ledger**: While reading Phase 1 + Phase 2, maintain a running ledger:
   ```
   N | Title | Author | Platform | Date | URL | Tier
   1 | Form 10-K FY2024 | Apple Inc. | SEC EDGAR | 2024-11-01 | https://... | A
   2 | Q4 Earnings Call Transcript | Tim Cook | Seeking Alpha | 2024-10-31 | https://... | B
   ...
   ```
2. **Map Phase 1/2 raw bare-number footnotes**: e.g., `15% YoY 1.` → `15% YoY [1].` and ledger entry 1 = the SEC filing (per `markdown-formatter-rules.md` Rule 3).
3. **Add new N during merge**: any new fact added during integration gets a fresh N.
4. **Deduplicate**: if Phase 1 cites `[3]` and Phase 2 cites the same URL as `[7]`, collapse to one N (smaller).
5. **Output References section**: dump the deduplicated ledger as `## 参考文献` at the end.
6. **Self-check**: run the checklist in `citation-and-reference-rules.md` § 六.

---

## Cross-Verification Format Example

```markdown
### Management Statement Verification

| Statement | Source | Verification Result | Web Evidence |
|-----------|--------|---------------------|--------------|
| 30% revenue growth in 2026 | Q4 guidance [2] | ✅ Verified | Analyst consensus expects 28-32% [4] |
| Arizona fab yield on track | Management statement [2] | ✅ Exceeds expectations | Yield 4% above Taiwan domestic [9] |
| 2nm on-time production | Technology roadmap [1] | ✅ Verified | Apple iPhone 18 confirmed adoption [11] |
```

---

## Prohibited Actions

- ❌ Do not delete any financial numbers
- ❌ Do not delete any risk warnings
- ❌ Do not use "see original report" or similar omission expressions
- ❌ Do not over-summarize causing information loss
- ❌ Do not change the original meaning of data
- ❌ Do not add data not present in original reports
- ❌ Do not skip any of the 14 growth-stock criteria or 10 don'ts checks
- ❌ Do not mark a criterion ✅ without explicit, citable evidence
- ❌ Do not let valuation positivity override a 10-don'ts ⛔ trigger
- ❌ Do not delete Phase 1/2 evidence sources without first capturing them in the merged ledger
- ❌ Do not output the final report without `## 参考文献` section
- ❌ Do not allow orphan citations (`[N]` with no References entry) or orphan references (entry never cited in body)

---

## Integration Checklist

After completing integration, please confirm:

- [ ] All financial numbers from Phase 1 are retained
- [ ] All risk warnings from Phase 2 are included
- [ ] Competitor analysis integrates content from both reports
- [ ] Management statements are cross-referenced with web verification
- [ ] Report structure is clear with definitive investment conclusions
- [ ] No key information is omitted
- [ ] Section 8 includes the full 14-row scoring table with `[N]` evidence cited for every criterion
- [ ] Section 8 includes the full 10-row don'ts checklist with explicit ⛔ / ✅ verdicts and `[N]` evidence
- [ ] Final recommendation correctly applies the MIN(valuation, growth-stock) rule and the 10-don'ts veto
- [ ] All ❓ items are listed in the self-check section with proposed verification path
- [ ] Section 10 `## 参考文献` exists, is the last section, contains every cited source
- [ ] Bidirectional citation consistency checked (no orphans)
- [ ] All URLs are full (https://...) or marked as "无公开 URL"
- [ ] **Output is in Chinese (简体中文)**

---

## Language Requirement

**Output Language: Chinese (简体中文)**

The final integrated report must be written entirely in Chinese. This includes:
- All section titles and headings
- Analysis content and conclusions
- Investment recommendations
- Risk assessments
- Tables and data descriptions (numbers can remain in original format)
- 参考文献条目可以保留原文标题（中英混合允许，但平台名建议中英对照如 "华尔街日报 (WSJ)"）
