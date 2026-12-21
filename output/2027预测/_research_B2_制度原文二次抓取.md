# 《2027年酒店行业全景分析预测》「制度性原文」二次抓取工作底稿

- 抓取日期：2026-12-22
- 范围：任务书列出的 10 个「制度性原文」未查到项
- 取数工具：web_search（minimax 检索）；直连抓取（本机无 python，改用 node 自建 fetch/raw 脚本，见 §7）；MCP rustxng（本次检索引擎大面积超时/无结果，未取得有效页面，仅作辅助）
- 硬纪律执行情况：
  1. 任务书中的文件名称、文号、发布机构、日期全部按「待核验问题」处理，凡与一手原文不一致处已在 §1 逐条更正，并给出来源。
  2. 所有「逐字摘录」均来自本次实际抓取到的页面/PDF 文本层；未抓到的条款一律写「未查到」，不做任何估算或凭印象复述。
  3. 未写入 memory/ 与 MEMORY.md（按任务书第 4 条）。
  4. 本文件为工作底稿，不是正式交付件；对外引用需按报告口径再核。

---

## 1. 任务书待核验项的核验与更正（硬纪律第 1 条）

| # | 任务书写法 | 核验结果 | 一手依据 | 状态 |
|---|---|---|---|---|
| 1 | 《旅游饭店星级的划分与评定》GB/T 14308—2023 | **版本号、发布/实施日期均属实**（发布 2023-11-27，实施 2024-03-01，全部代替 GB/T 14308-2010，现行有效） | 全国标准信息公共服务平台 std.samr.gov.cn 标准详情页；国家标准全文公开系统 openstd.samr.gov.cn | 已核实 |
| 2 | 《旅游民宿基本要求与等级划分》GB/T 41648—2022 | **版本号、发布/实施日期均属实**（发布 2022-07-11，实施 2023-02-01，现行；标准计划号 20171842-T-420） | 同上 | 已核实 |
| 3 | 华安锦江 REIT「2026-10-30 上市」 | **属实**（上交所《上市交易公告书》2026-10-27 披露；《上市交易提示性公告》2026-10-30） | 上交所基金公告接口（fundCode=508609） | 已核实 |
| 4 | 「2026-06-23 获证监会注册批复（**上证REITs〔审〕〔2026〕10 号**）」 | **更正**：上证REITs（审）〔2026〕10 号是上交所**无异议函**文号（交易所审核环节），**不是**证监会注册批复文号；证监会注册批复文号为 **证监许可〔2026〕1162 号**（2026-05-14 出具，2026-06-22 官网披露）。上交所项目页「基金注册批复文号」字段恒为「-」（不公示） | 上交所 query.sse.com.cn ZQ_XMLB 接口字段 WEN_HAO / REG_APRV_WEN_HAO | **已更正** |
| 5 | 「发改办投资〔2025〕991 号，2025-11-15」 | **属实**（成文并印发 2025-11-15） | 上海市政府信息公开全文转载；西藏自治区发改委转载；中国政府网政策库 | 已核实 |
| 6 | 「发改投资〔2024〕1014 号，2024-07-26」 | **属实**（ndrc 网站发布 2024/07/26；通知落款 2024 年 7 月 6 日；**自 2024 年 8 月 1 日起实施**） | ndrc.gov.cn 通知页 | 已核实 |
| 7 | 「PIP（Periodic Product Improvement）」 | **更正**：酒店行业 PIP 的通行含义是 **Property Improvement Plan（业主改善计划／品牌改造清单）**，不是 Periodic Product Improvement | 见 §3 目标 8 的引文与注释 | **已更正** |
| 8 | 任务书隐含「上交所已公示酒店 REIT 的注册批复原文」 | **更正**：上交所 REITs 项目动态页**不公示**基金注册批复文号（字段为「-」），其公示的是无异议函文号与四类申报文件；注册批复须到证监会行政许可公示口径查 | 同 #4 | **已更正** |

> 附带发现（影响 2027 预测口径）：**2025 年版《行业范围清单》第 11 条出现了「四星级及以上酒店项目」，而 2024 年 1014 号附件《申报要求》第 11 条没有这句话**——酒店资产可入池的口径是 2025-11 才放宽到「四星级及以上酒店项目」独立成项。逐字见 §3 目标 5。

---

## 2. 十条目标的三态判定总表

| # | 目标 | 三态判定 | 一句话结论 | 主要一手来源 |
|---|---|---|---|---|
| 1 | 国标全文公开系统能否公开查阅《旅游饭店星级的划分与评定》正本全文＋版本号＋实施日期 | **已获取原文** | 能公开在线查阅（openstd 提供在线预览，正本 51 页）；GB/T 14308-2023，2023-11-27 发布、2024-03-01 实施 | openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=7CCF40654C89E4ABFE6839B1067216B1；std.samr.gov.cn/gb/search/gbDetailedCNF?id=0B4529DE0F4EFCAFE06397BE0A0A46CC |
| 2 | 《旅游民宿基本要求与等级划分》正本全文＋版本号＋实施日期 | **已获取原文** | 能公开在线查阅；GB/T 41648-2022，2022-07-11 发布、2023-02-01 实施 | openstd…hcno=2E96A4B6C7B13B97FC67FD71736EAF01；std.samr.gov.cn/gb/search/gbDetailed?id=E3C42FB7ACAA2086E05397BE0A0A19F0 |
| 3 | 上交所/深交所：酒店类公募 REITs 的受理通知、注册批复、上市公告书原文页与文号 | **部分已获取原文（上交所）／部分未取到（深交所）** | 上交所侧已拿到项目动态原文接口、受理反馈意见 PDF、基金合同/招募说明书四版、上市交易公告书 PDF；深交所「华泰紫金华住安住」侧拿到受理/审核/注册批复文号，**未取到深交所原文 PDF 直链** | sse.com.cn 项目动态页 + query.sse.com.cn 接口 + static.sse.com.cn PDF；reits.szse.cn |
| 4 | 中证指数：酒店类/消费基础设施类 REIT 指数的一手编制方案页 URL | **已获取原文（通用 REIT 指数）／细分主题指数未查到** | 中证官方仅 932006「中证REITs(收盘)」与 932047「中证REITs全收益」两支，编制方案 PDF 一手可下；**未见**以酒店或消费基础设施为主题的细分 REIT 指数 | oss-ch.csindex.com.cn 编制方案 PDF；csindex 公告 id=15291 |
| 5 | 《REITs 项目行业范围清单（2025 年版）》完整附件 PDF＋酒店条款完整上下文 | **已获取原文（全文 15 条已逐字）** | 清单全文 15 个行业条目全部拿到，酒店相关在第 6、10、11 条；附件 PDF 链接见 §3 目标 5 | gov.cn 政策库、上海市政府、西藏发改委转载 |
| 6 | 发改委 1014 号通知＋附件《申报要求》全文（运营时间/评估净值/面积占比逐字） | **已获取原文（正文＋附件原件）** | 正文取自 ndrc.gov.cn；附件《基础设施REITs项目申报要求》取自发改委自有附件 PDF/OFD 原件并完成全文文本层提取 | ndrc.gov.cn；P020240726542821941373.pdf；P020240726543386065613.ofd |
| 7 | 境内上市酒店集团 20-F/年度报告：特许经营期限、管理合同期限、品牌授权到期处理 | **已获取原文（华住、亚朵）／首旅未查到** | 华住 FY2025 20-F 给出 8–10 年（华住系）/10–15 年（DH）、15–20 年（管理合同）等期限与到期续约机制；亚朵 20-F 给出商标 10 年+10 年续展与备案要求；**首旅酒店 SEC 20-F 检索不到** | sec.gov EDGAR 原文 htht-20251231x20f.htm、atat-20251231x20f.htm |
| 8 | 品牌方 PIP 翻新标准的投资额门槛或周期公开资料 | **检索失败（中国品牌方官方口径）／已获取（美国品牌 FDD 口径的二手引述）** | 华住/锦江/亚朵官网与公开招商页**未公布 PIP 投资额门槛**；可引用的数值全部来自美国品牌加盟披露文件（FDD）体系的二手引述 | jetstreamtech.io（引 Fairfield by Marriott FDD 2023、HVS 2017、Hunter Hotel Advisors 2024） |
| 9 | 酒店「挂牌转让到成交」的月数统计（官方/协会口径） | **检索失败（无官方月数口径）** | 未查到任何官方或行业协会发布的「挂牌→成交月数」统计口径；仅有成交率统计（仲量联行）、个案月数与平台自统计 | 澎湃新闻、维科号（引仲量联行）；36 氪；指点财经 |
| 10 | 「到期必须重新招标」类条款原文 | **检索失败（不存在此类规则性条款）／已获取（个案招标公告原文）** | 现行中国法规**未见**「到期必须重新招标」的强制条款；可核的只有个案招标/重新招标公告原文 | 山东产权交易中心系（海阳十里金滩）、四川省公共资源交易信息网（会东国资）、全国公共资源交易平台（重新招标案例） |

