# 个股每周新闻总结框架（Weekly Stock News Summary Framework）

## 用途

定义本 skill **Workflow B：个股每周新闻总结** 的输出结构、数据维度、分析方法与评估鲁布里。

**核心目标**：在用户指定的某只美股 ticker + 一个自然周（默认上周一 → 上周五）范围内，产出一份**结构化、含引用、可追溯**的周度复盘报告，覆盖：

1. 个股价格表现
2. 个股本周事件汇总（新闻 + 公告 + 监管 + 分析师动作）
3. 利好 / 利空分析
4. 重大事件深度分析（如本周有财报，则深读分析师反应）
5. 板块视角
6. 大盘视角
7. 下周关注点
8. 参考文献

---

## 一、报告语言

**简体中文**。所有标题、判断、结论使用中文；新闻原标题可保留英文，必要时附中文译名。

---

## 二、覆盖范围与时间窗

| 字段 | 默认值 | 说明 |
| :--- | :--- | :--- |
| ticker | 用户指定 | 单只美股代码（如 NVDA、AAPL） |
| 周开始日 | 上周一 | 美东时间，默认覆盖上周一 09:30 → 上周五 16:00 |
| 周结束日 | 上周五 | 如周内有节假日，自动调整 |
| 比较基准 | S&P 500 (^GSPC), Nasdaq Composite (^IXIC), 所属板块 ETF | 价格涨跌幅对比的三条基准 |
| 时区 | 美东 (ET) | 所有事件时间使用 ET |

如用户指定其他时间窗（如"过去 5 个交易日"、"本月第 X 周"），按用户为准。

---

## 三、数据源（按优先级）

### 3.1 一级（A 级，必备）

| 数据类型 | 来源 |
| :--- | :--- |
| 价格 / 成交量 | Yahoo Finance（脚本 `fetch_weekly_price.py`，基于 yfinance）、Nasdaq 官方、Google Finance |
| 公司公告 / 8-K | SEC EDGAR（脚本 `download_sec_filings.py --type 8-K`） |
| 财报 / 招股说明书 | SEC EDGAR (10-Q, 10-K, S-1) |
| 内部交易 | SEC EDGAR Form 4 |

### 3.2 二级（B 级，主流财经媒体）

| 来源 | 网址前缀 | WebSearch 关键词 |
| :--- | :--- | :--- |
| Reuters | reuters.com | `site:reuters.com {company} {date_range}` |
| Bloomberg | bloomberg.com | `site:bloomberg.com {company}` |
| WSJ 华尔街日报 | wsj.com | `site:wsj.com {company}` |
| CNBC | cnbc.com | `site:cnbc.com {ticker}` |
| Dow Jones Newswire / AP / BusinessWire | newswire 聚合 | `"{company}" newswire {YYYY-MM}` |

### 3.3 三级（C 级，分析师 / 投行观点）

| 来源 | 用途 |
| :--- | :--- |
| Seeking Alpha | 分析师评论 + 财报电话会议记录 |
| TipRanks | 分析师目标价汇总 |
| Bloomberg Terminal / Refinitiv | 评级变更（如可访问） |
| Motley Fool / The Street | 通俗分析 |

### 3.4 四级（D 级，社媒情绪，**仅供辅助**）

| 来源 | 用途 |
| :--- | :--- |
| X (Twitter) | 财经 KOL / 公司高管 / 行业观察者本周观点 |
| YouTube | 分析师视频、财报电话会议录像、CEO 访谈 |
| StockTwits | 散户情绪指标（不作为单独支撑证据） |
| Reddit r/stocks, r/wallstreetbets | 散户讨论热度 |

**严禁**：D 级单独支撑核心结论；任何"散户认为"必须配合 A/B/C 级证据。

---

## 四、报告输出结构（必须严格遵守）

### 4.0 元数据 Header

