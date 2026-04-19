# 引用与参考文献规范（Citation and Reference Rules）

## 用途

定义本 skill 所有最终交付报告（财报深度研究 / 个股周新闻总结）中的**引用标识**和**参考文献节**统一规范。

**强制要求**：
1. 报告中**每一条结论性陈述**——尤其是带数字、判断、评级、结论的句子——都必须附带 `[N]` 引用标识
2. 报告末尾必须有 `## 参考文献 / References` 章节，按编号顺序列出全部来源
3. 每条来源必须包含：序号、标题、发布机构/作者、URL、访问日期（若有）
4. 同一来源在文中可重复引用同一编号
5. 严禁孤立引用（文内出现 `[N]` 但 References 中查不到）或孤立来源（References 列了但正文未引用）

---

## 一、引用标识格式（Inline Citation）

### 1.1 标准形式

- **单引用**：`...AAPL 2024 Q4 营收 124.3B [1]。`
- **多引用**：`...分析师共识增长 28-32% [3][7]。`
- **范围引用**：避免使用 `[3-7]`，改写为 `[3][4][5][6][7]` 或挑出关键 2-3 条

### 1.2 必须加引用的句子类型

| 类型 | 示例 |
| :--- | :--- |
| 财务数据 | "营收 124.3B [1]"、"毛利率 46.2% [1]" |
| 分析师观点/目标价 | "高盛上调目标价至 $250 [4]" |
| 管理层引述 | "CEO 表示 AI 投入将翻倍 [2]" |
| 行业/市场数据 | "云市场年增 22% [6]" |
| 竞争对手对比 | "MSFT 同期增长 18% [5]" |
| 监管/诉讼 | "FTC 启动反垄断调查 [8]" |
| 市场情绪指标 | "VIX 收于 18.5 [9]" |
| 评级 / 最终结论 | 必须聚合引用所有支撑证据 |

### 1.3 不需要加引用的句子

- 纯逻辑推导句（"基于上述...因此..."）
- 通用方法论描述（"我们采用 PEG 估值..."）
- 报告自身的结构说明（"下文将分析..."）

### 1.4 引用与表格

表格中的"证据 / 来源"列必须包含 `[N]` 而不是 URL 全文，URL 留给参考文献节。

```markdown
| 标准 | 证据 | 结论 |
| :--- | :--- | :--- |
| 市场潜力 | 云市场 TAM 1.2T，年增 22% [6][12] | ✅ 符合 |
```

---

## 二、参考文献节（References Section）

### 2.1 节标题与位置

- 必须置于报告**最末尾**
- 二级标题：`## 参考文献` 或 `## References`（中文报告默认前者）
- 不允许有任何内容在它之后

### 2.2 条目格式

```markdown
## 参考文献

[1] Apple Inc. *Form 10-K for FY2024*. SEC EDGAR. 2024-11-01. https://www.sec.gov/...
[2] Tim Cook (Apple CEO). Q4 2024 Earnings Call Transcript. Seeking Alpha. 2024-10-31. https://seekingalpha.com/...
[3] John Smith. "Apple Beats Q4 Estimates". CNBC. 2024-11-01. https://www.cnbc.com/...
[4] Goldman Sachs Equity Research. "AAPL: Raising PT to $250". 2024-11-02. (Bloomberg Terminal, no public URL)
[5] Microsoft Corp. *Form 10-Q Q1 FY2025*. SEC EDGAR. 2024-10-30. https://www.sec.gov/...
[6] Gartner. "Public Cloud Services Market Forecast 2024-2028". 2024-09-15. https://www.gartner.com/...
...
```

### 2.3 字段顺序与标点

`[N] 作者/机构. "标题". 发布平台. 日期. URL`

- 标题使用引号或斜体（财报/书籍用斜体，文章用引号）
- 日期格式：YYYY-MM-DD
- URL 必须完整（带 https://），不要短链
- 如果是付费/无公开链接的来源，写"无公开 URL"或注明渠道（Bloomberg Terminal、Refinitiv 等）

### 2.4 来源等级标签（可选但推荐）