---

## 3. 逐目标原文摘录

### 目标 1｜GB/T 14308-2023《旅游饭店星级的划分与评定》

**核验状态：已获取原文（一手页面）**

- 页面标题：国家标准 - 全国标准信息公共服务平台 →《旅游饭店星级的划分与评定 / Classification and accreditation for star-rated tourist hotels》
- 来源 URL：
  - 标准详情页：https://std.samr.gov.cn/gb/search/gbDetailedCNF?id=0B4529DE0F4EFCAFE06397BE0A0A46CC
  - 国家标准全文公开系统：https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=7CCF40654C89E4ABFE6839B1067216B1
  - 在线预览页（需先取会话 Cookie）：https://openstd.samr.gov.cn/bzgk/std/showGb?type=online&hcno=7CCF40654C89E4ABFE6839B1067216B1&request_locale=zh_CN
- 文号／日期：标准号 GB/T 14308-2023；发布日期 2023-11-27；实施日期 2024-03-01；全部代替 GB/T 14308-2010

**逐字摘录（std.samr.gov.cn 详情页）**

> 旅游饭店星级的划分与评定
> Classification and accreditation for star-rated tourist hotels
> 国家标准　推荐性　现行
> 标准状态　发布于 2023-11-27　实施于 2024-03-01
> 基础信息　标准号 GB/T 14308-2023　发布日期 2023-11-27　实施日期 2024-03-01　全部代替标准 GB/T 14308-2010
> 归口单位 全国旅游标准化技术委员会　执行单位 全国旅游标准化技术委员会　主管部门 文化和旅游部（文化）
> 起草单位 文化和旅游部　北京第二外国语学院　中国旅游饭店业协会

**逐字摘录（openstd 全文公开系统页面）**

> <button style="margin-right:20px" data-value="7CCF40654C89E4ABFE6839B1067216B1" class="btn ck_btn btn-sm btn-primary">在线预览</button>
> <button style="margin-right:20px" data-value="7CCF40654C89E4ABFE6839B1067216B1" class="btn xz_btn btn-sm btn-warning app-hide">下载标准</button>
> <title>在线预览|GB/T 14308-2023</title>　…　<span id="numPages" class="toolbarLabel">/51</span>

> **判定说明**：正本全文**可公开在线预览**（51 页），页面同时提供「下载标准」入口；即 GB/T 14308-2023 属可全文公开查阅的标准。同一平台上的上一版 GB/T 14308-2010 页面显示「废止于 2024-03-01」。

### 目标 2｜GB/T 41648-2022《旅游民宿基本要求与等级划分》

**核验状态：已获取原文（一手页面）**

- 来源 URL：
  - 标准详情页：https://std.samr.gov.cn/gb/search/gbDetailed?id=E3C42FB7ACAA2086E05397BE0A0A19F0
  - 全文公开系统：https://openstd.samr.gov.cn/bzgk/gb/newGbInfo?hcno=2E96A4B6C7B13B97FC67FD71736EAF01
- 文号／日期：GB/T 41648-2022；发布日期 2022-07-11；实施日期 2023-02-01；标准计划 20171842-T-420

**逐字摘录**

> 旅游民宿基本要求与等级划分
> Basic requirements and classification for homestay inn
> 国家标准　推荐性　现行
> 标准状态　发布于 2022-07-11　实施于 2023-02-01
> 基础信息　标准号 GB/T 41648-2022　发布日期 2022-07-11　实施日期 2023-02-01　标准计划 20171842-T-420
> 归口单位 全国旅游标准化技术委员会　执行单位 全国旅游标准化技术委员会　主管部门 文化和旅游部（文化）
> 起草单位 中华人民共和国文化和旅游部　浙江旅游职业学院　浙江省文化和旅游厅

> **判定说明**：同样提供「在线预览 / 下载标准」按钮，**正本全文可公开查阅**。

### 目标 3｜交易所侧酒店类 REITs 原文

#### 3.1 上交所·华安锦江封闭式商业不动产证券投资基金（508609）

**核验状态：已获取原文**

- 项目动态页（人可读入口）：https://www.sse.com.cn/reits/info/index_detail.shtml?audit_id=d1e2d169bad04e489952ab042b62c577
- 底层数据接口（页面 JS 取数口径）：query.sse.com.cn/commonSoaQuery.do?sqlId=ZQ_XMLB&audit_id=d1e2d169bad04e489952ab042b62c577&isPagination=false（项目基本信息）；sqlId=ZQ_GGJG（披露文件）；sqlId=REITS_BULLETIN&fundCode=508609&startDate=…&endDate=…（基金公告）