```markdown
# {COMPANY_NAME} ({TICKER}) 个股周报 — {YYYY-MM-DD} ~ {YYYY-MM-DD}

- **报告生成日期**：YYYY-MM-DD
- **覆盖时间窗**：YYYY-MM-DD（周一）~ YYYY-MM-DD（周五）
- **数据截止**：YYYY-MM-DD HH:MM ET
- **分析师**：Claude / Gemini Deep Research Agent
```

### 4.1 一周价格表现 (Section 1)

```markdown
## 1. 一周价格表现

### 1.1 关键价格指标

| 指标 | 数值 | 来源 |
| :--- | :--- | :---: |
| 周开盘 | $XXX.XX | [N] |
| 周最高 | $XXX.XX | [N] |
| 周最低 | $XXX.XX | [N] |
| 周收盘 | $XXX.XX | [N] |
| 周涨跌幅 | +X.X% / -X.X% | [N] |
| 周成交量（合计） | XXX.XM 股 | [N] |
| 周平均成交量 | XXX.XM 股 | [N] |
| vs 4 周均量 | +X% / -X% | [N] |

### 1.2 与基准对比

| 标的 | 周涨跌 | vs {TICKER} 超额收益 | 来源 |
| :--- | :--- | :--- | :---: |
| {TICKER} | +X.X% | — | [N] |
| S&P 500 (^GSPC) | +X.X% | +/-X.X% | [N] |
| Nasdaq (^IXIC) | +X.X% | +/-X.X% | [N] |
| 板块 ETF（如 XLK / XLF / XLV） | +X.X% | +/-X.X% | [N] |

### 1.3 价格走势分析

- **趋势**：本周走势属于 ⬆️ 上涨 / ⬇️ 下跌 / ↔️ 震荡 / 🔻 急跌 / 🚀 急涨
- **关键技术位**：本周突破 / 跌破 $XXX 阻力 / 支撑（来源 [N]）
- **成交量信号**：放量上涨 ✅ / 缩量上涨 ⚠️ / 放量下跌 🔴 / 缩量下跌 ⚪
- **波动性**：本周日均振幅 X.X%（vs 30 日均值 Y.Y%）
```

### 4.2 本周事件汇总 (Section 2)

```markdown
## 2. 本周事件汇总（按时间排序）

| 日期 | 时间 (ET) | 类型 | 事件描述 | 来源 |
| :---: | :---: | :--- | :--- | :---: |
| MM-DD | HH:MM | 财报 / 产品发布 / 管理层 / 监管 / 分析师评级 / 资本运作 / 诉讼 / 行业 / 宏观 | 一句话摘要 | [N] |
| ... | ... | ... | ... | ... |
```

事件类型分类：
- **财报**：earnings release、guidance、conference call
- **产品**：新品发布、产品迭代、合作公告
- **管理层**：高管任命 / 离职 / 内部交易
- **监管**：FTC / SEC / 国会 / 海外监管
- **分析师评级**：上调 / 下调 / 启动覆盖 / 目标价调整
- **资本运作**：回购、增发、并购、剥离、债券发行
- **诉讼**：被诉 / 起诉 / 和解
- **行业**：竞争对手重大动作直接影响本公司
- **宏观**：联储 / CPI / PPI / 失业率等影响本股

### 4.3 利好分析 (Section 3)

```markdown
## 3. 利好分析

| # | 利好事件 | 影响维度 | 时间窗 | 重要性 | 来源 |
| :---: | :--- | :--- | :--- | :---: | :---: |
| 1 | 一句话事件 | 营收 / 利润 / 估值 / 情绪 / 战略 | 短期（<1Q）/ 中期（1–4Q）/ 长期（>1Y） | 🔥🔥🔥 / 🔥🔥 / 🔥 | [N] |

**深度解读**（每个🔥🔥🔥 利好用 2–4 句详细分析）：
- 利好 1：…[N]
- 利好 2：…[N]
```

### 4.4 利空分析 (Section 4)

同 4.3 表结构，标记 ⚠️⚠️⚠️ / ⚠️⚠️ / ⚠️。

### 4.5 重大事件深度分析 (Section 5)