在条目末尾加 `[A/B/C/D]` 等级标签，与 `prompts/claude-deep-research-protocol.md` 的 Source Quality Ratings 对齐：

```markdown
[1] Apple Inc. *Form 10-K for FY2024*. SEC EDGAR. 2024-11-01. https://www.sec.gov/... [A]
[3] John Smith. "Apple Beats Q4 Estimates". CNBC. 2024-11-01. https://www.cnbc.com/... [C]
```

---

## 三、来源类型映射建议

| 数据点 | 优选来源等级 | 典型来源 |
| :--- | :---: | :--- |
| 财报数字、Item 7/Item 1A | A | SEC EDGAR (10-K/10-Q/8-K) |
| 管理层引述 | A | Earnings call transcript（Seeking Alpha, Motley Fool, 公司 IR）|
| 分析师评级/目标价 | B | 投行报告原文，TipRanks 汇总，Bloomberg |
| 媒体新闻 | C | Reuters, WSJ, Bloomberg, CNBC, Dow Jones Newswire |
| 行业数据 / TAM | B–C | Gartner, IDC, Statista, McKinsey, 行业协会 |
| 员工评价 | D | Glassdoor, 看准网（仅作辅助证据，criterion 7） |
| 内部交易 | A | SEC Form 4，Insider Monkey 汇总 |
| 价格 / 成交量 | B | Yahoo Finance, Google Finance, Nasdaq 官方 |
| 大盘指标（VIX 等）| B | CBOE 官方, Yahoo Finance |
| 社媒情绪 | D–E | X (Twitter), StockTwits, YouTube （仅供情绪参考，不作单独支撑证据）|

**严禁**：
- 单一 D/E 来源支撑核心结论
- 论坛/匿名帖子作为唯一证据
- 引用未给出 URL 的"内部消息"

---

## 四、与既有 markdown-formatter-rules.md 的关系

`markdown-formatter-rules.md` 中"删除参考文献节 / 删除内文引用"的规则**仅针对 Gemini Phase 1 / Phase 2 原始输出**那种乱码式裸数字（如句末浮空的 `1`、`Data source: 1 (P.4)` 等）。

**最终交付报告必须重新构建符合本文件规范的引用体系**：
- 内文使用 `[N]` 严格中括号格式（不是裸数字 `1`）
- 末尾必须有 `## 参考文献` 节
- 链接必须完整可点击

任何与本文件冲突的旧规则都以本文件为准。

---

## 五、生成流程建议（给 Claude / 整合者）

1. **收集阶段**：在 Phase 1/2 / Branch A-F 研究过程中，每条证据采集时立刻记录到一个临时引用清单（包含来源元数据 + URL）
2. **撰写阶段**：每写一句结论，立刻在末尾加 `[N]`，N 取自引用清单。新来源 → 追加到清单尾部并取下一个编号
3. **编号规则**：按**首次出现顺序**编号（1, 2, 3, ...），不按字母/类型分组
4. **去重**：同一来源（同一篇 URL）只占一个编号
5. **整合阶段**：报告写完后，把临时清单整理成"## 参考文献"节，按编号 1, 2, 3, ... 列出
6. **校验**：
   - 内文每个 `[N]` 必须能在 References 找到
   - References 每个条目必须至少在内文出现一次
   - 数字连续无跳号
   - 每个 URL 都形如 `https://...`

---

## 六、自检清单

- [ ] 每条结论性陈述都有 `[N]` 引用
- [ ] 报告末尾有 `## 参考文献` 节
- [ ] 所有 `[N]` 与 References 编号一一对应（无孤儿引用 / 孤儿来源）
- [ ] 编号从 1 开始连续，无跳号
- [ ] 每条来源至少包含：作者/机构 + 标题 + 平台 + 日期 + URL
- [ ] URL 完整（https:// 前缀）或显式标注无公开 URL
- [ ] 表格中 "证据"列使用 `[N]` 而非 URL 全文
- [ ] 来源等级与"决定结论强度的依据"匹配（核心结论不能只靠 D/E 等级）
- [ ] 多引用使用 `[3][7]` 而不是 `[3, 7]` 或 `[3-7]`