**逐字摘录（接口返回的项目基本信息字段）**

> "AUDIT_NAME":"华安锦江封闭式商业不动产证券投资基金"
> "WEN_HAO":"上证REITs（审）〔2026〕10号"
> "REG_APRV_WEN_HAO":"-"
> "ACCEPT_DATE":"2026-01-29"
> "AUDIT_STATUS":"12"　（页面映射为「注册生效」）
> "PUBLISH_DATE":"2026-05-14"
> "WRITER_NAME":"华安基金管理有限公司"　"FULL_NAME":"上海锦江资产管理有限公司"
> "PRIORITY_NAME":"华安资产-锦江商业不动产1号资产支持专项计划"　"PLAN_ISSUE_AMOUNT":"17"

**逐字摘录（披露文件清单，ZQ_GGJG 接口 FILE_TITLE／FILE_TIME／FILE_PATH）**

> 1-2 华安锦江封闭式商业不动产证券投资基金基金合同（草案）.pdf　2026-01-29
> 1-2 华安锦江封闭式商业不动产证券投资基金基金合同（草案）-修改稿.pdf　2026-04-21
> 1-2 华安锦江封闭式商业不动产证券投资基金基金合同（草案）-注册稿.pdf　2026-06-23
> 1-2 华安锦江封闭式商业不动产证券投资基金基金合同（草案）-封卷稿.pdf　2026-04-22
> 1-3 …托管协议（草案）[.pdf / -修改稿.pdf / -注册稿.pdf / -封卷稿.pdf]
> 1-4-1 …招募说明书（草案）[.pdf / -修改稿.pdf / -注册稿.pdf / -封卷稿.pdf]
> 1-5 …法律意见书[.pdf / -修改稿.pdf / -注册稿.pdf / -封卷稿.pdf]
> 关于华安锦江封闭式商业不动产证券投资基金上市及华安资产-锦江商业不动产1号资产支持专项计划资产支持证券挂牌转让申请受理反馈意见.pdf　2026-02-26
> 3-1 关于《…受理反馈意见》的答复.pdf　2026-04-21

文件直链模板（base = https://static.sse.com.cn/bond）：
- 受理反馈意见：https://static.sse.com.cn/bond/bridge2/disclosure/announcement/c/202602/d1e2d1_20260226_PFZC.pdf
- 反馈意见答复：https://static.sse.com.cn/bond/bridge2/disclosure/announcement/c/202604/d1e2d1_20260421_DFLU.pdf
- 基金合同（注册稿）：https://static.sse.com.cn/bond/bridge2/disclosure/announcement/c/202606/d1e2d1_20260623_G9ZU.pdf
- 招募说明书（注册稿）：https://static.sse.com.cn/bond/bridge2/disclosure/announcement/c/202606/d1e2d1_20260623_OJ0J.pdf

**逐字摘录（REITS_BULLETIN 接口返回的公告标题与路径）**

> "title":"华安锦江封闭式商业不动产证券投资基金上市交易公告书"　"sseDate":"2026-10-27"　"url":"/disclosure/fund/announcement/c/new/2026-10-27/508609_20261027_DP6P.pdf"
> "title":"华安锦江封闭式商业不动产证券投资基金上市交易提示性公告"　"sseDate":"2026-10-30"　"url":"/disclosure/fund/announcement/c/new/2026-10-30/508609_20261030_SARV.pdf"
> "title":"华安锦江封闭式商业不动产证券投资基金关于原始权益人基金份额增持计划的公告"　2026-11-04

上市交易公告书 PDF 直链：https://static.sse.com.cn/disclosure/fund/announcement/c/new/2026-10-27/508609_20261027_DP6P.pdf （本次已下载，1,158,820 字节，application/pdf；本机无 PDF 文本抽取库，未逐字提取其正文条款）

**受理反馈意见文号（转录自该 PDF 的公开转录页，非上交所官网字段）**

> 「上海证券交易所关于华安锦江封闭式商业不动产证券投资基金上市及华安资产-锦江商业不动产1号资产支持专项计划资产支持证券挂牌转让申请受理反馈意见　**20260129R0002**　华安基金管理有限公司、华安未来资产管理（上海）有限公司：根据《中国证监会关于推出商业不动产投资信托基金试点的公告》…」
> 转录来源：https://fund.eastmoney.com/gonggao/508609,AN202602261820069590.html　（状态：二手转录，原文 PDF 直链已在上表列出，未逐页比对）

**注册批复（更正后）**

- 证监会注册批复文号：**证监许可〔2026〕1162 号**，2026-05-14 出具，2026-06-22 证监会官网披露（同一批次另有光大安石商业 REIT：证监许可〔2026〕1165 号）。
- 状态：**二手转述已获取、批复书 PDF 原件未取到**（检索路径见 §4）。
- 出处（二手转述）：http://mp.cnfol.com/57779/article/1782223203-142511767.html ；https://www.guandian.hk/article/20260730/578819.html

#### 3.2 深交所·华泰紫金华住安住封闭式商业不动产证券投资基金（181002）

**核验状态：部分获取（受理/审核/注册批复环节已核验；深交所原文 PDF 直链未取到）**

- 平台入口：https://reits.szse.cn/index ；项目动态栏目：https://reits.szse.cn/reits/projectdynamic/index.html （页面为 JS 渲染，本次未定位到其数据接口）
- 逐字摘录（基金管理人发售公告转录页，标注为二手转录）：

> 重要提示
> 1、**华泰紫金华住安住封闭式商业不动产证券投资基金**（以下简称「本基金」）已于 **2026 年 8 月 13 日获证监许可〔2026〕2070 号**文准予注册。本基金场内简称为华泰华住安住 REIT，基金代码为 **181002**。
> 2、本基金是不动产基金，运作方式为契约型封闭式，存续期限自基金合同生效日后 **32 年**…
> 4、中国证监会准予本基金发售的基金份额总额为 **5 亿份**…初始战略配售基金份额数量为 3.6 亿份，占 72%…其中，原始权益人及其同一控制下的关联方拟认购数量为 1 亿份，占 20%…
> 5、本基金的询价工作已于 2026 年 9 月 23 日完成…确定本基金的份额发售价格为 **2.329 元/份**…
> 6、本基金募集期为 **2026 年 10 月 19 日起至 2026 年 10 月 20 日**止
> 转录来源：https://fund.eastmoney.com/gonggao/181002,AN202609281829960776.html

- 另核到：深交所《基金合同生效公告》公告送出日期 2026-10-28（深交所，2026-10-27 披露；转载：https://bbs.reits.tech/post/927，状态：二手转录，原文直链未取到）。
- 受理与审核时点（二手核验）：深交所受理 2026-02-05；2026-02-27 收到审核问询函；2026-07-23 深交所官网显示审核状态为「通过」。状态：**未取到深交所受理通知/问询函/无异议函原文 PDF**。

