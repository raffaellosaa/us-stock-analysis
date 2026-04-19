# Financial Report Markdown Formatting Rules

## Objective

Format the **final integrated report** to be clean and readable, while preserving the **structured citation system** defined in `citation-and-reference-rules.md`.

> **重要**：本文件的"删引用"规则**仅适用于** Gemini Phase 1 / Phase 2 原始输出中那种乱码式裸数字（句末浮空的 `1`、`Data source:` 行等）。最终交付报告必须按 `citation-and-reference-rules.md` 重新构建 `[N]` 引用 + `## 参考文献` 节，**不得删除**。

---

## Rule 1: Remove Gemini's Bottom Auto-Citation Block (Phase 1/2 Cleanup Only)

**适用阶段**：仅清理 Phase 1 / Phase 2 的中间 markdown，**不适用于最终报告**。

**Target**: Delete the references/citations section that Gemini auto-appends at the bottom of Phase 1/2 raw outputs.

**Identification Markers**:
- Section title contains: "References", "Citations", "Works Cited", "数据来源", etc.
- Located at the document end of Phase 1/2 raw outputs
- Contains numbered citation list with no proper URL formatting

**Action**: Delete only when consolidating into the final report — and only the malformed Gemini auto-citation. The final report MUST then have a properly-formatted `## 参考文献` section per `citation-and-reference-rules.md`, built from the source metadata captured during research.

**❌ NEVER do this on the final integrated report.**

---

## Rule 2: Remove "Data source:" Inline Lines

**适用阶段**：所有阶段。

**Target**: Delete "Data source:" / "Source:" explanation lines that Gemini drops after tables.

**Identification Patterns**:
- `Data source: 1 (P.4, P.9, P.13, P.14)`
- `Data source: Based on 1 (P.4, P.9, P.13, P.14) and 1 (P.18) compilation.`
- `Source: Industry report 7.`

**Action**: Delete the entire line. The information must be preserved as proper `[N]` citations in cell-level "证据"列 or sentence-level inline citations per `citation-and-reference-rules.md`.

---

## Rule 3: Convert Bare-Number Footnotes to Structured `[N]` Citations

**适用阶段**：从 Phase 1/2 → 最终报告整合时执行。

**Target**: Gemini emits bare numbers like `... up 15% YoY 1.` — these are unreadable and must be converted.

**Action**: Map every bare number to the corresponding source metadata captured during research, then rewrite as `[N]` linking to the `## 参考文献` section.

**Example**:

Before (Phase 1 raw output):

```markdown
Tencent's total revenue reached $192.9 billion, up 15% YoY 1. Management confirmed in the earnings call 2 that AI applications improved ad targeting capabilities 3.
According to industry report 7, Tencent Cloud has 10% market share.
```

After (final report):

```markdown
Tencent's total revenue reached $192.9 billion, up 15% YoY [1]. Management confirmed in the earnings call [2] that AI applications improved ad targeting capabilities [3].
According to industry report [7], Tencent Cloud has 10% market share.
```

Plus a `## 参考文献` section at the bottom with full URLs for `[1] [2] [3] [7]`.

**❌ NEVER strip the numbers without re-mapping them — that loses verifiability.**

**Notes**:
- Maintain sentence completeness and readability
- Distinguish citation footnotes (convert) from data numbers (preserve as-is)
- Do NOT touch numbers that are actual data (e.g., "15%", "$192.9 billion")

---

## Rule 4: Optimize Formula Format to Standard Markdown Math

**Target**: Convert formulas to standard Markdown math syntax.

**Conversion Rules**:

#### 4.1 Inline Formulas
Use single dollar signs:
- Format: `$formula$`
- No spaces between dollar signs and formula content

#### 4.2 Block Formulas
Use double dollar signs or standard LaTeX block format:
- Format: `$$formula$$` or `\[ formula \]`
- Own line, blank lines before and after

#### 4.3 Fix Common Issues
- Escape characters: `$CFO / Net Income$ ratio` → `$\text{CFO} / \text{Net Income}$`
- Multiplication: `$\\times$` → `$\times$`
- Percentage: `$39.2\\%$` → `$39.2\%$`
- Approximately: `$\\approx$` → `$\approx$`

**Example**:

Before:
```markdown
Calculation: Debt-to-Asset Ratio \= $8,128 / $20,733 \= $39.2\\%$

Cash Conversion Cycle (CCC) \= $DSO \+ DIO \- DPO \\approx 24.7 \- 139.7 \= \-115$ days
```

After:
```markdown
Calculation: Debt-to-Asset Ratio = $8,128 / 20,733 = 39.2\%$

Cash Conversion Cycle (CCC) = $\text{DSO} + \text{DIO} - \text{DPO} \approx 24.7 - 139.7 = -115$ days
```

---

## Rule 5: Mandatory Final Citation & Reference Block

**Target**: Final integrated report must comply with `citation-and-reference-rules.md`.

**Required**:
- Every conclusion-bearing sentence ends with one or more `[N]` citations
- Numbers in tables' "证据"列are `[N]` only (no URLs in cells)
- Report ends with `## 参考文献` section per format spec
- All citations are bidirectionally consistent (no orphan `[N]`, no orphan reference)

**Blocking check**: Final report MUST NOT be saved without passing the self-check in `citation-and-reference-rules.md` § 六.

---

## Execution Flow

1. **First Pass (Phase 1/2 cleanup)**: Apply Rules 1, 2 — strip Gemini's malformed citation block and `Data source:` lines while preserving source metadata in a side-note for later reconstruction
2. **Second Pass (during merge)**: Apply Rule 3 — convert bare-number footnotes to `[N]` linked to a freshly-built References section
3. **Third Pass (final report)**: Apply Rule 4 — formula formatting
4. **Fourth Pass (final report)**: Apply Rule 5 — verify citation/reference completeness and bidirectional consistency
5. **Final Check**: Read through entire document, ensure content coherence and format consistency

## Quality Checklist

- [ ] No Gemini-style malformed citations remain inline (`... 15% YoY 1.`)
- [ ] No "Data source:" stray lines after tables
- [ ] All bare-number footnotes converted to `[N]` with matching References entries
- [ ] All formulas use standard Markdown math syntax
- [ ] Formula escape characters correct (\%, \times, \approx, etc.)
- [ ] Final report has proper `## 参考文献` section per `citation-and-reference-rules.md`
- [ ] Every `[N]` in body has matching `[N]` in References (and vice versa)
- [ ] Document content coherent, sentences flow after citation reformatting
- [ ] All substantive data and analysis content preserved

## Notes

1. **Do not delete substantive content**: Only delete malformed citation strings; preserve all analysis, data, conclusions
2. **Do not delete the final References section**: it is mandatory per `citation-and-reference-rules.md` Rule 5
3. **Maintain format consistency**: Keep tables, lists, headings unified
4. **Distinguish numbers**: citation footnotes (convert to `[N]`) vs data numbers (preserve as-is)
5. **Formula integrity**: Ensure formulas retain mathematical meaning after conversion
6. **Readability priority**: Formatted document should be easier to read, with traceable sources
