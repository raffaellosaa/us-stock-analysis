# Workflow B: Weekly Stock News Summary Protocol

## 用途

针对单只美股 ticker，对**指定一个自然周**（默认上周一 → 上周五，美东时间）的新闻、事件、价格、板块、大盘做结构化复盘并产出 markdown 报告。

输出严格遵循 `weekly-news-framework.md` 定义的 10 个章节结构，并按 `citation-and-reference-rules.md` 加 `[N]` 引用与末尾 `## 参考文献` 节。

---

## 触发条件

- 用户请求："帮我看下 {TICKER} 上周的新闻总结"
- 用户请求："{TICKER} weekly summary"
- 用户请求："写一份 {TICKER} 周报"

如未指定 ticker，要求用户补充。如未指定时间窗，默认上周一 → 上周五。

---

## 执行流程（5 步）

### Step 1: 参数确认与数据准备

#### 1.1 解析输入
- ticker（必须）
- 时间窗（默认上周一至上周五，美东时区）
- 用户是否要求附加比较基准（默认 SPY/QQQ + 板块 ETF）

#### 1.2 创建工作目录

```bash
mkdir -p investment-research/{TICKER}/weekly/{YYYY-WW}
mkdir -p tmp/weekly/{TICKER}/{YYYY-WW}
```

`YYYY-WW` 是 ISO 周编号，例如 `2026-W17`。

#### 1.3 获取价格 + 成交量数据

```bash
python3.11 scripts/fetch_weekly_price.py \
  --ticker {TICKER} \
  --start {YYYY-MM-DD} \
  --end {YYYY-MM-DD} \
  --benchmarks ^GSPC ^IXIC {SECTOR_ETF} \
  --output tmp/weekly/{TICKER}/{YYYY-WW}/price.json
```

`SECTOR_ETF` 选择规则：
- 信息技术 / 半导体 / 软件 → `XLK` 或 `SOXX`
- 通信 / 互联网 → `XLC` 或 `FDN`
- 医药 / 生物 → `XLV` 或 `IBB`
- 金融 / 银行 → `XLF`
- 能源 → `XLE`
- 消费必需 → `XLP`
- 消费可选 → `XLY`
- 工业 → `XLI`
- 材料 → `XLB`
- 房地产 → `XLRE`
- 公用事业 → `XLU`

如不确定板块，先用 WebSearch 查询 `"{TICKER} GICS sector ETF"`。

#### 1.4 检查本周是否有 8-K 公告

```bash
python3.11 scripts/download_sec_filings.py \
  --ticker {TICKER} \
  --type 8-K \
  --after {YYYY-MM-DD} \
  --before {YYYY-MM-DD} \
  --output tmp/weekly/{TICKER}/{YYYY-WW}/8k/
```

8-K 涵盖：财报发布（Item 2.02）、高管变更（Item 5.02）、重大协议（Item 1.01）、回购授权（Item 8.01）等。

---

### Step 2: 多源新闻抓取（WebSearch 矩阵）

按数据源优先级，对该 ticker 在该时间窗内的新闻进行系统性搜索。每个查询都把命中结果加入**源台账**（与 Workflow A 的 source ledger 概念相同）。

#### 2.1 公司专属新闻（必查）

| 来源 | WebSearch 模板 |
| :--- | :--- |
| Reuters | `site:reuters.com {company} OR {ticker} {YYYY-MM}` |
| Bloomberg | `site:bloomberg.com {company} OR {ticker} {YYYY-MM}` |
| WSJ | `site:wsj.com {company} OR {ticker} {YYYY-MM}` |
| CNBC | `site:cnbc.com {ticker} {YYYY-MM-DD..YYYY-MM-DD}` |
| Newswire / AP | `"{company}" newswire OR press release {YYYY-MM-DD}..{YYYY-MM-DD}` |
| MarketWatch | `site:marketwatch.com {ticker}` |
| Investor's Business Daily | `site:investors.com {ticker}` |
| Seeking Alpha | `site:seekingalpha.com {ticker} {YYYY-MM}` |

每个站点至少 1 次查询，命中率高的可追加 1–2 次细化查询（如"earnings"、"analyst"、"product launch"）。

#### 2.2 分析师评级与目标价（必查）