### 目标 4｜中证指数：REIT 指数一手编制方案

**核验状态：已获取原文（通用 REIT 指数）；酒店/消费基础设施细分主题指数未查到**

- 编制方案 PDF（一手原件，已下载校验 200/application/pdf）：
  - 中证REITs(收盘)指数（932006）：https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/indices/detail/files/zh_CN/932006_Index_Methodology_cn.pdf
  - 中证REITs全收益指数（932047）：https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/indices/detail/files/zh_CN/932047_Index_Methodology_cn.pdf
  - 指数单张（factsheet，932006）：https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/indices/detail/files/zh_CN/932006factsheet.pdf
- 指数浏览器页：https://www.csindex.com.cn/#/indices/family/detail?indexCode=932006
- 修订公告：https://www.csindex.com.cn/#/about/newsDetail?id=15291 ；首发公告：https://www.csindex.com.cn/#/about/newsDetail?id=14532

**逐字摘录（修订公告，2024-06-21）**

> 关于修订中证REITs(收盘)指数和全收益指数编制方案的公告
> 为进一步提升指数可投资性，中证指数有限公司决定修订中证REITs(收盘)指数和中证REITs(收盘)全收益指数的编制方案。此次修订内容包括:
> 中证REITs(收盘)指数:(1)增加可投资性筛选条件:当沪深市场上市REITs数量达50只后,对样本空间内的REITs按照过去一年日均成交金额由高到低排名,剔除排名位于后10%的REITs;(2)增加"前五大样本权重合计不超过40%"权重上限约束。
> 指数编制方案其余部分保持不变。
> 中证REITs(收盘)全收益指数:(1)指数名称和指数简称分别修订为"中证REITs全收益指数"、"中证REITs全收益";(2)指数代码修订为"932047";(3)可投资性筛选条件与加权方式的调整与中证REITs(收盘)指数相同。指数编制方案其余部分保持不变。
> 上述编制方案的修订将于2024年6月24日实施。修订后的编制方案见中证指数有限公司网站(www.csindex.com.cn)。
> 中证指数有限公司　2024年6月21日

**逐字摘录（首发公告，2022-12-09／发布 2022-12-15）**

> 中证指数有限公司将于2022年12月15日正式发布中证REITs(收盘)指数,为市场提供更多投资标的。
> 中证REITs(收盘)指数选取沪深市场中满足一定流动性条件和上市时间要求的公开募集基础设施证券投资基金(REITs)作为指数样本,以反映沪深市场上市REITs的整体表现。

> **细分指数核验结果**：在中证指数官网指数浏览器与公告检索中，**未见**以「酒店」或「消费基础设施」为主题的细分 REIT 指数；官方现有 REITs 主题指数为 932006 与 932047 两支。状态：**未查到（且无发布计划证据）**。

### 目标 5｜《基础设施领域不动产投资信托基金（REITs）项目行业范围清单（2025 年版）》

**核验状态：已获取原文（正文全文 15 条逐字）**

- 文号／日期：发改办投资〔2025〕991 号；成文并印发 2025 年 11 月 15 日
- 一手/权威转载 URL：
  - 中国政府网政策库（含附件 PDF）：https://www.gov.cn/zhengce/zhengceku/202512/content_7050017.htm
  - 上海市人民政府信息公开全文：https://cdn.shanghai.gov.cn/rzfwgj/20260112/2df7adba89bd4a33a8f4c8213cbe68e6.html
  - 西藏自治区发展和改革委员会转载：https://drc.xizang.gov.cn/zsyz/zc/202512/t20251203_512265.html
  - 昌吉市人民政府（附件《…清单（2025 年版）》.pdf）：https://www.cjs.gov.cn/gk/fczrfmqc/954981.htm

**逐字摘录（通知正文，上海市政府全文页）**

> 国家发展改革委办公厅关于印发《基础设施领域不动产投资信托基金（REITs）项目行业范围清单（2025年版）》的通知
> 发改办投资〔2025〕991号
> 各省、自治区、直辖市及计划单列市、新疆生产建设兵团发展改革委，有关中央企业：
> …………
> 《清单》范围内符合条件的项目应严格按照《国家发展改革委关于全面推动基础设施领域不动产投资信托基金（REITs）项目常态化发行的通知》（发改投资〔2024〕1014号）等常态化推荐发行阶段有关政策要求进行申报。各省级发展改革部门、有关中央企业要坚持"优中选优"，严格把关项目质量，强化风险意识，高质量做好项目申报工作。
> 我委将根据新形势新要求并结合各方面意见，适时修订《清单》，并动态完善有关项目申报要求，更好发挥基础设施REITs服务实体经济发展的作用。
> 国家发展改革委办公厅
> 2025年11月15日

**逐字摘录（清单正文：酒店相关三条完整上下文）**

> 基础设施领域不动产投资信托基金（REITs）项目行业范围清单（2025年版）
> 下列行业领域范围内，全国各地区符合条件的项目均可申报。
> …………
> 6.园区基础设施。位于自由贸易试验区、国家级新区、国家级与省级开发区、战略性新兴产业集群的研发平台、工业厂房、创业孵化器、产业加速器、产业发展服务平台等园区基础设施项目。其中，国家级与省级开发区以《中国开发区审核公告目录（2018年版）》发布名单为准，2018年以后的开发区需取得国务院或省级人民政府的批复文件，战略性新兴产业集群以国家发展改革委公布名单为准。**若纳入项目底层资产的单体建筑中包含物理上不可分割、产权上归属于同一发起人（原始权益人）的酒店和配套底商，且占同一单体建筑面积比例不超过30%的，可纳入项目底层资产。**
> …………
> 10.文化旅游基础设施。包括自然文化遗产、国家AAAAA级和AAAA级旅游景区项目。**在景区规划范围内、产权上归属于同一发起人（原始权益人）的配套旅游酒店可纳入项目底层资产。**
> 11.消费基础设施。包括百货商场、购物中心、商业街区、农贸市场等城乡商业网点项目，家居、建材、纺织等各类消费品市场项目，保障基本民生的社区商业项目，体育场馆项目，以及商旅文体健等多业态融合的商业综合体项目。**与上述消费基础设施物理上不可分割、产权上归属于同一发起人（原始权益人）的酒店和商业办公用房，可纳入项目底层资产，其建筑面积占底层资产总建筑面积比例合计原则上不得超过30%，特殊情况下最高不得超过50%。四星级及以上酒店项目。**
> 12.商业办公设施。超大特大城市的超甲级、甲级商务楼宇项目。
> 13.养老设施。依法登记并在民政部门备案的养老项目。
> 14.城市更新设施。老旧街区、老旧厂区更新改造项目，以及涵盖上述多种资产类型的城市更新综合设施项目。
> 15.符合国家重大战略、发展规划、产业政策等要求的其他基础设施项目。
> 对于租赁住房、消费基础设施、商业办公设施、养老设施、城市更新设施等领域项目，发起人（原始权益人）应为开展相关业务的独立法人主体，不得从事商品住宅开发业务。