仅在本周有以下事件之一时出现：

- **财报发布**：→ 必须深读分析师反应
- **重大产品发布 / 战略转型公告**
- **重大监管事件 / 诉讼 / 数据泄露**
- **管理层重大变更**
- **被并购 / 主动并购 / 剥离**

#### 5.1 如本周有财报

```markdown
### 5.1 {QUARTER} 财报深度分析

#### 5.1.1 关键数字 vs 共识

| 指标 | 实际 | 共识 | Beat / Miss | YoY | 来源 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 营收 | $X.XB | $X.XB | +/-X.X% | +/-X.X% | [N] |
| EPS (Adj.) | $X.XX | $X.XX | +/-X.X% | +/-X.X% | [N] |
| 毛利率 | X.X% | — | — | +/- bps | [N] |
| 经营利润率 | X.X% | — | — | +/- bps | [N] |
| FCF | $X.XB | — | — | — | [N] |

#### 5.1.2 管理层指引（next quarter & FY）

| 指标 | 公司指引 | 共识预期 | 上调 / 持平 / 下调 | 来源 |
| :--- | :---: | :---: | :---: | :---: |
| 下季度营收 | $X.X–X.XB | $X.XB | ⬆️ / = / ⬇️ | [N] |
| 全年营收 | $X.X–X.XB | $X.XB | ⬆️ / = / ⬇️ | [N] |

#### 5.1.3 财报电话会议要点（管理层口径）

- 业务亮点：…[N]
- 风险关注：…[N]
- 下一步重点：…[N]
- Q&A 中分析师追问的尖锐问题与管理层回应：…[N]

#### 5.1.4 分析师反应（按机构列出）

| 机构 | 分析师 | 评级前 → 后 | 目标价前 → 后 | 核心观点（一句话） | 来源 |
| :--- | :--- | :--- | :--- | :--- | :---: |
| Goldman Sachs | … | Buy → Buy | $XXX → $XXX | … | [N] |
| Morgan Stanley | … | Overweight → Equal-Weight | $XXX → $XXX | … | [N] |
| JPMorgan | … | … | … | … | [N] |
| Wedbush | … | … | … | … | [N] |
| 至少覆盖 3–5 家主流投行 | | | | | |

**共识变化总结**：
- 评级方向：X 家上调 / Y 家维持 / Z 家下调
- 目标价中位数变化：$XXX → $XXX (+/-X.X%)
- 多空分歧焦点：…[N]
```

#### 5.2 其他重大事件

按事件性质灵活组织（不强制模板），但必须包含：
- 事件 5W1H（Who/What/When/Where/Why/How）
- 短期 / 长期影响评估
- 至少 2 个独立来源 [N][M]
- 历史可比事件作类比（如有）

### 4.6 板块视角 (Section 6)

```markdown
## 6. 板块视角

### 6.1 所属板块本周表现

- **GICS 板块**：{Information Technology / Communication Services / Health Care / ...}
- **细分子行业**：{Semiconductors / Software / Pharma / ...}
- **板块 ETF 周表现**：{XLK / XLC / XLV} +X.X% [N]
- **本股 vs 板块超额收益**：+/-X.X%

### 6.2 同板块主要同行表现对比

| 同行 ticker | 本周涨跌 | 主要事件 | 来源 |
| :--- | :---: | :--- | :---: |
| {同行 1} | +X.X% | 一句话 | [N] |
| {同行 2} | +X.X% | 一句话 | [N] |
| {同行 3} | +X.X% | 一句话 | [N] |

### 6.3 板块轮动信号

- 资金流向：本周板块 ETF 净流入 / 净流出 $X.XB [N]
- 与其他板块比较：本板块在 11 大板块中排名 X / 11 [N]
- 是否处在轮动起点 / 高潮 / 末段 — 一句话判断 [N]
```

### 4.7 大盘视角 (Section 7)