| 来源 | WebSearch 模板 |
| :--- | :--- |
| TipRanks | `site:tipranks.com {ticker} analyst price target {YYYY-MM}` |
| StreetInsider | `site:streetinsider.com {ticker} upgrade OR downgrade {YYYY-MM-DD}..{YYYY-MM-DD}` |
| Yahoo 评级 | `"{ticker}" "raised price target" OR "lowered price target" {YYYY-MM}` |
| 直接搜投行 | `"Goldman Sachs" OR "Morgan Stanley" OR "JPMorgan" {ticker} {YYYY-MM-DD}..{YYYY-MM-DD}` |

如本周有财报，至少要找出 5 家投行的反馈。

#### 2.3 财报电话会议记录（如本周有财报）

| 来源 | WebSearch 模板 |
| :--- | :--- |
| Seeking Alpha Transcripts | `site:seekingalpha.com {ticker} earnings call transcript {QUARTER}` |
| Motley Fool | `site:fool.com {ticker} earnings call transcript {QUARTER}` |
| Insider Monkey | `site:insidermonkey.com {ticker} transcript` |
| 公司 IR 网站 | `site:investor.{company}.com OR site:ir.{company}.com transcript` |

#### 2.4 X (Twitter) — 财经 KOL 与高管

| 类型 | WebSearch 模板 |
| :--- | :--- |
| 公司 / CEO 官方账号 | `site:x.com OR site:twitter.com {company official handle} {YYYY-MM-DD}..{YYYY-MM-DD}` |
| 财经 KOL | `site:x.com {ticker} {YYYY-MM-DD}..{YYYY-MM-DD} from:{handle}` |
| 行业观察者 | `"{ticker}" site:x.com {YYYY-MM}` |

**注意**：X 内容仅作 D 级辅助证据，不能单独支撑结论。

#### 2.5 YouTube — 分析师视频 / 财报回放 / CEO 访谈

| 类型 | WebSearch 模板 |
| :--- | :--- |
| 财报视频 | `site:youtube.com {company} earnings {QUARTER} call` |
| CEO 访谈 | `site:youtube.com {company CEO name} interview {YYYY-MM}` |
| 分析师评论 | `site:youtube.com {ticker} analysis {YYYY-MM}` |

#### 2.6 监管 / 诉讼 / 政府

| 类型 | WebSearch 模板 |
| :--- | :--- |
| SEC 处罚 | `site:sec.gov {company}` |
| FTC / DOJ 调查 | `"{company}" "FTC" OR "DOJ" investigation {YYYY-MM}` |
| 国会听证 | `"{company}" "Congress" OR "Senate" hearing {YYYY-MM}` |
| 海外监管 | `"{company}" EU OR UK OR China regulatory {YYYY-MM}` |

#### 2.7 大盘与板块（必查）

| 数据 | WebSearch 模板 |
| :--- | :--- |
| 三大指数周表现 | `"S&P 500" OR "Nasdaq" OR "Dow" weekly close {YYYY-MM-DD}` |
| 板块 ETF 资金流 | `"{SECTOR_ETF}" weekly fund flow {YYYY-MM-DD}` |
| 宏观事件 | `Fed OR FOMC OR CPI OR PPI OR NFP {YYYY-MM-DD}..{YYYY-MM-DD}` |
| 情绪指标 | `VIX OR "AAII sentiment" OR "fear greed index" {YYYY-MM-DD}` |

#### 2.8 同行对比（必查）

预先识别 3 个核心同行 ticker，分别按 §2.1 模板抓本周主要新闻。

---

### Step 3: 源台账（Source Ledger）维护

边搜索边维护一份内存中的台账（也可写入 `tmp/weekly/{TICKER}/{YYYY-WW}/sources.md`）：

```markdown
| N | Title | Author/Outlet | Date (ET) | URL | Tier |
| :---: | :--- | :--- | :--- | :--- | :---: |
| 1 | Yahoo Finance Historical Data NVDA | Yahoo | 2026-04-12 | https://finance.yahoo.com/... | B |
| 2 | "Nvidia Beats Q1 Estimates" | CNBC / John Smith | 2026-04-09 | https://cnbc.com/... | C |
| 3 | "Goldman Raises NVDA PT to $1200" | Bloomberg / Jane Doe | 2026-04-10 | https://bloomberg.com/... | C |
| ... | | | | | |
```

**规则**：
- 同一 URL → 同一 N
- 新 URL → 取下一个 N
- 编号顺序 = 报告中首次引用顺序

---

### Step 4: 报告撰写

按 `weekly-news-framework.md` § 四的 10 个章节结构填充：

#### 4.1 写作顺序建议