> **口径提示**：第 11 条末尾「四星级及以上酒店项目」为 2025 年版新增表述；2024 年 1014 号附件《申报要求》第 11 条无此句（逐字对比见 §3 目标 6）。

### 目标 6｜发改投资〔2024〕1014 号通知＋附件《基础设施REITs项目申报要求》

**核验状态：已获取原文（正文页 + 附件 PDF/OFD 原件，已完成全文文本层提取）**

- 通知页（ndrc.gov.cn，一手）：https://www.ndrc.gov.cn/xxgk/zcfb/tz/202407/t20240726_1392003.html
- 附件原件（发改委自有服务器）：
  - PDF：https://www.ndrc.gov.cn/xxgk/zcfb/tz/202407/P020240726542821941373.pdf
  - OFD：https://www.ndrc.gov.cn/xxgk/zcfb/tz/202407/P020240726543386065613.ofd
- 文号／日期：发改投资〔2024〕1014 号；ndrc 网页发布 2024/07/26；通知落款 2024 年 7 月 6 日；**自 2024 年 8 月 1 日起实施**

**逐字摘录（通知正文关键条款，ndrc.gov.cn）**

> 一、全面推动基础设施REITs常态化发行。……
> 二、积极主动适应常态化发行要求。……对照本通知要求逐项核查基本条件符合性……
> 三、准确把握推荐重点。我委将……改进《基础设施领域不动产投资信托基金（REITs）项目申报要求》（简称《申报要求》），确保申报推荐有据可依、有章可循。……对法规政策、监管规则、公司章程等有明确规定的事项，如企业内部决策、国资转让、分拆上市、融资限制、税收缴纳等，发起人（原始权益人）应依法依规自行办理。
> 四、切实提高推荐效率。……
> 五、压紧压实各方责任。……
> 本通知自2024年8月1日起实施。此前我委印发的有关文件与本通知不一致的，以本通知为准。我委已正式受理以及已推荐至中国证监会的基础设施REITs项目，继续按照原申报要求执行，回收资金使用方面可根据项目实际申请按照本通知要求调整使用方案。
> 附件：基础设施领域不动产投资信托基金（REITs）项目申报要求
> 国家发展改革委
> 2024年7月6日

**逐字摘录（附件《基础设施REITs项目申报要求》——运营时间、评估净值、面积占比）**

> 提取方式：下载 ndrc 自有的 .ofd 附件原件后解压读取文本层（页面文本按版面坐标还原）。**说明：OFD 文本层中阿拉伯数字常被排到相邻文本对象，本次逐字摘录已按同源转录（上海市/西藏转载文本、宁夏申报指南、六安市发改委答复）交叉核对数字位置；条款文字本身来自发改委原件文本层。**

> （三）运营收益良好。项目运营时间原则上不低于3年。对于能够实现长期稳定收益的项目，可适当降低运营年限要求。不存在可能对未来长期稳定运营产生重大影响的风险因素。
> 项目收益来源合理分散，直接或穿透后应来源于多个现金流提供方；因商业模式或者经营业态等原因，现金流提供方较少的，商业模式应合理稳定，重要现金流提供方应当资质优良，财务状况稳健。项目收入来源中包含政府补贴的，应为按行业统一规定提供的补贴、不得为针对特定项目的专门补贴。
> 项目现金流投资回报良好，近3年经营性净现金流均为正。最近3个会计年度的平均息税折旧摊销前利润（或经营性净现金流），不低于未来3个会计年度平均预计息税折旧摊销前利润（或经营性净现金流）的70%；对于运营时间不足3年但能够实现长期稳定收益的项目，在确保风险可控的前提下，可合理确定相关要求。

> （四）资产规模符合要求。对于首次发行基础设施REITs项目，当期目标不动产评估净值原则上不低于10亿元（租赁住房项目和养老设施项目不低于8亿元）。发起人（原始权益人）具有较强扩募能力，以控股或相对控股方式持有、基本具备发行基础设施REITs条件的各类资产合计规模（如高速公路通车里程、园区建筑面积、污水处理规模等）原则上不低于拟首次发行资产规模的2倍。对于因行业共性原因导致确实缺乏其他可扩募资产的项目，以及首次发行规模超50亿元的项目，可适当放宽可扩募资产规模要求。对于已发行基础设施REITs新购入项目，不作规模要求。同一发起人（原始权益人）所属的同类项目，原则上应通过同一基础设施REITs平台以新购入方式发行上市。

> （二）底层资产完整。项目原则上应将实现资产功能作用所必需的、不可分割的各组成部分完整纳入底层资产范围；特殊情况下无法全部纳入底层资产的，应采取有力举措保障底层资产运营管理的稳定性。**对于园区基础设施等项目，鼓励将资产所属同一建筑物全部纳入底层资产，特殊情况下未纳入部分资产占单体建筑的面积原则上不得超过30%，最高不得超过50%。**

> 11.消费基础设施。包括百货商场、购物中心、商业街区、农贸市场等城乡商业网点项目，家居、建材、纺织等各类专业市场项目，以及保障基本民生的社区商业项目。**与消费基础设施物理上不可分割、产权上归属于同一发起人（原始权益人）的酒店和商业办公用房，可纳入项目底层资产，其建筑面积占底层资产总建筑面积比例合计原则上不得超过30%，特殊情况下最高不得超过50%。**

> 4.如使用集体土地，应说明集体土地产权人与项目公司之间的关系，提供相关协议文件，以及订立该等协议经相关有权主体同意情况。**如存在外部租赁用地，租赁期限不得超过20年。**如项目公司使用土地的剩余年限少于基金存续期限，应说明相关情况。

> （五）参与方经营状况良好。……对于租赁住房、消费基础设施、养老设施等类型项目，发起人（原始权益人）应为开展相关业务的独立法人主体，不得从事商品住宅开发业务。

> **对比要点**：附件《申报要求》第 11 条（消费基础设施）**没有**「四星级及以上酒店项目」字样；该字样仅见于 2025 年版《行业范围清单》第 11 条。

### 目标 7｜境内上市酒店集团 20-F／年报中的合同期限条款

#### 7.1 华住集团（H World Group，HTHT，CIK 0001483994）

**核验状态：已获取原文（一手 SEC 原文）**

- 文件：Form 20-F，报告期 2025-12-31，提交日 2026-04-24
- 原文 URL：https://www.sec.gov/Archives/edgar/data/1483994/000110465926048058/htht-20251231x20f.htm

**逐字摘录**