```markdown
## 7. 大盘视角

### 7.1 三大指数本周表现

| 指数 | 周涨跌 | 周收盘 | 来源 |
| :--- | :---: | :---: | :---: |
| 道琼斯 (^DJI) | +X.X% | XX,XXX | [N] |
| S&P 500 (^GSPC) | +X.X% | X,XXX | [N] |
| Nasdaq (^IXIC) | +X.X% | XX,XXX | [N] |
| Russell 2000 (^RUT) | +X.X% | X,XXX | [N] |

### 7.2 影响大盘的本周宏观事件

- **货币政策**：联储官员讲话 / FOMC / 议息会议 [N]
- **经济数据**：CPI / PPI / NFP / 零售销售 / GDP / PMI [N]
- **财政与地缘**：政策、关税、地缘冲突 [N]
- **美元 / 油价 / 黄金 / 10Y 国债收益率**：本周变化 [N]

### 7.3 市场情绪指标

| 指标 | 数值 | 含义 | 来源 |
| :--- | :---: | :--- | :---: |
| VIX | XX.X | 低 / 中 / 高 / 极端恐慌 | [N] |
| AAII Sentiment（Bull-Bear spread） | +/-X.X% | 散户偏多 / 偏空 | [N] |
| Fear & Greed Index | XX | Extreme Fear / Fear / Neutral / Greed / Extreme Greed | [N] |
| Put/Call Ratio | X.XX | 偏多 / 偏空 | [N] |

### 7.4 大盘对本股的影响

一段文字说明本周大盘 / 板块行情对该股的传导机制（如：大盘急跌时本股是否抗跌、行业 ETF 表现是否拖累等）[N]
```

### 4.8 下周关注点 (Section 8)

```markdown
## 8. 下周关注点

### 8.1 公司层面

| 日期 | 时间 (ET) | 事件 | 来源 |
| :---: | :---: | :--- | :---: |
| MM-DD | HH:MM | 财报 / 产品发布会 / 投资者日 / 分析师电话 / 解禁 | [N] |

### 8.2 行业 / 板块层面

- 同行 X 财报（MM-DD）[N]
- 行业大会（MM-DD）[N]

### 8.3 宏观层面

| 日期 | 时间 (ET) | 数据 / 事件 | 来源 |
| :---: | :---: | :--- | :---: |
| MM-DD | HH:MM | CPI / PPI / FOMC / NFP / Powell 讲话 | [N] |

### 8.4 关键技术位

- 上方阻力：$XXX [N]
- 下方支撑：$XXX [N]
- 突破 / 跌破后的目标位：$XXX
```

### 4.9 综合判断 (Section 9)

```markdown
## 9. 综合判断（一周复盘 + 短期展望）

### 9.1 一周复盘（≤ 200 字）

一段文字总结本周本股的核心剧情线：什么事件主导了走势、利好利空力量对比、市场情绪如何。每条结论附 [N]。

### 9.2 短期展望（≤ 200 字）

基于本周事件 + 下周日历，对下周 1–5 个交易日的可能走势做出结构化展望（不是预测点位）。每条判断附 [N]。

### 9.3 短期持仓建议（参考性）

| 持仓类型 | 建议 |
| :--- | :--- |
| 已重仓持有 | 持有 / 减仓 / 清仓 |
| 已轻仓持有 | 加仓 / 持有 / 减仓 |
| 空仓观望 | 等待回调买入 / 立即建仓 / 继续观望 |

> ⚠️ 本建议仅基于本周新闻 + 价格行为，不构成投资建议。中长期持仓决策应参考 Workflow A（财报深度研究）中的 Layer Three 成长股评判结论。
```

### 4.10 参考文献 (Section 10) — MANDATORY LAST SECTION