1. 先填 Section 1（价格） — 数据来自 `price.json`，每个数字标 `[N]`（来源 Yahoo Finance）
2. 填 Section 2（事件汇总） — 把所有命中的新闻按时间排序成表，每行 `[N]`
3. 拆解利好 / 利空（Section 3 / 4） — 从 Section 2 中分类，给重要性评分
4. 如有财报或重大事件，深度展开 Section 5
5. Section 6（板块） — 整合同行新闻 + 板块 ETF 数据
6. Section 7（大盘） — 整合宏观新闻 + 情绪指标
7. Section 8（下周关注点） — WebSearch `"{ticker} next week" OR "{ticker} upcoming events"` + 经济日历
8. Section 9（综合判断） — 收口
9. Section 10（参考文献） — 把源台账整理输出

#### 4.2 写作要求

- **每条结论性陈述都带 `[N]`**，参见 `citation-and-reference-rules.md`
- 数字使用美元格式（`$XX.XX`、`X.X%`）
- 表格中"来源"列只填 `[N]`
- D 级（X / YouTube / Reddit）证据**不得单独**支撑核心结论；必须配合 A/B/C 级

#### 4.3 输出路径

```
investment-research/{TICKER}/weekly/{YYYY-WW}/{TICKER}-weekly-{YYYY-MM-DD}-to-{YYYY-MM-DD}.md
```

---

### Step 5: 自检与覆盖度评估

#### 5.1 引用一致性检查（继承 `citation-and-reference-rules.md` § 六）

- [ ] 正文每个 `[N]` 都能在 `## 参考文献` 找到
- [ ] References 每个条目都至少在正文出现一次
- [ ] 编号 1, 2, 3, ... 连续无跳号
- [ ] 每条 References 包含完整字段（标题、平台、日期、URL、等级）

#### 5.2 框架覆盖度自检（按 `weekly-news-framework.md` § 六鲁布里）

填写 8 维度评分表，每条 0–3 分：
- 价格 / 成交量数据完整
- 事件汇总数量
- 利好 / 利空对称分析
- 重大事件深度（如适用）
- 板块视角
- 大盘视角
- 下周关注点
- 引用完整性

总分 ≥ 21 / 24 即视为合格交付。否则补查并补写。

#### 5.3 把覆盖度评分追加到报告 Header 元数据后

```markdown
## 覆盖度自检

| 维度 | 评分 | 说明 |
| :--- | :---: | :--- |
| 价格/成交量 | 3 | 完整 |
| 事件汇总 | 3 | 12 条事件 |
| 利好利空 | 2 | 利空只找到 1 条强证据，已标注 |
| 重大事件深度 | 3 | 财报覆盖 5 家投行 |
| 板块视角 | 3 | XLK + 4 个同行 |
| 大盘视角 | 3 | 三大指数 + CPI/Fed/VIX/AAII |
| 下周关注 | 3 | 三层面齐全 |
| 引用完整性 | 3 | 28 个 [N]，0 孤儿 |
| **总分** | **23 / 24** | 合格交付 |
```

---

## 执行 Checklist

- [ ] Step 1：参数确认 + 价格抓取 + 8-K 抓取
- [ ] Step 2：8 个数据源类别都至少跑了一轮 WebSearch
- [ ] Step 3：源台账维护完整
- [ ] Step 4：10 个章节按 framework 填充完毕
- [ ] Step 5：覆盖度 ≥ 21 / 24，引用双向一致
- [ ] 最终文件保存到 `investment-research/{TICKER}/weekly/{YYYY-WW}/`
- [ ] 输出语言：简体中文

---

## 错误处理

| 情况 | 处理 |
| :--- | :--- |
| `fetch_weekly_price.py` 失败（yfinance 限流） | 重试一次；仍失败则改用 WebSearch 抓 Yahoo Finance 历史页面截取数字，并在 References 标注来源 |
| 找不到 ticker 板块 ETF | 标注"板块 ETF 未识别"，跳过 §6.1 价格部分但仍保留同行对比 |
| 本周无新闻命中（罕见） | 报告仍按结构产出，但在每节"无重大事件"，并在覆盖度自检里如实标 0–1 分 |
| 财报场景但分析师反应 < 3 家 | 在 §5.1.4 标注"分析师反应数据不足"并加入下周关注点跟进 |
| WebSearch 返回付费墙文章 | 引用时仍写完整 URL，但在标题后加 "(paywalled)" 说明 |