> Our franchise agreements for our franchised hotels typically run for an initial term of eight to ten years under legacy Huazhu, and for our hotels under Deutsche Hospitality, 10 to 15 years.

> Our franchise and management agreements for manachised hotels typically run for an initial term of eight to ten years under legacy Huazhu, and for our hotels under Deutsche Hospitality, 15 to 20 years.

> Term of service: our franchise agreements for our franchised hotels typically run for an initial term of eight to ten years and may be extended upon mutual agreement between us and the franchisee three months prior to the expiration of the franchise agreements.

> Term of service: our franchise and management agreements for our manachised hotels typically run for an initial term of eight to ten years and may be extended upon mutual agreement between us and the franchisee three months prior to the expiration of the franchise and management agreements.

> Our intangible assets consist primarily of brand names, master brand agreements, franchise or manachise agreements, and our purchased software.

> Brand names and master brand agreements are considered to have indefinite lives.

> Almost all the brand names and master brand agreement acquired by the Group are considered to have indefinite useful lives since there are no legal, regulatory, contractual, competitive, economic or other factors that limit the useful lives of these brands and these brands can be renewed at nominal cost.

> 风险因素（逐字）：franchise agreements are terminated early or are not renewed on satisfactory terms upon expiration, our revenue and profit may decrease in the future

#### 7.2 亚朵（Atour Lifestyle，ATAT，CIK 0001853717）

**核验状态：已获取原文（一手 SEC 原文）；但「特许经营/管理合同初始年限」未在 FY2025 20-F 中以明确数字表述**

- 文件：Form 20-F，报告期 2025-12-31，提交日 2026-04-17
- 原文 URL：https://www.sec.gov/Archives/edgar/data/1853717/000110465926044551/atat-20251231x20f.htm

**逐字摘录**

> In China, any entity engaging in franchise activities are subject to the supervision and administration of the Ministry of Commerce, or the MOC, and its local counterparts. Under the relevant regulations, franchisors are required to file their franchise agreements with the MOC or its local counterparts, and are required to report to the MOC regarding the franchise agreements that they executed, canceled, renewed or amended in the previous year within the first quarter of every year. Fifteen days after a franchisor first enters into a franchise agreement, the franchisor is required to make appropriate filing with the MOC or its local counterparts.

> Trademarks can be registered for a term of ten years and can be extended for another ten years if requested upon expiration of any ten-year term. Trademark license agreements must be filed with the Trademark Office.

> In addition, once our registered trademarks have expired, we will be able to renew our trademark registrations for another ten years upon paying a renewal fee. If we are unable to renew or maintain one or more trademark registrations, our ability to use such trademarks could be impaired, which could materially and adversely affect the performance of our existing franchise and management agreements…

> 风险因素（逐字）：Our franchise and management agreements could be terminated early and we may not be able to renew our existing franchise and management agreements or renegotiate new franchise and management agreements when they expire.

> Moreover, the term of lease for some of the properties of our franchisees is shorter than the typical term of our franchise and management agreements. We cannot assure you that upon expiration, these franchisees will be able to renew their leases in order to perform their franchise and management agreements with us.

> The Company generally enters into lease agreements with initial terms of 5 to 15 years.

> 另有逐字（合同属性判定风险）：given the uncertainties in the interpretation of relevant laws and regulations, our management agreements or trademark license agreements may be determined to be franchise agreements by the relevant authorities, in which case we may be required to obtain approvals or make filings for such activities…

#### 7.3 首旅酒店（BTG Hotels / BTG Homeinns）

**核验状态：检索失败（未检索到任何 20-F）**

- 已试路径：SEC company_tickers.json（无 HMIN 条目）；browse-edgar?company=BTG+Homeinns&type=20-F → 「No matching companies」；browse-edgar?company=BTG+Hotels&type=20-F → 「No matching companies」；EDGAR 全文检索 efts.sec.gov/LATEST/search-index?q="BTG Homeinns"&forms=20-F → 命中 5 条，全部为华住（HTHT）文件中提及 BTG Homeinns 的旧文（1999–2006 收购背景），**无首旅自身 20-F**。
- 结论：该主体在美国 SEC 的 20-F 序列中**未检索到**（可能与主体更名/退市/转为主要在 A 股披露有关）。**不估算任何条款数值。** 可替代的一手来源是上交所 A 股定期报告（600258），本轮未取。

### 目标 8｜品牌方 PIP 翻新标准的投资额门槛或周期

**核验状态：检索失败（中国品牌方官方口径）／已获取（美国品牌 FDD 口径的引述）**

- 释义更正（硬纪律第 1 条）：PIP = **Property Improvement Plan**，即品牌方要求业主为满足品牌标准而完成的改造清单，**不是**「Periodic Product Improvement」。

**逐字摘录（公开行业资料，引述 Fairfield by Marriott FDD 2023 / HVS / Hunter Hotel Advisors；状态：二手引述，未回 FDD 原件逐页比对）**

> A PIP starts with the brand reviewing the property. At Fairfield by Marriott, the owner pays a $12,000 fee (2023 figure) for the brand to review the hotel, decide which renovations and other work will bring it into good repair and up to current standards, including fire protection and life safety, and prepare the PIP (Fairfield by Marriott Franchise Disclosure Document 2023).

> PIPs also come around more often than they used to. In the US economy segment, owners could historically expect one about every 10 years, costing about 7.5% to 8% of revenue; brands now issue them more often, and cycles of seven years or less are not uncommon (PIPs in Perspective).

> What is a hotel PIP fee? … According to its 2023 disclosure, a PIP is effective for 12 months. Revising one before it expires costs $5,000, refreshing one that is 12 months past issue costs $6,000, and a new PIP after 24 months costs $12,000. If the work is not completed to the brand's satisfaction, each extra re-evaluation costs $10,000.

> Hampton by Hilton PIPs typically ran $20,000 to $30,000 per room for hotels built from 1990 to 1995 and $15,000 to $25,000 for newer ones, according to a 2017 HVS review, which also reported a brand estimate of about $15,000 per room for a typical hotel under the "Formula Blue" program. Midmarket PIPs ran $35,000 to $40,000 per key in 2024, according to Lee Hunter of Hunter Hotel Advisors.

> 来源：https://jetstreamtech.io/resources/glossary/property-improvement-plan （本次已抓取全文，8,275 字符）

- 已试路径与结果（检索失败项）：
  - 「锦江都城 加盟 官方 装修标准 投资额 改造 标准 官网 特许经营期限 年」→ 命中的均为第三方加盟招商站（51 加盟网等），**品牌方官网未公布 PIP 投资额门槛**；
  - 「site:marriottfranchise.com PIP …」→ 未命中品牌方官网页面（仅命中 FDD 二手解读站）；
  - 「酒店 招标 公告 按品牌方 PIP 标准 改造 投资 不低于 万元 每间客房」→ 未命中任何含投资额门槛的官方招标/加盟公告原文。