```markdown
## 10. 参考文献

[1] Yahoo Finance. "{TICKER} Historical Data {YYYY-MM-DD} to {YYYY-MM-DD}". https://finance.yahoo.com/quote/{TICKER}/history [B]
[2] {Author}. "{News title}". CNBC. {YYYY-MM-DD}. https://www.cnbc.com/... [C]
[3] {Author}. "{News title}". Reuters. {YYYY-MM-DD}. https://www.reuters.com/... [C]
[4] {Author}. "{News title}". Wall Street Journal. {YYYY-MM-DD}. https://www.wsj.com/... [C]
[5] {Author}. "{News title}". Bloomberg. {YYYY-MM-DD}. https://www.bloomberg.com/... [C]
[6] {Bank}. "Equity Research: {TICKER} Price Target Update". {YYYY-MM-DD}. (Bloomberg Terminal, no public URL) [B]
[7] {Tweet author / handle}. "{Tweet content snippet}". X (Twitter). {YYYY-MM-DD}. https://x.com/... [D]
[8] {Channel}. "{Video title}". YouTube. {YYYY-MM-DD}. https://www.youtube.com/... [D]
[9] {Company}. "Form 8-K: {Title}". SEC EDGAR. {YYYY-MM-DD}. https://www.sec.gov/... [A]
...
```

格式严格遵守 `citation-and-reference-rules.md` § 二。

---

## 五、引用规范（继承 `citation-and-reference-rules.md`）

- 每条结论性陈述、每个数字、每个分析师观点、每条新闻摘要必须带 `[N]`
- 表格内"来源"列只放 `[N]`，URL 留给参考文献节
- 周报 Section 10 必须是最后一节，且与正文 `[N]` 双向一致

---

## 六、覆盖度评估鲁布里（Self-Assessment Rubric）

报告产出后必须自评下表，评分写入元数据 Header 之后或单独"覆盖度自检"小节：

| 维度 | 评分（0–3） | 检查标准 |
| :--- | :---: | :--- |
| 价格 / 成交量数据完整 | _ | 周开/高/低/收/量 + 与三大基准对比都齐全 |
| 事件汇总数量 | _ | 至少 5 条独立事件，按时间排序，每条带 [N] |
| 利好 / 利空对称分析 | _ | 至少各 2 条，含影响维度与时间窗 |
| 重大事件深度（如适用） | _ | 财报场景下覆盖 5.1.1–5.1.4 全部 4 个子节，分析师 ≥ 3 家 |
| 板块视角 | _ | 板块 ETF + 至少 3 个同行对比 + 资金流向 |
| 大盘视角 | _ | 三大指数 + ≥ 3 个宏观事件 + ≥ 3 个情绪指标 |
| 下周关注点 | _ | 公司 / 行业 / 宏观三层面均覆盖 |
| 引用完整性 | _ | 每条结论都有 [N]，参考文献节双向一致 |

**评分标准**：
- 3 = 完整覆盖，证据充分
- 2 = 基本覆盖，缺 1–2 项次要内容
- 1 = 部分覆盖，重要项缺失
- 0 = 缺失或无法获取

**总分 ≥ 21 / 24** 的报告视为合格交付。

---

## 七、与 Workflow A（财报深度研究）的关系

| 维度 | Workflow A（财报深度研究） | Workflow B（个股周新闻总结） |
| :--- | :--- | :--- |
| 时间维度 | 季度 / 年度 | 周 |
| 数据源核心 | SEC 10-K / 10-Q | 新闻 + 8-K + 价格 + 分析师 |
| 输出维度 | Layer 0–3 成长股评判 + 估值 | 价格 + 事件 + 利好/利空 + 板块/大盘 + 下周关注 |
| 决策层级 | 中长期持仓 | 短期持仓 / 战术调整 |
| 触发频率 | 季度发布 | 每周一次（默认） |
| 引用规范 | 同 | 同（继承 `citation-and-reference-rules.md`） |

**协同建议**：
- Workflow A 的 Layer Three 成长股结论决定**是否买**
- Workflow B 的下周展望决定**何时加 / 减 / 等**
- 当 Workflow B 发现新事件触发了 Workflow A 的 10 不原则之一（如管理层减持、SEC 处罚），应在周报 Section 9.3 提示用户重新跑 Workflow A