- 结论：**中国品牌方（华住/锦江/亚朵/首旅）官方渠道未公布 PIP 投资额门槛或固定周期**；可引用的数值仅为美国品牌加盟披露文件（FDD）体系口径，引用时须标注「美国口径、二手引述、2023–2024 年」。

### 目标 9｜酒店「挂牌转让到成交」的月数统计

**核验状态：检索失败（无官方/协会「月数」统计口径）**

- 已试路径（均未获月数口径）：
  - 「酒店 大宗交易 成交周期 挂牌 交割 中指研究院 仲量联行 2026 报告 平均 周期」
  - 「酒店资产 转让 挂牌 到 成交 平均 月数 统计 报告 2026 周期 折价 行业 数据」
  - 「酒店资产 交易 折价 挂牌 成交 中指研究院 2025」
- 可得的**非月数**统计口径（可用于替代论证，逐字）：
  - 仲量联行（经澎湃新闻/维科号转引，状态：二手转述）：「根据仲量联行整理的数据，2026年上半年国内酒店投资交易总额超过99亿元，交易规模同比上涨155.4%。同样在这半年时间，国内有441个价值千万级别的酒店资产登上法拍平台，最终完成交易的只有20个，整体成交率仅为4.5%。」｜「仲量联行统计，2026年前三季度内地酒店投资交易额124亿元，同比增长22.5%」｜出处：https://www.thepaper.cn/newsdetail_forward_34491339 ；http://www.weekhao.com/park/a21845882
  - 高力国际（2026 Q3 商业地产大宗交易报告，转引）：「第三季度全国酒店资产交易额约44.4亿元，其中上海两宗酒店交易就贡献了19.9亿元」｜出处：https://www.163.com/dy/article/LA46VUAT0552JI1P.html
- 可得的**个案月数**（单项目，非统计口径）：
  - 北京励骏酒店：2023 年对外挂牌报价 37 亿元 → 2024 年 33 亿元 → 2025 年 11 月报道 30 亿元（未成交）｜https://www.thepaper.cn/newsdetail_forward_34491339
  - 北京华尔道夫：「出现了挂牌一年多却迟迟没有成交的局面」｜https://m.36kr.com/p/3982570724808577
  - 重庆北碚悦榕庄：2024-08-09 首次挂牌至 2025-09-24 成交（约 13.5 个月、10 次拍卖，11.7% 折价）｜https://www.nbd.com.cn/articles/2025-12-31/4079890.html
  - 上海银湖酒店：2025-07-21 首次上架 14.27 亿元 → 第四次起拍价 8.93 亿元，2025-09-23 流拍｜同上
- 平台自统计（非资产产权转让口径）：「平台酒店成功转让平均周期达到33天」｜https://www.zhidiantu.com/newsdetail/id/2007744.html

### 目标 10｜「到期必须重新招标」类条款原文

**核验状态：检索失败（不存在此类规则性条款）／已获取（个案招标公告原文）**

- 已试路径：「国有酒店 委托经营管理合同 到期 重新招标 公告 2026 遴选 公共资源交易」「酒店 品牌 到期 重新招标 换牌 国资 酒店 托管经营管理 招标 期限 2025 2026」→ 检索到的全部为**个案公告**，未发现任何成文规则要求「到期必须重新招标」。

**逐字摘录（个案原文一：海阳十里金滩酒店委托运营管理服务项目公开招标，2026-10-09，山东产权交易中心综合交易系统）**

> 海阳建东工程项目管理有限公司受海阳市国本酒店管理有限公司的委托,现对海阳十里金滩酒店委托运营管理服务项目进行国内公开招标,欢迎合格的投标人前来投标。
> 二、项目基本情况
> 1、项目名称:海阳十里金滩酒店委托运营管理服务项目
> 2、项目类别:服务类
> 3、采购方式:公开招标
> 4、采购内容:海阳十里金滩酒店委托运营管理服务项目,本项目共一个包。
> 四、采购文件领取
> 2、采购文件领取截止时间:2026-10-14 17:00:00
> 出处（公告转载页）：http://www.zgggzy.com/jyxm/show.php?itemid=168439

**逐字摘录（个案原文二：全国公共资源交易平台「重新招标」案例，2026-04-21）**

> 酒店运营业务服务委托管理项目【重新招标】【重新招标】项目公告
> 中航招采科技(北京)有限公司受中航润信(青岛)航空科技服务有限公司的委托,对酒店客房前台等运行服务委托管理项目以公开招标方式组织采购……
> 4、本项目投标最高限价:265.00万元/年。
> 出处：https://www.ggzy.gov.cn/information/deal/html/b/0067/0101/20260421/0067ee551f4ede7f4a35b63cdbe235020fff.html

**逐字摘录（个案原文三：会东国资酒店品牌加盟管理/餐饮运营管理服务招标，2025-12-30）**

> 包1 采购一家供应商提供酒店品牌加盟管理服务，包2 采购餐饮运营管理服务；招标文件获取 2025-12-31 至 2026-01-07；投标截止/开标 2026-01-20 09:30
> 出处：https://ggzyjy.sc.gov.cn/jyxx/002010/002010001/20251230/c8368221-5c6a-4422-8f68-00380f05397b.html

---

## 4. 未查到项清单（三态分类 · 已试路径 · 失败原因 · 预计窗口）

| 目标 | 未查到项 | 三态 | 已试路径 | 失败原因 | 预计发布时间窗口 |
|---|---|---|---|---|---|
| 3（上交所） | 「基金注册批复文号」原文（上交所口径） | **不发布（非待发布）** | query.sse.com.cn ZQ_XMLB 接口读 REG_APRV_WEN_HAO | 该字段在上交所项目页恒为「-」，交易所**不公示**注册批复文号 | 无窗口（制度上不公示）；注册批复须走证监会行政许可公示 |
| 3 | 证监会注册批复书 PDF 原件（华安锦江 证监许可〔2026〕1162号） | **检索失败** | web_search「证监许可〔2026〕1162号 … csrc.gov.cn」「证监会准予 … 注册」 | 仅命中媒体转述（睿思网/观点网），未命中 csrc.gov.cn 直链 | 证监会行政许可决定书通常在作出后次一工作日于官网公示，本件 2026-05-14 出具、2026-06-22 公示，**按规律现已公示**，可按文号在 csrc.gov.cn「行政许可」栏目回捞 |
| 3（深交所） | 华住安住：受理通知 / 审核问询函 / 无异议函 / 上市交易公告书 PDF 直链 | **检索失败** | reits.szse.cn 平台首页与 /reits/projectdynamic/ 抓取（JS 渲染，无静态数据）；web_search 多种组合；转载站仅得二手转录 | 深交所公告直链在 disc.static.szse.cn 下，路径由公告流水号生成，本次未定位到对应直链 | 按规则：受理/问询在审核期内即时披露（已发生）；上市交易公告书一般**上市日前 2–3 个交易日**披露 → 参照上交所 508609「上市公告书 2026-10-27 / 上市 2026-10-30」的规律，华住安住（基金合同生效公告 2026-10-28）上市公告书**应已于 2026-10 下旬披露**，可按 181002 在深交所公告库按日期倒查 |
| 4 | 「酒店类/消费基础设施类」细分 REIT 指数编制方案 | **不存在/未查到** | csindex 指数浏览器 + 公告检索（14532、15291）+ oss-ch 文件路径枚举 | 官方 REITs 主题指数仅 932006、932047；未见细分主题指数 | 无发布计划证据；如后续发布，按中证指数公司公告节奏（近年 REITs 相关公告均为随方案修订即时发布） |
| 7 | 首旅酒店 20-F / 年报中特许经营与管理合同期限原文 | **检索失败（主体在 SEC 无 20-F 序列）** | company_tickers.json、browse-edgar（BTG Homeinns / BTG Hotels）、EDGAR 全文检索 forms=20-F | 命中均为华住文件中提及 BTG Homeinns 的旧文，无首旅自身 20-F | 首旅为上交所 A 股（600258）主体，定期报告按 A 股披露节奏（2026 年度报告应于 2027 年 4 月底前披露）→ 可改从 A 股年报/《特许经营》章节取条款 |
| 8 | 中国酒店品牌方 PIP 投资额门槛/固定周期（官方口径） | **检索失败（官方不公布）** | 品牌方官网/加盟页检索、marriottfranchise.com 域名限定检索、含「PIP＋投资不低于＋万元/客房」的招标公告检索 | 品牌方不公开 PIP 金额门槛与固定周期；公开数值仅见美国品牌 FDD 体系 | 无窗口（制度上不公开）；可替代来源：各酒店 REIT 招募说明书中的「资本性支出/装修储备」披露（季度/年度更新） |
| 9 | 「挂牌转让到成交」月数的官方/协会统计口径 | **检索失败（无此口径）** | 三组检索词（中指/仲量/高力/迈点等） | 机构只发布成交额与成交率，无「月数」口径；个案月数需自算 | 无窗口（无此类统计发布计划）；替代口径为「法拍成交率」（仲量联行，季度更新） |
| 10 | 「到期必须重新招标」的规则性条款 | **检索失败（不存在）** | 两组检索词覆盖招标/遴选/国资/托管经营管理 | 中国现行法规未见强制要求；只有个案公告 | 无窗口（无此规则）；相关制度性依据在《企业国有资产交易监督管理办法》（32 号令）的公开交易程序层面，不含「到期必须重招」 |

---

## 5. 检索工具与本轮可复现记录

- 本机 **python 不可用**（python / py 均未安装，toolbox/fetch.py 未能执行）→ 本轮以 node 自建脚本替代，脚本置于 toolbox/_wip/B2_制度原文二次抓取/（未污染 toolbox 根目录）。
- MCP rustxng：本轮 search 返回 0 条并报多个引擎超时（e-gov laws: http error / wiby、wikidata、wikipedia: timeout）→ 仅记录尝试，不作证据。
- 上交所/深交所页面均为 JS 渲染：上交所改走 query.sse.com.cn/commonSoaQuery.do（sqlId=ZQ_XMLB / ZQ_GGJG / REITS_BULLETIN），深交所本次未定位接口。
- openstd 在线预览需会话 Cookie（先 GET newGbInfo 再带 Referer 请求 showGb），已实现并确认可打开（GB/T 14308-2023 共 51 页）。

本轮落地原始件（toolbox/_wip/B2_制度原文二次抓取/）：

| 文件 | 内容 |
|---|---|
| out_C_ndrc1014.txt / raw_1014.html | 发改投资〔2024〕1014 号通知正文（ndrc 一手） |
| shenba_yaoqiu.pdf / shenba_yaoqiu.ofd / ofd_x/ | 附件《基础设施REITs项目申报要求》原件（PDF/OFD）及解压文本 |
| ofd_1014_附件申报要求.txt | 附件全文文本层（15 页） |
| out_D_sh991.txt | 发改办投资〔2025〕991 号清单全文（上海市政府公开页） |
| out_A_41648_samr.txt | GB/T 41648-2022 标准详情页文本 |
| openstd_14308_info.html / openstd_41648_info.html / showgb_*.bin | 国标全文公开系统页面与预览页 |
| sse_xm_list.json / sse_ggjg.json / sse_bulletin_508609.json | 上交所三份接口原始 JSON |
| sse_508609_上市交易公告书.pdf | 上交所上市交易公告书原件（1.16 MB） |
| cs_932006_factsheet.pdf / cs_932047_method.pdf | 中证指数指数单张与编制方案 PDF |
| edgar_HTHT_20F.html / .txt、edgar_ATAT_20F.html / .txt | 华住、亚朵 20-F 原文与纯文本 |
| efts_btg.json / btg_edgar.html / btg2.html | 首旅 20-F 检索留痕 |
| jetstream_pip.txt | PIP 术语与数值引述页全文 |
| szse_reits.html / szse_xmdt.html | 深交所 REITs 平台页面（留痕） |

---

## 6. 供报告作者注意的三处口径要点（仅陈述事实，不含建议）

1. **酒店资产入池口径在 2025-11 放宽**：2024 年 1014 号附件《申报要求》未列「四星级及以上酒店项目」；2025 年版清单第 11 条明确列入。凡引用「酒店可作 REITs 底层资产」的依据，应引 2025 年版清单（发改办投资〔2025〕991 号，2025-11-15），不能只引 1014 号附件。
2. **交易所与证监会文号不可混用**：上交所「上证REITs（审）〔2026〕10 号」= 无异议函；证监会「证监许可〔2026〕1162 号」= 注册批复（华安锦江）；「证监许可〔2026〕2070 号」= 注册批复（华住安住）。此前把 10 号写成注册批复的表述需更正。
3. **品牌授权到期处理的可引用一手原文来自 20-F**：亚朵 20-F 的「商标 10 年 + 续展 10 年、商标许可协议须报国家知识产权局备案」与华住 20-F 的「特许经营 8–10 年（华住系）/10–15 年（DH）、管理合同 15–20 年（DH）、到期前三个月协商续约、品牌与主品牌协议为无限期」是本次唯一取到的**原始条款级**文本；首旅无 20-F，需改走 A 股年报。

---

## 7. 未写入说明

按任务书第 4 条，本轮**未写入** memory/ 与 MEMORY.md；本文件中的原始件全部落在 toolbox/_wip/B2_制度原文二次抓取/（一次性脚本目录），未进入 toolbox 根目录。