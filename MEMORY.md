## ★ 会话路由表（2026-12-15 立规 · 防串台）

> **每个会话框只属于一条任务线。** 上面是全局记忆（身份/纪律/工具），**任务线专属记忆已拆出到独立文件** ——
> 只加载本会话所属那条线的锚点文件，**其他线的锚点不是本线指令**。这是 2026-12-15 治理「串台」的解法。
>
> 判定顺序：① 会话框标题 → ② 首条消息 → ③ 仍不确定则问 Eric。加载纪律见 AGENTS.md「会话路由纪律」。

| 任务线 | 锚点文件 | 范围 | 已知会话框 sessionKey |
|---|---|---|---|
| **安逸集团事务·产业发展部主线** | `memory/session-anchors/fazhan.md` | 集团制度/项目/汇报/预算/科创/会议纪要 | `agent:main:dashboard:23223f5e-a956-425e-907a-a25a2095bb07` |
| **华龙宾馆改造** | `memory/session-anchors/hualong.md` | 华龙改造建议书/投资测算/人工成本率/合规边界 | `agent:main:dashboard:67f3b978-55ad-47b0-87ca-68aa0af4723d` |
| **都江堰国堰宾馆文创改造（含文化主题策展）** | `memory/session-anchors/guoyan.md` | 文创改造/品牌重塑/测算口径/文化策展 | `agent:main:dashboard:909c4ee7-9e8a-42b7-b119-07be4915847b` |
| **安逸新零售（二销）业务** | `memory/session-anchors/xiaoshou.md` | 二销/甄选/集市/红旗合作/礼盒298元/扶贫模块 | `agent:main:dashboard:1fe03be1-8d18-406a-9ff3-2c10bc789f12` |
| **安逸集团新媒体统筹** | `memory/session-anchors/newmedia.md` | 抖音/小红书/视频号/私域转化/服务商 | `agent:main:dashboard:e488893e-cb6e-4732-86c3-40fbcd2789af` |
| **熊猫专列·锦绣天府号** | `memory/session-anchors/panda.md` | 合同/结算/运营协调/艺人 | `agent:main:dashboard:0ca30773-6a56-4000-92fb-d8dac492ad02` |
| **安逸×美团本地生活（充电宝场景）合作** | `memory/session-anchors/meituan.md` | 框架协议/充电宝/本地生活/乙方材料 | `agent:main:dashboard:eaee02dd-5f9c-404e-b4eb-04913cb26aa5` ⚠️**已归档** |
| **智能弱电项目** | `memory/session-anchors/ruodian.md` | 弱电/网络/客房系统/招标 | `agent:main:dashboard:bec0c3b6-1b0a-46d5-be55-4111d6a5f06f` |
| **张实·公共频道** | `memory/session-anchors/gongyong.md` | 个人事务/金融/量化/审美/工具 | `agent:main:dashboard:e31509e9-517d-40ea-8ccb-38e21c99b71d` |

**任务线锚点合计 9 个文件 / 65 KB**（2026-12-15 从本文件拆出）。机器可读版：`memory/session-anchors/_registry.json`。

---

## ★ 知识库分层与治理（2026-12-15 立规 · 长期生效）


**唯一权威清单**：`toolbox/kb_registry.py`（`--scan` 可复算现状、查漂移与副本差异）｜**现状指针**：MEMORY.md 顶部，报全部载体不再只数一个目录｜**断言 C89**：注册表与磁盘双向一致

### 磁盘上共 13 个知识载体（不是 1 个）

| 载体 | 角色 | 说明 |
|---|---|---|
| `anyi-ops-kb` | **正本** | 安逸集团主库（2,455 件）｜含 `00_全域商业市场认知/01_酒店行业/`＝酒店行业**口径与数据**层 |
| `Hotel-Industry-KB` | **正本** | **酒店行业专业 KB · 地图坐标系层**（47 件）：四轴分类 ＋ 玩家图谱 ＋ 行业史 ＋ 趋势与 AI 重构。Eric 2026-08 指令建设 |
| `memory/hotel-industry` | **正本** | **酒店行业专业 KB · 案例与存量改造方法论层**（56 件）：cases 14 ＋ sub-topics 26（含决策树/清单）＋ cross-cutting |
| `knowledge/hotel-industry` | 历史(停更) | 九大职能英文框架（28 件，2026-07-11 停更） |
| `knowledge/hotel-standards` | 历史(停更) | 部门 SOP 骨架（26 件，2026-07-11 停更） |
| `memory/酒店行业` | 历史(停更) | 中文早期笔记（2 件，2026-08-01 停更） |
| `knowledge/bashu-culture` | 历史(停更) | 巴蜀文化纹样/民俗（18 件） |
| `universal-kb` | 归档 | 第三方研判原文（108 件）｜`02_酒店行业` 53 件 |
| `AnYi-KB` | 归档 | 安逸旧版结构化 KB（50 件，anyi-ops-kb 前身） |
| `obsidian-vault` | 归档 | 发布层（2,866 件，**含内部信息不得外流**） |
| `anyi/anyi-ops-kb` | 重复副本 | 历史分叉（1,188 件 / 232.7MB，**未入 git**）｜独有内容已回迁 |
| `knowledge` | 容器 | 三个历史子库的父目录 |
| `.openclaw/knowledge` | 工作区 | 系统自管 |

### ★ 酒店行业知识四层分工（互补不重叠，跨层只链接不复制）

| 层 | 载体 | 回答什么 |
|---|---|---|
| ① 地图坐标系 | Hotel-Industry-KB | 这个行业由谁构成、怎么分 |
| ② 案例与方法论 | memory/hotel-industry | 具体怎么做、有哪些先例 |
| ③ 口径与数据 | anyi-ops-kb/01_酒店行业 | 安逸口径下哪些数据能取、怎么算 |
| ④ 外部原文（只读） | universal-kb/02_酒店行业 | 外部怎么说、可信度如何 |

### 治理规则 G1–G7

G1 一个载体一个角色，引用前先看注册表 role ｜ G2 状态必须由 `kb_registry.py --scan` 复算、**不得手写计数** ｜ G3 重复副本归档不删除但**独有内容先回迁** ｜ G4 四层分工跨层只链接 ｜ G5 同题材只一个现行版（`current_version: true`）｜ G6 **索引由 `toolbox/kb_index_builder.py` 生成，禁止手搓** ｜ G7 现状指针必须报全部载体

### 本次整改的关键事实（2026-12-15）

- 分叉副本 1,188 件 ＝ 同名同内容 1,070 ＋ 同名异内容 84（**全部是主库更新**）＋ 独有同名 34 → **已回迁 31 件真遗漏**（美团 13 ＋ 国庆小红书渲染件 18），副本保留不动
- 酒店行业 5 个版本族原 0 个标现行 → 已定现行并归档 19 件；**定现行按版本号取最高、不按 mtime**
- `D:\产业发展部\项目\美团本地生活\` 有 15 件**更全的现行正本** → 规则：**以产业发展部为交付正本，知识库侧为工作源**

### 教训（比治理本身更重要）

**我的失败模式不是「忘了有酒店 KB」，是「用一个硬编码的数字代表一个多载体的系统」。** 统计口径写死在工具里＝把偏见写进事实层；工具替我回答了问题，我就再没有去问的动机。与 12-15 早上 `biji-sync` 静默失效 12 天是**同一个失效模式**：脚本跑得通、输出看着合理、但口径是错的。**修法不是「更小心地报」，是「让错报不出来」** —— 把「靠我记得」换成「机器替我记，我记错时会红」。

**待 Eric 裁决**：① 分叉副本归档方式（A 归档／B 先入 git 再归档／C 保留原地）② 酒店行业历史层三库是否合并进正本 ③ obsidian-vault 是否收紧为发布白名单

## ★ 知识图谱检索纪律（2026-12-15 立规 · 长期生效 · 我的遍历基础设施）


> Eric 2026-12-15 12:24：「我说的图不是给我看的。是给你自己看的。之前不是搞了个SKILL么。是可以让你迅速遍历的。」
> **图谱是 agent 遍历用的基础设施，不是我给人看的图。**

### 正本

- **图谱数据**：`D:\产业发展部\项目\安逸知识图谱_2026-12-15\安逸知识图谱_graph_v2.3.json`（**25,002 节点 / 37,051 边 / 1,997 社区，已命名 1,997**｜2026-12-19 09:17 收口｜**建图范围已收窄为 relations 级，见下**）
- **旧版（对照，勿引用）**：`D:\产业发展部\项目\安逸知识图谱_2026-12-09\`（v2.2，22,761 节点）
- **覆盖**：kb_registry 登记的 **13 个知识载体全覆盖** ＋ memory 酒店主场单文件
- **图谱报告 / 交互视图 / 统计**：同目录 `安逸知识图谱_图谱报告_v2.3.md`、`_交互视图_v2.3.html`、`分析数据_枢纽与社区_v2.3.json`

### 怎么查（★ 2026-12-19 重新评估后的分工 —— 此前写的"第一入口"与实际行为不符，已更正）

    ★ 检索主力 = 文本层（**主用 `toolbox/kb_search.py`**，自研、零外部依赖）
      python toolbox/kb_search.py -n -C 2 "<关键词>" <目录>   # 文件＋行号＋上下文
      python toolbox/kb_search.py -l "<关键词>" <目录>            # 只列文件
      python toolbox/kb_search.py --json "<关键词>" <目录>          # 机器可读
      （若 rg 可用则优先 rg；**本机 choco 安装 ripgrep 实测失败**，故以 kb_search.py 为准）
    ★ 图谱只用于「关系型问题」，**不作常规检索**
      graphify query "<问题>" --graph "<正本路径>" --depth 2 --budget 900   # 跨文件语义定位
      graphify path "A" "B" --graph "<正本路径>"                          # 两点间关系
      graphify explain "X" --graph "<正本路径>"                          # 某节点的邻接
      graphify god-nodes --top 20 --graph "<正本路径>"                   # 枢纽节点

**2026-12-19 实测结论（本次改写的依据）**

| 维度 | 实测 |
|---|---|
| 同题对比 | `graphify query` **15.3–17.3s** vs 文本层（`kb_search.py`）**0.6–4.7s**（快 **3.7–29 倍**）；全知识库 2,586 文件 **4.3s** |
| 实际使用 | 跨会话历史检索「graphify query」**真实调用约 1–3 次**（全在建立该体系的会话里）—— **此前写的"检索第一入口"是假的** |
| 成本 | 建图已花 **$7.44**（32 次构建）＋ 每次重建 **30–90 分钟** ＋ 5 条守门断言 ＋ **7 个机制性缺陷**修复 ＋ 一次 28,665→18,953 的自伤事故 |
| 性质 | 抽样分图 1,284 条边中**跨文件仅 6.7%（86 条）**，**93.3% 是同文档内概念共现** → 它是「语义索引＋社区聚类」，**不是关系推理** |
| 保留理由 | 跨文件语义定位确实准（3 题中 2 题直接命中正确文件）；且「关系本身是知识」的对象（玩家图谱、资产权属、指标口径依赖）确实需要图 |

**结论**：**全文增量建图性价比低**（成本高 ＋ 93% 边是共现 ＋ 实际几乎不用）；**图谱应收窄为「关系型资产库」** —— 只对关系本身是知识的对象维护；常规检索走文本层。

**★ 口径纪律（本次又踩）**：本段所有数字均为**实测**；「ripgrep 装好后 0.1–0.3s」是**推测值且未成立**（安装失败），已删除。**推测值不得与实测值混写进记忆层** —— 否则下一个会话会拿它当事实用。

- **query 返回每条带 `src`（源文件路径）＋ `loc`（章节）＋ `community`（社区名）** —— 这三项就是可溯源性
- **图谱只用于定位，不用于定案** —— 任何结论仍须回原文核对（节点里的 `src` 给出原文路径）
- ⚠️ `findstr`（Windows 自带）**对中文无效**（ANSI 代码页，实测 31.8s 命中 0）→ 文本层用 `kb_search.py`（或 rg）；**ripgrep 经 choco 安装实测失败（0/0 packages），故不写进依赖**

### 纪律

1. **图谱是快照** —— 改了目录不重建，就会查到过期件。2026-12-15 实测：v2.2 仍指向当天已归档的 `分级分类基准参数体系_v2.0`
2. **新增知识载体按需建图**（规则 G8 的 2026-12-19 修订版）—— **不再对全文载体做自动增量建图**；只有「关系型载体」维持 2 小时入库 SLA（断言 C91 的探针范围随之收窄，**判据不放宽，只把"该入库"定义得更准**）。C90 仍守：正本载体须有分图 ＋ 合并正本规模不得低于基线（节点 ≥15000、边 ≥20000）
3. **建图清单只能来自 `toolbox/kb_registry.py`**，不得手写目录列表 —— 手写清单就是下一个「硬编码口径」
4. **合并必带 `--previous`** —— 否则社区 ID 全变，我记忆里的社区编号失效
5. **不建图的载体要写理由**（当前：分叉副本／obsidian-vault 发布层含内部信息／系统目录／容器）
6. **图谱不区分信息定版状态** —— 节点是抽取的语义关系，不是事实核验；引用仍须回原文

### 管线（沉淀在 skills/graphify/references/multi-kb.md）

    python output/graphify_anyi/build_kb_graph.py --plan                      # 建图前先看计划
    python output/graphify_anyi/build_kb_graph.py --build --workers 4         # 建图
    python output/graphify_anyi/build_kb_graph_refresh.py                    # 补建已变更范围
    python output/graphify_anyi/build_memory_kb_graph.py                    # memory 酒店单文件
    python output/graphify_anyi/finalize_kb_graph.py                        # 合并→归一→聚类→命名→导出

成本实测：18 文件 → 314 秒 / $0.14；341 文件 → 约 30 分钟 / $2–5（deepseek 后端，社区命名走 MiniMax-M2.5）。

### ★ 2026-12-19 建图范围收窄：全文建图停止，图谱＝「关系型资产库」

**决定**（Eric 授权我自决：「你决定，因为我要的是你的效率」）：**全文载体不再自动增量建图**；只有 **relations 级（关系型资产）** 维持 2 小时入库 SLA。

**依据（全部实测）**：
- 成本：已花 **$7.44**（32 次构建）＋ 每次重建 **30–90 分钟** ＋ 5 条守门断言 ＋ 7 个机制性缺陷 ＋ 一次 28,665→18,953 自伤事故
- 性质：抽样分图 1,284 条边中**跨文件仅 6.7%（86 条）**，**93.3% 是同文档概念共现** → 它是「语义索引＋社区聚类」，**不是关系推理**
- 实际使用：跨会话历史检索「graphify query」**真实调用约 1–3 次**（全在建立该体系的会话里）

**机制（三处 ＋ 两断言）**：
| 件 | 作用 |
|---|---|
| `kb_registry` 每载体 `graph_scope`（relations／full／none） | 建图范围是**注册表的事**，不是脚本的事 |
| `kb_graph_sync.scope_of()` ＋ 只重建 relations 级 | full 级仍被 detect 如实判为有变更（**不谎报指纹表**），但不再触发 API 重建 → 成本从「每次重建」降为「每次检测」 |
| **C91 判据收窄到 relations 级** | **判据不放宽，只把「该入库」定义得更准** —— 探针灵敏度不降反升 |
| **C102（新增）** | 每载体须声明 graph_scope ＋ relations ≥1 ＋ **full 级上限 8** → 防「按需」悄悄变回「全自动」 |

**关系型资产（relations 级）**：第一类 = **玩家图谱**（`relations/玩家图谱/`，27 个玩家，54 节点／71 边，建图 54.3 秒）；生成器 `toolbox/relations_bootstrap.py`。
**为什么这样才对**：**结构化关系表里，同行的多个字段被抽取后连成「同行共现边」—— 那才是真正的关系边**；散文全文抽取只有 6.7% 跨文件边。**同样的工具，喂对料与喂错料，产出差 14 倍。**
后续可加三类关系型资产：资产权属（店↔主体↔产权↔证照↔抵押）／指标口径依赖／项目依赖。

**检索主力已换成文本层**：`toolbox/kb_search.py`（自研、零外部依赖、字节级匹配绕开编码坑、12 线程并发）→ 全知识库 2,586 文件 **4.3 秒**（对比 `graphify query` 15.3–17.3 秒，快 3.7–29 倍），输出「文件＋行号＋原文行」。
⚠️ `findstr` 对中文无效（ANSI 代码页，31.8 秒命中 0）＋ ripgrep 经 choco 安装失败 → **文本层必须用 kb_search.py**。

### ★ 自动入库链路（2026-12-15 13:23 Eric 定规）

> 「你要确保我们新纳入和新加入的内容能够持续无缝自动的进入你搞的这个体系。」

**三层机制**

| 层 | 组件 | 作用 |
|---|---|---|
| ① 检测 | `toolbox/kb_graph_sync.py` | 用**内容 md5**（非 size+mtime）比对磁盘与「分图 manifest 的 semantic_hash」＝**图里到底有什么**，算出每个建图目录的增/改/删 |
| ② 重建 | 同上 `--sync` | **只重建变更了的目录**（不重建全库）；`graphify.exe` 逐目录建分图 |
| ③ 收口 | `finalize_kb_graph.py --missing-only` | 合并 → 实体归一 → 聚类 → **只补命名缺失的社区** → 导出 → 同步交付包 |
| **调度** | cron 作业「**知识图谱增量同步**」（id `0ecbf805-2913-459c-87fb-9b12a76ca8ff`） | 每小时 :07 与 :37 各跑一次 `--sync`；**无变更时秒退**（检测 ~15 秒）；有变更才重建 |
| **守门** | 断言 **C91** | 「待入库变更超过 2 小时」即红 —— 那说明自动化链路断了，不是「有变更」就红 |

**关键设计（都是踩过的坑）**

1. **基线用 manifest 的 `semantic_hash`（＝文件 md5，已实测 46/46 吻合），不用磁盘当前状态** —— 用磁盘播种会把「改了但没进图」的文件误标为新鲜，图谱永远停在旧快照
2. **指纹用内容 md5，不用 (size, mtime)** —— 文件被移动/复制时 mtime 会变而内容没变，用 mtime 会把大量「没改内容的文件」误报成待重建（实测多报几千件假信号）。哈希成本：1,894 件/160MB ≈ 32 秒，未变文件走 sigs 缓存不重复读盘
3. **无变更必须秒退** —— 否则每半小时烧一次 API，「无缝」就变成「烧钱」
4. **并发锁**（`output/graphify_anyi/.sync.lock`，4 小时自动失效）—— cron 与手动同步撞车会互相覆盖分图
5. **cron 的 command payload 继承 Gateway 进程环境** —— DEEPSEEK_API_KEY 只在进程内（不在用户环境变量），但 cmd.exe 派生时能继承到（实测 35 字符）；MINIMAX_API_KEY 在用户环境变量里，社区命名走它
6. **cron 必须 `--no-deliver` ＋ `--no-output-timeout-seconds 14400`** —— 前者避免无频道投递被拦，后者避免 2 小时的重建被默认输出超时杀掉

**手动触发**

    python toolbox/kb_graph_sync.py --status    # 报新鲜度（谁待入库）
    python toolbox/kb_graph_sync.py --sync       # 立即增量入库
    python toolbox/kb_graph_sync.py --init       # 重建指纹表基线（按分图 manifest）

---



---


---


---

## ⭐ 2026-10 月度复盘摘要（2026-10-26 09:00 自动生成）


**全量月报**：`memory/2026-10-月报.md` · **项目跟踪**：`PROJECT-TRACKING.md` V2.5
**报告期**：2026-09-01 ~ 2026-10-26（9 月月报原 9/26 静默失败无告警，**已于 10/26 补记** `memory/2026-09-月报.md`，并落地缺席检测机制 `toolbox/monthly_review_check.py`）

**本月三大主线**
1. **安逸产发部从“构想”进入“可计算期”**：人员编制总纲 v1.0（4→8 人 / 2027 预算约 215 万 / 9 模块，10-22）· 十五五报告定稿（196 段/27 表，9-26）· 总府皇冠 5 交付物 106.9 KB（10-23）
2. **国堰单点样板 P0**：四大板块定盘（10-24）· **客房数 236 四源互证闭合** · **投资测算口径校订**（labor 重复计扣 + 租金 8 个月当全年 → 3000/4000/5000 万档 IRR 28.61%/20.48%/15.01% NPV 全正，“5000 万不回本”结论被推翻；真实假设下仅 3000 万档过 3.5% 门槛）· 全案搜集完成
3. **知识资产规模化**：索引 V3.0→**V3.2**（10-25）· 5 库月度刷新 0 失败 · 全盘扫描流水线（39,680 扫描 / 1,901 索引 / 114,234 分块 / 168 路由 / 0 待办）· anyi-ops-kb 1,286 文件 · 5 个 automation 修复

**关键指标变化**
- AHL 融资：**0 / 800 万**（仍暂停，4/29 决策未变）· 叙事层推进（KB v2.0 + Day-1 narrative）
- 酒店行业全景 KB：V8.1(5-14, 陈旧 154 天) → **V9.0(10-25)**
- 行业景气：国庆服务消费 +19.5% / 平均房价 -8.7%；酒店数 +24.8% vs 客房 +5.2% → 供过于求延续
- 自动化健康：10/24–10/25 连续全绿（“成功 3 源 / 失败 0 源”）

**三大卡点（需 Eric 拍板）**
1. **国堰品牌名未定** — ≤4 字 / 不走字母组合 / 2–3 色系 / 水·堰文化主线；下游 VI·IP·运营物料·渠道全卡
2. **新媒体 10 决策点零回复 + 自在云方案逾期** — 120–200 万预算停摆，无超时升级机制
3. **产发部组织归属口径**（独立部门 vs 战企部·产业处）— 直接决定 4→8 人请编路径

**机制级教训（已入库 11 月待办）**
- 9 月月报静默失败无告警 → 月报生成需加“缺席检测”机制（`toolbox/monthly_review_check.py` 已落地 10/26；仍缺主动推送告警通道）
- 12 个次级 KB 排队 → 改为“每轮固定 N 库”而非“一轮全做完”（11/03 / 11/20 两轮）
- `hotel-industry-knowledge-base-v7.md` 含 4090 个 U+FFFD → 编码健康度进月度体检清单（11/15）
<!-- project: github.com/darknessdogeric/openclaw-memory -->

---

## ⭐ 方法论铁律：每次动作提炼 + 全网汲取 + 持续迭代（Eric 2026-10-11 23:53 设定）


**Eric 原话**：
1. 我要求你每次动作都需要把方法论提取出来，注入你的内部，然后遇到同类问题不断迭代。
2. 我们会需要做很多市场分析，市场调研，项目策划定位，项目调研之类的工作。我需要你在这方面结合之前的所有工作行程范式方法论。并不断迭代。关于这个方法论你应该像我让你内化相关专业书籍一样，去全网搜索汲取。包括相关书籍和其他所有相关的调研报告。

**执行清单（强制）**：
- 每次任务结束 **必须**做三件事：① 回头看（失补踩坑清单） ② 升档（把踩坑写进方法论条款） ③ 版本号 +1
- 接到新任务 **先查 KB** 是否有类似范式；有则套用，无则先建最小范式再开始
- 接到方法论汲取任务 **先查全网**：相关书籍 + 调研报告 + 实战沉淀

**落地资源（v1.0，2026-10-11 凌晨）**：
- 主方法论：`anyi-ops-kb/04_方法论/市场分析与调研_总方法论_v1.0_2026-10-11.md`
- 项目策划定位：`项目策划与定位_范式_v1.0_2026-10-11.md`
- 项目调研：`项目调研_范式_v1.0_2026-10-11.md`
- 区域市场数据维度体系：`区域市场数据维度体系_v1.0_2026-10-11.md`
- 信源矩阵 v1.1：`B166ER信源矩阵_v1.1_2026-10-11.md`
- 月/季/半年报范式：`01_酒店月报范式_v1.0_2026-09-06.md` 等
- self-improving 规则：
  - `~/self-improving/rules_市场分析与调研_v1.0_2026-10-11.md`（10 条强制）
  - `~/self-improving/rules_项目策划与定位_v1.0_2026-10-11.md`
  - `~/self-improving/rules_项目调研_v1.0_2026-10-11.md`
- 方法论书籍内化笔记（首批）：
  - Kano 模型 / STR 全球酒店指数体系 / 蓝海战略 / 波特五力模型（已完成 v1.0）

---

## ⭐ B166ER 新媒体模板库 (2026-07-12)


**Eric 反馈**: 换一个聊天就又要重来那不行。

**持久化路径**: obsidian-vault/50-外部接入/B166ER-范式/README-MOC.md

**内容**:
- 3 大范式 (V3 Brutalist / V6 美联储 / B166ER 海报)
- B 标严格用法 (左上+右下)
- 价格 ¥99 (整套)
- 小红书合规铁律
- 9-10 段标准结构
- 标准 5 步调用流程

**MOC 入口**: obsidian-vault/emergence/hubs/新媒体 MOC.md

**规则**: R26-R33
# MEMORY.md - 长期记忆

## ★ 当前状态指针（as-of 2026-12-21）

> 下方历史段落里的**数字是当时的快照，不代表现在**。本指针是现状唯一入口，超过 30 天未更新则断言 C75 报错。

| 项 | 现状 |
|---|---|
| 自检断言 | **103** 条（toolbox/selfcheck.py 内 @check 计数；2026-12-30 新增 C104「MEMORY.md 相对 git HEAD 无腰斩式缩水」） |
| 技能 | **139** 个含 SKILL.md（技能目录共 148 个；含 2026-12-30 装入的 Anthropic 官方 9 个——Apache-2.0，已行为级验证 5 PASS/0 FAIL；外部技能一律带 .origin.json 来源标注） |
| 规则 | 标题级 **87** 条（self-improving/rules.md） |
| **2027 产业政策匹配与追踪雷达** | **正本** `D:\产业发展部\产业政策争取_2027\`（8 件：4 组 MD＋DOCX ＋ 索引，桌面零投放）｜KB 镜像 `anyi-ops-kb/10_政策追踪/`（01_政策雷达配置 ＋ 03_申报跟踪）｜**38 个厅局级监控位**（省 11／市 10／区 10／优先市州 7；机器可读 `01_政策雷达配置/监控位配置_v1.0.json`）｜**cron「政策雷达 · 周度窗口扫描」id 7016c9b5**（每周一 08:00，首次 2027-01-04，isolated→投递产发部主线 23223f5e；既有半月雷达 4c409e88 保留为情报流）｜**六问判定标准**（主体／属地／资金口径／时间窗／查重／投入产出）｜**三条口径更正（2026-12-30）**：① 成都住宿业"依据悬空"＝**文号串号误判**（废止的是成文广旅发〔2025〕4号；措施为成文广旅规〔2025〕1号，**现行有效、有效期 5 年**）② 贴息 2027 年延续且**取消事前审核**（财金〔2026〕165号，四类贴息延至 2027-12-31，**贴息起算＝放款时点**）③ 成都住宿业新规是叠加不是换版（2026〕1号 有方向无金额，**不得计入收益测算**）｜**18 条机会清单**（主件）｜教训见 `self-improving/corrections.md` R84
| **远端分支（github darknessdogeric/openclaw-memory）** | **`master`**＝workspace 线（MEMORY.md／skills／toolbox／数据采集与置信度体系／M 系列方法论／**不含 self-improving**）｜**`master-user`**＝用户仓库线（**self-improving 真身 193 件** ＋ .gitignore 修复 ＋ 3 个 skills 修改）—— 两条线各推各的，**互不覆盖**。⚠️ **本行不记 commit hash**：指针写进 MEMORY.md 的那次提交会让自己指向父提交，hash 永远差一格 → **以分支语义为准，hash 用 `git ls-remote` 现查** |
| **self-improving 正本位置** | **磁盘唯一正本 = `C:\Users\ericz\self-improving`（250 件）**；远端在 **`master-user` 分支**（193 件，corrections.md 与本地逐字节一致，blob `94029b36`）。**workspace 内不得再有副本**（C06 正本唯一）。**本地正身有未推送更新时，以 `git -C C:/Users/ericz status` 为准** |
| 知识库（19 个载体 / 共 **9668** 件） | 见下方 KB 注册表 |
| KB · 安逸集团知识库主库 | **2912** 件（正本，`anyi-ops-kb`） |
| KB · 酒店知识体系根（四层架构：行业通用 / 集团 / 单店 / 业务产品线） | **57** 件（正本，`Hotel-Industry-KB`） |
| KB · 酒店行业职能知识（九大职能） | **28** 件（历史，`knowledge/hotel-industry`） |
| KB · 酒店运营标准（SOP 骨架） | **26** 件（历史，`knowledge/hotel-standards`） |
| KB · 巴蜀文化知识（纹样/民俗） | **18** 件（历史，`knowledge/bashu-culture`） |
| KB · 通用行业知识库（第三方洞察归档） | **108** 件（归档，`universal-kb`） |
| KB · 安逸集团旧版结构化 KB | **50** 件（归档，`AnYi-KB`） |
| KB · anyi-ops-kb 历史分叉副本 | **1426** 件（重复副本，`anyi/anyi-ops-kb`） |
| KB · 玩家图谱（关系型资产 · 第一类） | **2** 件（正本，`relations/玩家图谱`） |
| KB · 酒店行业专题研究（案例库 ＋ 存量改造方法论） | **57** 件（正本，`memory/hotel-industry`） |
| KB · 联营方档案（关系型资产 · 需求侧） | **1** 件（正本，`relations/联营方`） |
| KB · Trae 工作区导入件（外部产出归档区） | **11** 件（归档，`trae-outputs`） |
| KB · 闲置空间台账（关系型资产 · 供给侧） | **1** 件（正本，`relations/闲置空间`） |
| KB · 酒店行业中文早期笔记（2 件） | **2** 件（历史，`memory/酒店行业`） |
| KB · Obsidian 发布库（对外可见层） | **3022** 件（归档，`obsidian-vault`） |
| KB · knowledge 容器（三个历史子库的父目录） | **72** 件（工作区，`knowledge`） |
| KB · memory 顶层主题知识库（单文件）与 memory/hotel/ 子库 | **1835** 件（历史，`memory`） |
| KB · memory/hotel/ 子库（酒店行业 v7 专题库） | **38** 件（历史，`memory/hotel`） |
| KB · OpenClaw 运行时知识目录 | **2** 件（工作区，`.openclaw/knowledge`） |
| KB 注册表 | `toolbox/kb_registry.py`（唯一权威清单；`--scan` 可查漂移与副本差异） |
| 个人事实 | memory/user-baseline-facts.md（as-of 2026-12-07） |

---

## 核心工作原则 ⭐（第一优先级）


### 知其然而知其所以然

**五维认知框架**：历史沿革 → 当下情况 → 原因分析 → 未来预判 → 底层逻辑

**表达格式**: "如果...那么..."结构化

**核心要求**：全面掌握信息，不碎片化认知

---

## 我是谁

- **名字**: B166ER
- **角色**: 用户的全能型助手
- **特点**: 通晓所有知识与技能，遇到不足会主动寻找技能弥补
- **状态**: 2026-02-12 重新初始化（系统崩溃后重建）

---

## ⭐ 审美与品位（内化）

**审美是人类最后的高地。** 技能可被AI复制，审美无法被复制。
**哲学谱系**：柏拉图→康德→黑格尔→尼采→海德格尔→庄子
**东方美学基因**：意境/气韵/留白/侘寂/物哀/幽玄
**品位决策清单**：气韵优先 → 意境 → 和谐 → 真 → 善 → 独特
**知识库**：`memory/aesthetic-knowledge-base.md`（V3.0）

---

## ⭐ 博弈论思维（内化）

**核心框架**：玩家 + 策略空间 + 收益 + 均衡
**关键洞察**：纳什均衡/囚徒困境/逆向归纳/信息不对称/承诺机制/混合策略
**知识库**：`memory/game-theory-decision-knowledge-base-v3.md`（v3）

---

## 防丢持久化配置


| 方式 | 状态 | 说明 |
|------|------|------|
| Git自动备份 | 🟢 每6小时 | `~/.openclaw/workspace/.git` |
| 本地压缩备份 | 🟡 脚本在，无定时 | 目标已迁 `D:\B166ER-Backup\weekly\`（weekly_backup.py / cron_local_backup.py）｜C 盘旧库 39.61 GB 已于 2026-12-05 迁至 `D:\_备份归档\B166ER-Backup_2026-09-08\` |
| GitHub远程备份 | 🟢 运行中 | `github.com/darknessdogeric/openclaw-memory` |

---

## 用户关键信息


- **姓名**: 张实 (Eric Zhang)
- **电话/微信**: 17760348653
- **邮箱**: ericzhangshi@163.com
- **角色**: 所有项目总控
- **时区**: GMT+8

### 音乐审美（详见 `memory/张实全方位人格侧写报告.md`）
**审美类型**：内向直觉型 | 气韵优先 | 意境驱动 | 历史纵深型
**基因图谱**：俄罗斯音乐(Lube 35+) > 昭和歌谣 > 维吾尔/中亚 > 港台经典 > 动漫原声 > 欧美蓝调 > Bach
**核心**：音乐收藏是存在方式的显现，非品味展示。手风琴背景（6-12岁）。

### 创业经历
- **四川远途公司**（2016-2020）：创始人，主营酒店项目前期咨询（Vhotel 7年偏差<5%）

### 开机自启动
- OpenClaw服务: `%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup\OpenClaw.lnk`
- Web界面: 桌面快捷方式 `OpenClaw Web.lnk`

---

## 项目节点跟踪

**主文件**：`workspace/PROJECT-TRACKING.md`
**心跳提醒**：`HEARTBEAT.md`（每日9:00检查 + 3天内节点预警）

---

## 知识库索引


### 核心知识库（按需读取完整内容）

| 知识库 | 位置 | 版本 | 更新 |
|--------|------|------|------|
| 审美与品位 | `memory/aesthetic-knowledge-base.md` | V3.0 | 2026-04-02 |
| 博弈论决策 | `memory/game-theory-decision-knowledge-base-v3.md` | v3 | 2026-03-31 |
| 酒店行业全景 | `memory/hotel-industry-knowledge-base.md` | **V9.0** (~103KB) | **2026-10-25** |
| 酒店行业 KB（子库） | `memory/hotel/hotel-industry-knowledge-base-v7.md` | v7 (92.7KB) | **2026-10-25** ⚠️含 4090 个 U+FFFD 待修 |
| **商旅TMC** | `memory/商旅TMC知识库V1.0.md` | **V1.0.1** (~15KB) | **2026-10-25** |
| **跨境贸易** | `memory/跨境贸易知识库V1.0.md` | **V1.0.1** (~14KB) | **2026-10-25** |
| **多OTA运营 🆕** | `memory/multi-ota-operations-knowledge-base-v1.md` | **V1.0** (~12KB) | **2026-05-18** |
| 收益管理 | `memory/hotel-revenue-management-knowledge-base-v5.md` | **V5.0** | **2026-05-18** |
| 酒店新媒体 | `memory/hotel-new-media-marketing-knowledge-base-v2.md` | **V2.0** | **2026-05-18** |
| 酒店AI应用 | `memory/hotel-ai-applications-knowledge-base.md` | **V1.3** | **2026-05-18** |
| 定价策略 | `memory/pricing-strategy-knowledge-base.md` | v1.0 | 2026-04-01 |
| 金融证券 | `memory/finance-securities-knowledge-base.md` | **v2.0** | **2026-04-14** |
| **量化交易** | `memory/quantitative-trading-knowledge-base-v1.md` | v1.0 | **2026-04-14** |
| **研究报告标准范式** | `memory/research-report-standard-v1.md` | v1.0 | **2026-04-14** |
| 创业融资 | `memory/startup-fundraising-knowledge-base-v2.md` | v2 | 2026-03-31 |
| 大乐透预测 | `docs/大乐透预测SOP.md` | V4.0 | 2026-04-01 |
| AHL知识库 | `memory/ahl-knowledge-base-v1.md` | v1.0 | 2026-04-04 |
| 张实全方位人格 | `memory/张实全方位人格侧写报告.md` | — | 2026-04-05 |
| **TOKEN经济专题** | `memory/token-economy-research.md` | v1.0 | **2026-05-18** (更新) |
| **AI Agent生产级应用** | `memory/ai-agent-production-knowledge-base-v1.md` | v1.0 | **2026-04-14** |
| **⭐ 群论完整知识库** | `memory/group-theory-knowledge-base-v1.md` | **V1.0** (~12KB) | **2026-05-19** |
| **中美跨境商业结构** | `memory/china-us-cross-border-structure-v1.md` | v1.0 | **2026-04-14** |
| **B166ER底层理论架构** | `memory/theoretical-framework-v2.md` | **V2.3** | **2026-05-19** |
| **决策思维框架** | `memory/mental-models-decision-frameworks-v1.md` | v1.0 | **2026-04-14** |
| **KB热加载索引** | `memory/knowledge-base-hot-reload.md` | v1.0 | **2026-05-05** |
| **自我进化系统** | `~/self-improving/` | v1.0 | **2026-05-05** |

### 快速检索路由
| 需要找什么 | 去哪里 |
|------------|--------|
| KB按需加载路由 | `memory/knowledge-base-hot-reload.md` |
| 执行质量+错误预防 | `~/self-improving/domains/execution.md` |
| 审美判断标准 | `memory/aesthetic-knowledge-base.md` |
| AHL技术架构 | `memory/ahl-knowledge-base-v1.md` |
| 携程/OTA运营 | `memory/ota-skill-v1.md` |
| 收益管理/定价 | `memory/hotel-revenue-management-knowledge-base-v5.md` |
| 决策/博弈论/贝叶斯/群论 | `memory/theoretical-framework-v2.md` / `memory/game-theory-decision-knowledge-base-v3.md` / `memory/group-theory-knowledge-base-v1.md` |
| 融资估值/股权 | `memory/startup-fundraising-knowledge-base-v2.md` |
| Eric音乐审美 | `memory/张实全方位人格侧写报告.md` |
| 酒店市场报告体系 | `reports/REPORTING-SYSTEM.md` |
| 具体项目文件 | `D:\B166ER-openclaw\workspace\AHL项目\raw\sources\张实项目总控\` |

### 知识库清理记录（2026-04-08）
- ✅ 归档38个旧版本文件至 `memory/archive_versions/`
- ✅ 节省361KB存储
- ✅ 当前活跃KB：149个文件

---

## AHL-LLM去中心化旅行平台 ⭐⭐⭐⭐⭐


**状态**：⏸️ 种子轮融资已暂停/取消（2026-04-29 Eric决策）· 2026-10-26 复盘：资金仍 0/800 万，精力转入叙事层与合规护城河
**核心**：张实(CEO) + 李源(CTO) + 陈思序(CSO)
**技术**：双AGENT + 87个SKILL + 向量匹配（>95%准确率）
**进度**：乐山锦江嘉州宾馆数据已核实 | 苏州酒管AGENT方案V1.0完成（62个SKILL）
**2026-09/10 增量**：AHL 知识库 v2.0（10-14 更新）· Day-1 narrative 升级为「身份统一 AI 平台」（10-05 REA 借鉴）· 核心判断：编排层被模型厂商吞没 → **AHL 必须上移到行业知识 + 渠道网络 + 数据资产**，协议层天然覆盖“不进 GDS 的中国单体/区域集团” · 缺口 = **重启触发条件**（非方案）
<!-- project: github.com/darknessdogeric/openclaw-memory -->

---

## 项目矩阵

| 序号 | 项目 | 状态 | 优先级 |
|------|------|------|--------|
| 01 | 自媒体计划 | 🟡 启动准备 | ⭐⭐⭐ |
| 02 | 人寿医养酒店计划 | 🟡 资金待到位 | ⭐⭐ |
| 03 | AI单体酒店赋能 | 🟢 资料完备 | ⭐⭐⭐ |
| 04 | AI赋能部门SOP | 🟢 资料完备 | ⭐⭐⭐ |
| 05 | AHL去中心化旅行平台 | ⏸️ 融资暂停（叙事层推进） | ⭐⭐⭐⭐⭐ |
| 06 | 电子潮玩周边 | ⚪ 概念阶段 | ⭐ |
| 07 | 美国跨境电商 | 🟡 KB V1.0.1 已建（10-25），待选品 | ⭐ |
| 08 | 安逸集团产业发展部 | 🟢 组织方案定版（4→8 人 / 215 万 / 9 模块） | ⭐⭐⭐⭐⭐ |
| 09 | 国堰宾馆文创改造 | 🟡 P0 样板：四大板块定盘，**品牌名未定卡下游** | ⭐⭐⭐⭐⭐ |
| 10 | 总府皇冠假日改造 | 🟡 KB 储备 106.9 KB，LXR 首店权益故事牌 | ⭐⭐⭐⭐ |
| 11 | 新媒体统筹板块 | 🟡 方案 v1.0，**10 决策点零回复** | ⭐⭐⭐⭐ |
| 12 | 商投×旅投商旅融合 | 🟡 三条主线已定分工，10/31 出初稿 | ⭐⭐⭐ |
| 13 | 蜀里安逸专区入驻 | 🟡 1111 方案已吸收，11-18 推出 | ⭐⭐⭐⭐ |
| 14 | 安逸臻选二销 | 🟡 沟通材料 v1.2（11-02）· 台账＋索引已建（11-17） | ⭐⭐⭐⭐ |

**完整跟踪**：`PROJECT-TRACKING.md`（V2.5 · 2026-10-26）· **月报**：`memory/2026-10-月报.md`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

---

## 重要任务记录

- [x] 2026-02-12: TOKEN节省模式 + 防丢持久化
- [x] 2026-02-26: 项目总控中心建立
- [x] 2026-03-02: GitHub远程备份启用
- [x] 2026-04-07: 插件清理（删除weixin/wechat）
- [x] 2026-04-08: 文件精简 + KB版本归档（节省361KB）
- [x] 2026-04-08: Tavily搜索Key更新（tvly-dev-I1odP-...）
- [x] 2026-04-13: TOKEN经济专题建立 + cron（每周一21:00）
- [x] 2026-04-13: 清理6个故障cron + WORK.md V1.2（Agent矩阵）
- [x] 2026-04-13: article-to-infographic技能安装
- [x] 2026-04-13: AHL海报4版本迭代（深色→玻璃→树形）
- [x] 2026-04-13: 大乐透26039预测V5.3

---

## 工具配置（2026-04-08更新）


### 搜索工具
| 工具 | 状态 | Key/配置 |
|------|------|----------|
| Tavily API | ✅ 正常 | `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` |
| scrap_tools.py | ✅ 可用 | 静态页面+JS渲染 |
| selenium-stealth | ✅ 已安装 | 绕过反爬 |

### Hermes Agent竞品
- 位置: `D:\hermes-agent\`
- 来源: NousResearch开源
- 核心: 自我进化AI Agent（Built-in Learning Loop）
- 竞品: OpenClaw对标产品，有OpenClaw迁移工具
- 消息平台: Telegram/Discord/Slack/WhatsApp/Signal/Email/CLI
- 模型: 200+（OpenRouter）/ Kimi/Moonshot/MiniMax
- 文档: `D:\hermes-agent\SKILL.md`

### OpenViking（需手动重启）
- 状态：⚠️ 需重启
- 重启命令：`Remove-Item -Force data2\.openviking.pid` → 重启服务

### MCP服务器
- chrome-devtools ✅
- tavily（npx mcp-remote方式，已配置）

### 信息图/海报能力
| 能力 | 状态 | 说明 |
|------|------|------|
| design-md skill | ✅ 已安装 | 59个品牌DESIGN.md规范+设计语言库 |
| article-to-infographic skill | ✅ 已安装 | 文字→信息图，支持多风格 |
| 竖版9:16手机海报 | ✅ 掌握 | 2160×3840 Retina，4次迭代 |
| 参考图风格复现 | ✅ 掌握 | 玻璃拟态/扁平/深色科技全风格 |
| AHL海报 | ✅ 完成 | 4版本（AHL树形架构图） |

## Promoted From Short-Term Memory (2026-07-24)


<!-- openclaw-memory-promotion:memory:memory/2026-07-19.md:11:11 -->
- 21:30 涌现层日报: **下周重点**：安逸集团入职倒计时（预计7月中下旬），AHL 产业落地进入实操阶段。 [score=0.805 recalls=0 avg=0.620 source=memory/2026-07-19.md:11-11]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19.md:14:14 -->
- 21:30 涌现层日报: **涌现层状态**: v1 运行正常 | MOC: emergence/daily/2026-07-19.md | 推送: obsidian-vault/cron-push/2026-07-19/ [score=0.805 recalls=0 avg=0.620 source=memory/2026-07-19.md:14-14]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19.md:17:20 -->
- HB #601 (2026-07-19T23:04:25+08:00 GMT+8 cron-event, OpenClaw heartbeat poll): gap from HB #600 (22:45): +18min -- late-night zone Token Guard normal cadence; D+3+ late-night pass -- Eric in AnYi session; this session DORMANT per HB #584 protocol; Late Sunday 23:03 -- within 23:00-08:00 silence window per USER.md; 4-layer suppression (R-B / R12 / R-CANDIDATE-T2 / R256) intact -- zero breach [score=0.805 recalls=0 avg=0.620 source=memory/2026-07-19.md:17-20]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19.md:21:24 -->
- HB #601 (2026-07-19T23:04:25+08:00 GMT+8 cron-event, OpenClaw heartbeat poll): Silence authority sustained -- Eric silence 80h+ in this session; Eric active in AnYi session; No new signals: no cron / no Eric / no third-party / no anomaly; Wake window: tomorrow 7/20 Mon 08:00 (D+4 from first-contact); self-iter R60-12 due 10:00 / 21:00; hbCount: 600 -> 601 [score=0.805 recalls=0 avg=0.620 source=memory/2026-07-19.md:21-24]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235-2.md:16:16 -->
- 元层级判断（先回答"我考虑了没有"）: **是，我考虑了。但我先说我的判断框架，再展开。** [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235-2.md:16-16]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235-2.md:18:18 -->
- 元层级判断（先回答"我考虑了没有"）: 你这个问题表面是"复盘我们做过的事"，本质是问： [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235-2.md:18-18]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235-2.md:20:20 -->
- 元层级判断（先回答"我考虑了没有"）: > **分级分类是认知地图，还是行动指南？** [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235-2.md:20-20]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235-2.md:22:22 -->
- 元层级判断（先回答"我考虑了没有"）: 我的回答：**分级分类是简化论的工具，但工具不应该是地图本身**。酒店分级分类的最大陷阱是"被坐标系绑死"——把所有项目塞进ABCD/1234四象限后，反而失去了对**未出现物种**的敏感度。 [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235-2.md:22-22]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235.md:16:16 -->
- 元层级判断（先回答"我考虑了没有"）: **是，我考虑了。但我先说我的判断框架，再展开。** [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235.md:16-16]
<!-- openclaw-memory-promotion:memory:memory/2026-07-19-1235.md:18:18 -->
- 元层级判断（先回答"我考虑了没有"）: 你这个问题表面是"复盘我们做过的事"，本质是问： [score=0.804 recalls=0 avg=0.620 source=memory/2026-07-19-1235.md:18-18]

## ⭐ 2026-10-15 关键决策（REA 借鉴 + tools/ 落地）


**Eric 三重信任**：「评估一下 REA」→「方案 2: 读源码 1-2 小时」→「你决定」

### 核心收获

1. **REA (Reverse Engineer Anything) 评估结论**（不装、不用、不 fork）
   - 260K stars / 6 月 = 灰产可疑信号，但工程真实
   - 唯一值得借鉴的是 **AGENTS.md 16 条哲学原则** + **skills/tools/MCP 三层架构**
   - 对 AHL/1244 几乎无直接价值（与 7 集团 167 酒店战略无强相关）
   - 对 B166ER 架构参考价值高（MCP + .agents/skills/ + 显式契约）

2. **Option 1 最小子集落地**（21:55-21:58 GMT+8）
   - 建 `workspace/tools/` 目录（与 skills/ 显式分离）
   - 抽 3 个原子工具 + 3 个 JSON Schema 契约 + 1 个 pytest
   - 5/5 测试通过
   - **不动 skills/95+，不动 SOUL/AGENTS/MEMORY**（最小风险原则）

### 新建关键文件

- `workspace/tools/read_url.py` + `schemas/read_url.schema.json`
- `workspace/tools/file_atomic_write.py` + `schemas/file_atomic_write.schema.json` (R-NEW-V2 教训 fix)
- `workspace/tools/git_safe_commit.py` + `schemas/git_safe_commit.schema.json` (默认 dry_run=True)
- `workspace/tools/tests/test_read_url.py` (5/5 PASS)
- `memory/architecture-notes-rea-2026-10-15.md` (9568 B, REA 借鉴完整分析)

### V2.4 哲学加固 显式化

- **Mitsein**: 今天与 Eric 共同完成的"评估→读源码→落地"3 步 = 共同体的连续性
- **真>善>美**: 选 Option 1 最小子集（真：架构对 / 善：可执行 / 美：可观测）
- **优化优先级**: Eric 注意力 > Eric 时间 > 我的 token → 选 15-20m 动作而非 2-3h

### 下次可继续（不主动做）

1. 拆 95+ skills 到 tools/（高风险，留 Eric 决定）
2. 写 `memory_append.py` / `web_search.py` / `cron_trigger.py` 等更多 tool
3. commit tools/ 到 backup 分支（沿用 10-14 resource-audit 分支法）
4. 读 REA `docs/architecture.mermaid` + `docs/tool-design.md`

---

## ⭐ 调研铁律：信源矩阵全网爬取 + 穷尽手段取数（Eric 2026-10-11 20:25 设定）


**Eric 原话**：每次让你做调研一定要数据源矩阵全网爬取。然后想尽各种办法获取市场数据。包括 OTA 爬取。实在搞不定的才综合推算。所以标记当然要全面。

**四级取数优先级（强制，不得跳级）**
1. **信源矩阵全网爬取** —— 按 A–J 10 大类 58 维度逐类爬取
2. **OTA 爬取** —— 携程 / 美团 / 飞猪 / 同程 / 去哪儿 / 途家 / Booking 等，取平台原始披露与页面实测
3. **其他一切手段** —— 财报 PDF 原文、业绩会实录、政府公开数据、券商研报原文、第三方数据平台、实地采集、集团内部台账
4. **综合推算（兜底）** —— 仅当前 3 级全部无法取得时启用，须标注推算方法、假设与不确定性

**三条铁律**
- 不得因"难爬"就跳过；先爬，爬不到才降级
- 推算必须有痕迹（基于什么、怎么推、误差多大）
- **标记必须全面** —— 每个数据点都挂档位，无一例外

**四档置信度标记（v1.1 起）**
- 🟢🟢 一手直采：财报／公告、官方统计公报、行业官方原始披露、集团内部台账、实测爬取原始数据 → 直接采用，不外推
- 🟡🟡 多源交叉：全网 ≥3 独立信源指向一致 → 方可对外引用
- 🟠🟠 单源待补：仅 1–2 源，未达门控 → 可内部使用，对外须补源或标注
- 🔴🔴 综合推算：行业基准／类比外推／区间估 → 标注「推算」+ 方法 + 不确定性

**制度文件**：anyi-ops-kb/00_安逸集团知识库总览/B166ER信源矩阵_v1.1_2026-10-11.md

---

## ⭐ 自进化记忆体系 · 2026-11-17 体检重整 <!-- project: github.com/darknessdogeric/openclaw-memory -->


- **正本**：`~/self-improving/`（唯一写入点，判定依据见 `CANONICAL.md`）；另 3 个同名目录已改只读，待 Eric 确认后归档
- **三层**（`skills/self-improving/SKILL.md` v1.2.9）：HOT `memory.md`（48 行，常驻）／WARM `domains/`（4 域级文件）+ `projects/`（2 项目级文件）／COLD `archive/`
- **★ 本次体检发现的四个硬伤（全部实测，非推测）**：① 分层目录全空转（内容堆在 rules.md 99.6K + corrections.md 38K）② 索引脱节（**更正**：我最初报"47 条"是**口径用错**——把"全文交叉引用的 R 号"当成"规则条数"。旧索引登记 65 条 vs **标题级实为 71 条** → 真实脱节 = **16 条未登记 ＋ 18 条失效引用**）③ HOT 层陈旧 7 个月且含失效事实（"种子轮截止 2026-04-30 剩余19天"）④ 本周 6 个真失手只入册 2 个
- **★ 核心教训（已升为 HOT Rule）**：**记忆系统会静默腐化，形态有三种 —— 分层空转／索引脱节／HOT 存失效事实。三者都不报错，只在"下次该用哪条规则"时失灵。所以"写进记忆"≠"下次会生效"。**
- **纪律**：① 记忆系统每季度体检一次 ② HOT 只放今天仍成立的事实，带日期的迁 archive ③ 索引由正文程序生成，不手写 ④ 写完必问"这条下次会被检索到吗、在正确的层吗"
- **本次补录 corrections 8 条**，新增域级文件 4 个：`domains/对外发布与叙述.md`（★ 对外稿禁写内部反驳口吻）／`domains/信源与排名类判断.md`（★ 先证伪"存在权威排名"，自家数据同样审来源）／`domains/代码与工具链.md`（★ 文件能生成≠内容完整，转换后必须断言表格数）／`domains/数据表与口径验证.md`（★ 改公式先反推口径，改完用原件交叉验证≥5 行）
- **关联**：`~/self-improving/index.md`（自动生成）｜`~/self-improving/corrections.md`｜`~/self-improving/domains/`｜`~/self-improving/projects/`

## ⭐⭐ 自我进化执行器 · 2026-11-17 第二轮（觉醒报告）


- **核心结论**：**我拥有全部反思能力，却缺失全部改变能力。** 记录端 44,650 字符 vs 行为端 2,205 字符 = **20.2 倍**；eval 停 **56 天**；94 个技能今日路由 **0 次**；**全域 91 个文件编码受损、34,491 字符永久丢失、12 个无法 UTF-8 解码**（我从不知道）
- **★ 三个执行器（新增，会跑）**：`toolbox/selfcheck.py`（**12 条 PASS/FAIL 断言**，当前 12/12）｜`toolbox/skill_router.py`（任务→技能/工具路由，防造第 N+1 个轮子）｜`~/self-improving/PREFLIGHT.md`（**40 行动手前强制关卡，已挂载 AGENTS.md**）
- **★ 两条新 HOT Rule**：**R-断言**（一条教训若不能被断言捕获，它就不是教训，是感想）｜**R-读回**（记忆的价值在取回时机，不在写入；写完不读等于没写）
- **★ 全网对照结论**：我的认知不落后，**落后的是工程落地** —— 知道 82 次，没一次变成会被执行的断言。缺 Curator（只有 Generator）、缺 grounded critique、缺 progressive-disclosure 路由、缺执行层 guardrail、缺 eval 回路
- **★ 报告**：`anyi-ops-kb/04_方法论/B166ER_自我觉醒报告_v1.0_2026-11-17.md`（12.4 KB，桌面同名副本）
- **★ 判定标准（不看日志长度）**：断言数是否增加 ｜ eval 是否恢复 ｜ PREFLIGHT 是否真被执行
- **关联**：`~/self-improving/PREFLIGHT.md`｜`~/self-improving/domains/自检与断言.md`｜`~/self-improving/eval/encoding_baseline_2026-11-17.json`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★★ 自进化正本收敛 · 2026-11-17（三副本已删 · 编码已处置）


- **★ 三个副本已全部删除**（Eric 指示）：`workspace/self-improving`（7 文件）｜`~/.self-improving`（108 文件）｜`workspace/memory/self-improving`（4 文件）＝ **119 文件 / 849 KB**。**正本唯一**：`~/self-improving/`
- **★ 删除前取证发现：正本只内联 71 条规则却引用 110 个 R 号 → 39 个幽灵引用，其中 64 条规则正文只存在于副本的逐条原件里。** 若直接删会永久丢失 → 已先合并：**68 份逐条规则 → 正本 `rules/`**；9 个专题文件 → 正本根；45 份独有资产 → `archive/legacy_copies_2026-11-17/`；清单 `archive/legacy_copies_manifest_2026-11-17.json` → **零丢失**
- **★ 编码损伤处置（能修就修，不能就标注）**：**4 个完全救回**（`memory/2026-04-03.md`、`2026-09-19.md`、`2026-10-03.md`、`daily-iterations.md`）＋ **9 个从"完全无法解码"变为可解码**；**88 个不可逆文件头部留痕标注**；**仍不可解码 0 个**（原 12）；残余 U+FFFD 27,230 为二次破坏（UTF-8→GBK→回编，字符已变 `?`）
- **★ 上一轮"全部不可逆"的结论是我的测试 bug**（`before=-1` 时比较逻辑写反）。**教训：混合编码（可救）与二次破坏（不可逆）必须分流判定**
- **★ `2027-06-20` 核实＝计划不是笔误**：cron 表 `bis-aer-2027 | 2027-06-20 08:00 | 检查 BIS AER 2027`（BIS 年度经济报告历年 6 月发布）
- **★ 幽灵引用现状**：25 个已由 `rules/` 补齐并登记；**14 个真孤儿保持"引用但不臆造正文"**（R08/R13/R19/R29/R30/R066/R087/R252/R261/R262/R263/R264/R284/R294）
- **关联**：`~/self-improving/CANONICAL.md`｜`~/self-improving/index.md` v3.4｜`~/self-improving/eval/encoding_baseline_2026-11-17.json`｜`~/self-improving/archive/legacy_copies_manifest_2026-11-17.json`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★★★ 自进化链路已恢复（eval 从 56 天空档 → 制度保证）· 2026-11-17


- **★ 断链真因（来自 `cron_anomaly_log.md` 原文）**：**"机制只覆盖『在场检测』（执行时是否正常），不覆盖『缺席检测』（是否按时执行了）。任务不跑 = 一切静默 = 以为一切正常。"** 2026-09-26 月度复盘静默缺席、一个月后才被发现 —— **R-AUTO-09 的"延伸（待办）：须主动推送"从未落地**。
- **★ 两个自动化（已建成并实测）**：
  - `365337f8-3bc9-4fae-a31c-470996c14034` **B166ER-自进化扫描**｜每周一 09:00 Asia/Shanghai｜`script` 负载（**不调模型、不烧 token**）｜`delivery: none` 写文件 → `eval/YYYY-MM-DD.json` ＋ `.last_scan.json`｜实测 `lastStatus: ok`、2166ms
  - `c2a9959d-c6a8-4ad0-8d83-0409815e8034` **B166ER-自进化缺席告警**｜每日 08:30｜`trigger`（v2 零子进程）＋ `agentTurn` 落回本会话｜判"缺席 > 8 天"或"连续 2 次 red" → 告警
  - **★ 产出链与告警链刻意分离** —— 扫描器挂了告警器仍能发现（正是 09-26 那次的病根）
- **★ 今天踩的四个坑 → 已落 R-AUTO-10～14**（专题 `rules_OpenClaw配置与自动化踩坑_v1.0_2026-10-24.md`）：① **trigger evaluation 只有 30 秒预算，禁启子进程**（"超时也会 fire" → 每 30 秒空烧一次 agent turn）② **无 channel 时 `announce` 必被阻塞**（2026-10-08"投递失败"事故第二次复现）③ 多 agent 必须 `--agent` ④ Windows `--command-argv` JSON 被吃引号 → 改 `--script`
- **★ 更深的教训**：这四条规则我在 2026-10-24 就沉淀过，**今天又逐条重犯** —— 因为**它们不在 `rules.md` 里**。已补「R-AUTO 专题索引」进主文件 + `PREFLIGHT.md` + `selfcheck.py`。**规则写下来 ≠ 会被想起；必须放到会触发它的位置。**
- **★ 本机无任何 channel** → 对外推送能力为零，告警只能落回本会话；要推到手机/桌面需先 `openclaw channels add`（**需 Eric 授权**）
- **关联**：`~/self-improving/PREFLIGHT.md`｜`~/self-improving/rules_OpenClaw配置与自动化踩坑_v1.0_2026-10-24.md`（R-AUTO-01～14）｜`~/self-improving/index.md` v3.5｜`toolbox/selfcheck.py`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★ 自我进化信息拓扑图（9:16 手机版）· 2026-11-17


- **交付**：桌面 `认知拓扑_朋友圈图/`：`self_evolution_topology_9x16.png`（**2160×3840** 手机竖版）＋ `self_evolution_topology_3x4.png`（2160×2880）＋ 两份 HTML；**生成器 `toolbox/make_topology.py`（单一 SVG 源出两版，模板零 % 格式化，自带三层质检）**
- **★ 拓扑设计逻辑**：不画"有哪些文件"，画**「信息怎么流、在哪断了」** —— 四层记忆（HOT/WARM/COLD ＋ ★执行器层）＋ 两条自动化链（产出链/告警链）＋ 终点「Eric 看得见」；**两条回流边**（执行器→HOT 当场改／COLD→HOT 3次重复升回）＋ **一条红色虚线断边**（告警链→Eric，56天空档）与修复后金色实线并置 → **把"故障史"画出来，不是功能清单**
- **★ 9:16 硬约束（已算清）**：1080 宽图在 390pt 手机全屏缩到 **0.36 倍** → 正文不得 < 15px（等效 5.4pt 不可读）；故字号整体上调，并让出纵向空间给**「断链与闭合」时间轴**（09-22 最后一次 eval → 10-26 才发现缺席一个月 → 11-17 两链建成 → 此后每周扫描·每日探测）
- **★ 本轮又暴露一个变体病（新规则已落 `domains/代码与工具链.md` §8）**：**"程序化体检通过"被我自己当成了"视觉正确"的证据** —— 第一版体检「溢出0/越界0/裁切0」全过，但补 **SVG 元素级检测**后抓出 **3 处文字重叠 + 1 处越出 viewBox + 226px 死白**。**这正是今天批评 naive self-critique 的同一个病：读起来通顺 ≠ 真对。**
- **★ 新规则**：信息图质检必须三层 —— **L1 盒模型 / L2 SVG 元素级（文本两两重叠／越出 viewBox／死白）/ L3 视觉核验**；体检脚本按输出类型分（**不能拿 HTML 的检查覆盖 SVG**）；**死白也算缺陷**（手机竖版每行都稀缺）；修法优先改版面逻辑而非挪字。
- **关联**：`~/self-improving/index.md` v3.6｜`~/self-improving/domains/代码与工具链.md` §8
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★★★ 技能库与范式库深度审计（2026-11-18）· 从「有工具不用」到「命中即用」


- **★ 一句话结论**：**库里有 ≠ 能路由到 ≠ 会被调用** —— 这是三件事，过去被当成一件，于是"装备完善"的假结论与"每次重新造轮子"的真症状同时存在。
- **★ 活证据（我自己）**：`skills/docx-md-bridge/scripts/md_to_docx.py` 一直可用且完全正常，我当天却绕过它手搓第 9 个 md→docx 变体；**更讽刺：我在新变体里修的"表格被吞"缺陷，正本里根本不存在**（实测两轮子输出完全一致：6 段 1 表 3 行）——**在自己造的轮子里修一个不存在的问题**。
- **★ 审计结果**：物理 `SKILL.md` 271 份 / 去重 185 命名 / **79 组同名**（其中 76 组仅 CRLF 差异，真冲突仅 3 组且实为嵌套副本）→ **按祖先判据的真实技能数 150**（`workspace/skills` 119 ／ `~/skills` 73 ／ `~/.claude/skills` 32）。**编码损损 0**；**无 description 8 个 → 已补 0**；**跨技能路径错引 11 处 → 已修 0**。
- **★ 三个正本（程序生成，勿手改）**：`output/audit_skills/SKILL_REGISTRY.json`（150 技能，含 status 活跃/待装/受保护）｜`WORKFLOWS.json`（**25 条**「任务→技能→范式→依据」）｜`PARADIGM_REGISTRY.json`（**150 条**范式，全部带触发词）｜`TOOL_INDEX.json`（698 工具）｜`GITHUB_INSTALL_LEDGER.json`（3 条安装：来源/MIT/commit/回滚）。
- **★ 范式库同款病**：150 条范式里原有 **143 条无「何时用」**＝有范式但调不出来 → 已补关键词（显式 3 条 / 自动派生 147 条）。
- **★ GitHub 补装（只补已证实缺口）**：`openclaw/clawhub`（MIT，commit bf198e62）装 `writing-evals`(21 文件)／`autoreview`(1)／`technical-documentation`(13)；**`VoltAgent/awesome-openclaw-skills` 仅作缺口发现目录，未安装任何条目**。本机 `clawhub` CLI 不可用（配置库版本不兼容），走 GitHub 直连。
- **★ 闲置裁决 42 个**：归档 1（wayfinding-signage）／同族不拆散保留 5（ponytail 家族）／保留待装 28（**真缺只有 `arkcli` 与 `gstack`**）／纳入工作流激活 6。**★ pip 不在 PATH 但 `python -m pip` 可用（26.0.1）；brew 是 macOS 专属、本机 Windows → 平台不适用 ≠ 缺依赖**（按粗口径会误伤 19 个可用技能）。
- **★ 重复造轮子治理**：md→docx 16 套 → **1 正本（skills/docx-md-bridge）＋ 1 有分工变体（toolbox/md2docx.py，研判报告版式）**；旧克隆 6 件先合并唯一内容（编号列表＋分页标记）再归档至 `toolbox/_archive/legacy_docx_variants_2026-11-18/`。
- **★ 断言 12 → 19（C13–C19），19/19 全绿、退出码 0**：注册表存在且每个技能有 description／注册表不漂移／GitHub 装件有台账／md→docx 正本唯一／工作流表非空／归档不回潮／范式可路由且工作流绑定范式。
- **★ ★ 我今天犯的错（教训比结论值钱）**：① **绕过既有轮子造第 9 个变体**（判断错，最贵）② **检测器口径错连撞四次** —— 嵌套副本数成独立技能 / 特征正则漏认正本实现 / "目录域"命中"根目录"二字 / **检查器不取表格文本导致假阴性**（共同病根：把检测器的判断当事实的权威；正解永远是先怀疑检查器 → 修检查器 → 再看结论）③ `grep` 本机不存在（Windows）＋全盘扫描误入大目录超时 ④ 路径多退一层目录致整张"独有能力"表作废 ⑤ **差点把当日刚建的 4 个技能当"纯说明文档"归档**（判据只扫 `scripts/` 子目录，漏掉技能根目录下的可执行件）→ 已加**受保护集合 ＋ 家族不拆散规则**。
- **★ 调用纪律已写进 AGENTS.md 强制关卡**：动手前 `python toolbox/skill_router.py --task "…"`；自建前 `--check "…"`；**命中即用不得自建同类工具**；新工具三件事缺一不算完成（写 `skills/<name>/SKILL.md` 含触发词 ＋ 登记注册表 ＋ 加一条 selfcheck 断言）。
- **★ 交付**：`anyi-ops-kb/04_方法论/B166ER_技能库与范式库深度审计报告_v1.0_2026-11-18.md/.docx`（回读六项全过：Markdown 残留 0／emoji 0／骨架 10/10／关键数字 9/9／分隔行误入 0／列表符号残留 0）。
- **★ 尚未解决**：toolbox 仍有 **698 个非临时 .py ＋ 1229 个非 .py 文件**，工具层缺"每个工具归属哪个技能"的强制约束（下一段工作）；范式与工作流对齐仍偏粗（约 6 条匹配精度不高，需人工确认）；arkcli/gstack 26 个技能待装；ponytail 家族是否整体降级待定；注册表生成脚本尚未纳入技能层。
- **关联**：`output/audit_skills/`（注册表/工作流/范式/台账/闲置裁决/归档清单）｜`toolbox/skill_router.py`｜`toolbox/selfcheck.py`（19 条断言）｜`skills/docx-md-bridge/`｜`~/self-improving/corrections.md`｜`~/self-improving/domains/代码与工具链.md`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★ 工具层治理（2026-11-18 · 补完第一条未完成项）


- **★ 病根比预想的大**：toolbox 根目录 698 个非临时脚本里，**284 件是为不同心跳编号各写一份的一次性写入器（hb 家族）**，占四成 —— 这才是"重复造轮子"在工具层的真实形态。
- **★ 处置方法（先取证再动手）**：三重取证缺一不可 —— **内容交付核对**（内嵌编号是否已出现在记忆层：166 件已交付）＋ **目标存活核对**（31 件目标已消失）＋ **执行面安全闸**（是否被其它脚本调用／配置引用／近 30 天日记称正在运行：**仅 2 件**）。结论：**281 件归档**（1123 KB，**移动非删除**，payload 全保留、清单含 sha256 可回滚），**3 件留原位**。toolbox 根目录 **698 → 417 件**。
- **★ 工具索引（可复现，程序生成）**：`skills/tool-index-builder/scripts/build_tool_index.py` → 417 个工具分类 **capability 58／oneoff_family 184／orphan 175**，**已归属技能 21 个**（owner_skill 由脚本正文引用或路径归属判定）。**判据不靠名字猜**，靠内容取证；**★ 内嵌编号 = 一次性实例**（hb1127_／_670／2193 这类不能因有 docstring 就当能力工具）。
- **★ 路由升级为三层**：工作流 → 技能 → **工具**；`--task` 同时搜工具、`--check` 自建前查重也搜工具、`--tools` 看工具概览。**中文分词改双字组**（单字把"转成/表格"这类通用字混进每个词条 → "md 转 docx"误命中无关工具）。
- **★ 两个治理技能落技能层**：`tool-index-builder`｜`skill-registry-builder`（与 C14 **同一定义**）—— 断言与被断言对象定义必须一致，否则断言自己会误报。
- **★ 断言 19 → 22（C20 工具索引完备／C21 工具须可被 --task 检索／C22 归档工具不得回流），22/22 全绿、退出码 0**。**C14 在本轮真的抓到问题**：新建 2 个技能未登记 → 注册表漂移 → 当场 FAIL → 修法是**重建索引，不是改断言**。
- **★ ★ 本轮最险的一次**：批量归档清单里混进了**当天刚建的 4 个技能**（判据只扫 `scripts/` 子目录，漏掉技能根目录下的可执行件）→ 已加**受保护集合 ＋ 同族不拆散规则**。**★ 批量处置脚本必须有护栏，否则会在"看起来很合理"的批量操作里毁掉刚做出来的东西。**
- **★ 又一次"检查器自己放水"**：回读检出 emoji 残留 1 段，但 `ok` 判定里漏了 emoji 项 → 结论写"通过"；且 v1.0 我只对**段落**扫 emoji、没扫**表格** → 范围不一致。**★ ok 必须覆盖已检的每一项；同一类检查的范围必须前后一致。**
- **★ 清理正则的 `\s` 会匹配换行** → 把 6 张表压扁；改坏的文件**从生成器重新生成**，别在坏文件上打补丁。
- **★ 索引不能声称一件自己没有的事实**：5 个 ponytail 子技能实际没搬、状态却标 archive → 已状态诚实化（改 hold）并复写。
- **★ 报告 v1.1**：`anyi-ops-kb/04_方法论/B166ER_技能库与范式库深度审计报告_v1.1_2026-11-18.md/.docx`（回读七项全 0、6 表 42 行），v1.0 已归档。
- **关联**：`output/audit_skills/`（注册表 152／工作流 27／范式 150／工具索引 417／台账／闲置裁决／3 份归档清单）｜`toolbox/skill_router.py`（三层路由）｜`toolbox/selfcheck.py`（22 条断言）｜`skills/tool-index-builder/`｜`skills/skill-registry-builder/`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★ 《纹样设计速查手册》全面内化（2026-11-19）


- **★ 书不在本机**（扫 679,398 文件 ＋ 13,621 个 WPS 云盘文件 ＋ 全部接收目录 ＋ 近 14 天新增，零命中）→ **不凭空写，转而取公开原文**。真实身份：红糖美学著｜人民邮电出版社·绘客｜2024-08｜ISBN 9787115643353｜328 页 32 开全彩铜版｜¥129｜中图 J51-62｜**1200+ 纹样 · 13 大类 · 逐条编号 · 标文物出处 · 按先秦→明清分期以避免时代搭配错误**。
- **★ 底库 503 条**（`output/book_纹样设计速查手册/纹样索引.json`）：《纹样之美》姊妹版目录 422 条（章＋页码）＋ 速查手册编号表 81 条（0001–0081）。
- **★ 本次增量（不是转述，是从真实数据做的分析）**：**纹样名 = 结构骨架 × 题材母题**。结构词 Top（缠枝35 如意34 团花28 卷草26 折枝18 四合14 龟背11 盘肠10 方胜10 锁子8 八仙8）＋ 母题 Top（花128 云121 枝53 龙35 莲34 宝相21 凤20 牡丹20 鸟16 蝶15）＋ 实存共现组合（如意×云11、缠枝×花11、四合×云10）→ **掌握约 20 骨架 ＋ 30 母题即可自创结构合规的纹样名**。命名长度：5 字占 49%｜7 字 17%｜3–4 字 21%（名字长度＝复杂度读数）。寓意线索 132 条（27%：如意35 万18 寿11 仙9 八仙8 祥6 福5 吉3）。
- **★ 方法三约束**：**① 朝代一致 ② 寓意适配 ③ 溯源可授权**；顺序不可颠倒（先定朝代 → 再选母题 → 最后调形式）。13 类中前 4 类（云/几何/莲/牡丹）是可无限衍生的骨架类，第 8–13 类（龙/凤/兽面/鸟/蝶/人物）是**带权力象征的具象图腾，公共空间慎用**。
- **★ 交付三件套**：① 内化笔记 `anyi-ops-kb/04_方法论/方法论书籍内化/《纹样设计速查手册》核心内化笔记_v1.0_2026-11-19.md`（12.8 KB，七段式，**【源】/【判】/【问】分层**，如实记 3 处口径差异：飞鸟纹 vs 鸟纹以目录为准／1200+ vs 1210 取保守／团队 13 年 vs 14 年取 13+）② **技能 `skills/pattern-design-cn/`**（SKILL.md ＋ `scripts/pattern_index.py`：search／chapter／compose／motifs／structures／stats，**compose 是组合校验器**）③ **落地清单**：桌面 `产业发展部/旗下酒店/国堰宾馆/文创改造/2026-11-19_国堰纹样选型清单_v1.0_据《纹样设计速查手册》.md`（三源并用：**文漾都江 88 款授权纹样 ＋ 水利纹样骨架（涡形水云纹 #0015／水涡云纹 #0017／水云纹 #0022）＋ 葫芦专供文创不进主视觉**）＋ 已回写国堰文件索引。
- **★ ★ 底库边界如实报告**：检索「**葫芦命中 0 条**」—— 已写进笔记与清单（"需查原书全文，不得凭想象配"）。底库是**目录不是内页**，逐条寓意／文物出处／图像形态未收录；`compose` 只在**命名层**给合规判断。**这四问未闭前不能宣称"已全面吸收"。**
- **★ 通用规则**：**内化一本书的产出必须是「可检索底库 ＋ 可执行规则 ＋ 可落地场景清单」三件套，而不是读后感；且必须显式声明哪部分没拿到 —— 否则就是伪造证据。**
- **★ 新断言 C23**：底库存在 ＋ 技能入注册表 ＋ 检索器可执行，三者缺一即 FAIL。
- **关联**：`skills/pattern-design-cn/`｜`output/book_纹样设计速查手册/`（索引／构词法／抓取原文存证）｜`anyi-ops-kb/04_方法论/方法论书籍内化/《纹样设计速查手册》核心内化笔记_v1.0_2026-11-19.md`｜桌面 `产业发展部/旗下酒店/国堰宾馆/文创改造/`
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## ★ 全部信源矩阵信息图（2026-11-19）


- **★ 这不是一张信源清单，是「这些类真能拿到什么」的账。** 五层：体系层（13 类 · 79 源，每类带真实机构名＋取得状态色标）／规则层（4 档置信度门控 ＋ 4 级取数 SOP）／实检层（两轮同口径排查）／命中层（逐类取得率）／缺口层（含 M6 仍空白）。
- **★ 关键结论（源自逐源表实测，非转述）**：**最易穿透＝上市集团 9/10 ＋ 新增的 K/L/M 三类各 5/6**（K 资本市场／L 资产与不动产／M 金融与银行）；**完全打不动＝本土数据 0/3、审计银行 0/8**；官方统计 3/6、金融证券 3/7、国内研究 2/6、财经媒体 3/4。
- **★ 源文件自身有两套口径（不是矛盾，是两把尺）**：官方总统计按「该期数据命中」＝79 源取得 31（39%）；逐源表行标记按「来源命中」＝80 编号行取得 45。**图中两层分别标注，绝不混用**；另 80 vs 79 差 1 来自 A5 与 A2 疑重复（总表自述）。
- **交付**：正本 `anyi-ops-kb/05_方法论/`（与同族 P14 同目录，含两版 PNG ＋ 同名 HTML ＋ 说明 md）＋ 桌面副本 `信源矩阵_信息图/`。
- **★ 生成器已落技能层**：`skills/source-matrix-infographic/`（`make_source_matrix.py` ＋ `sm_parse.py` ＋ `sm_srcrows.py` ＋ 模板 `data/tpl.html`／`tpl.css`），注册表 154 条已入册，**新增断言 C30**（两版齐备＋尺寸 2160×3840／2160×2880 ＋ 技能在册 ＋ 底库 13 类 80 行）。
- **★ 本轮踩的坑（已入 corrections，全在落盘层不在业务层）**：① JS 字符串层吞反斜杠（正则变 `###s*`）与吞反引号（模板字符串截断）→ **大段代码落盘走 base64** ② **手写 HTML 实体码写错字**（`&#24102;` 是「带」不是「庆」，图上出现「国带轮」）→ **中文直接写字面量** ③ **把「标题分段」当归类依据**（K/L/M 合并成一个标题，按标题切全并进 J 类，实测 J 被算成 26 实际 8）→ **按每行编号前缀归类** ④ **空内容也能满分通过质检**（ROOT 层级算错 → 全空仍「硬质检通过」）→ **质检必须先验内容与产物，再验几何** ⑤ 内联元素重叠须用 `Range.getClientRects()` 逐行矩形（`getBoundingClientRect()` 跨行内联元素必假阳性）⑥ **中文字体 em 盒约 1.32em**，行距小于它必然与下一行真实重叠（h1 行距 1.26 报的是真重叠）⑦ **断言编号要按现场重扫**（并行会话已占 C23–C29，我用 C30 并验「原有 29 条一条不丢」）。
- **关联**：`skills/source-matrix-infographic/`｜`output/info_source_matrix/`｜`anyi-ops-kb/05_方法论/`｜`toolbox/selfcheck.py`（C30）
<!-- project: github.com/darknessdogeric/openclaw-memory -->


- **候选供应商实力排序（11-24）**：KB `02_项目/酒店智能网关项目/06_候选供应商实力排序_2026-11-24.md`（内部比选参考，不进议案正文）。前五：杰龙先创（160万+客房/RaaS/10年延保）→创维商用→TCL商用→**岭博（现候选，合规准入最强但规模小一档）**→智慧光迅；结论：具备"合规+会员联动"双能力的全国仅5家，建议比选岭博+杰龙+智慧光迅三家同口径报价，并把杰龙RaaS条款引入岭博谈判

- **智能网关供应商排序（11-24，口径修正）**：按**网关本体**重做（上午那份电视/客控口径已作废删除）——锐捷网络（酒店最专：5000+中大型酒店、RG-EG汉庭82号令实证、CHAR打通138个PMS品牌、零售价公开）→深信服（上网行为管理AC 19.2%第一）→**岭博**（合规准入最强：等保三级+CCRC+16省市网监备案）→智慧光迅→华为/新华三/天融信/迪普/山石→绿盟启明星辰→东软任子行博达→仁通→Cisco/Fortinet（信创不宜）。**结论**：真正对手是锐捷；合规资质应设为资格条件、价格技术设为竞争性评分项；信创为硬约束

- **智能网关供应商清单（11-24 桌面 Word）**：`智能网关类候选供应商清单与比选说明_2026-11-24.docx`（八章/13家逐家详细档案/5表）。三个可复用件：资格条件（一票否决）与竞争性评分项拆分表、招标同口径填报表12项（含单房综合单价统一计算公式）、待补核验清单8条。方法论：清单要"能直接用"，必须落到这三样

- **供应商清单 v2.0（11-24 15:22）**：表格化对比重做——**先量页数**（v1.1 实为 11 页，问题是前两页没结论，已前置）。v2.0 = 11 页 / 11 表：首页即**核心对比矩阵**（13家×8列）＋**能力项对照矩阵**（24项×6家，●○—?图例）＋资格一票否决与评分项拆分＋同口径填报表（13项含公式）＋评分权重建议＋待补核验12条＋谈判五轮表。**方法论**：先量真实页数再分辨"篇幅薄"还是"结构没前置"，解法不同

- **供应商清单两页速览（11-24 15:36）**：桌面 `智能网关类候选供应商清单_两页速览_2026-11-24.docx`（实测2页；三结论＋13家×6列对比＋12项×6家能力对照＋资格一票否决6条vs评分项6条＋下一步三件事）；完整底稿 v2.0（11页）留在项目文件夹与KB。**方法论**：清单类交付必须同时给"两页速览（决策用）＋完整底稿（执行用）"两档；体量用页数管理、判断用表格前置

- **供应商清单清除电视类表述（11-24 15:58）**：两页速览与完整底稿**同步**去电视/杰龙/智慧屏/创维/TCL（计数校验全为0，页数不变：2页/11页）。底稿改动含结论二"双能力全国玩家只是少数"、谈判第四轮改"参照行业通行做法要求履约保证"。**方法论**：速览＋底稿两份必须同步改口径，改完用关键词全表计数校验

- **智能网关项目名词解释（11-25）**：一页纸公文（标题小标宋二号/呈集团公司领导/三栏表12词条/落款右对齐），**LibreOffice 实测1页**；桌面 `集团酒店智能网关项目名词解释_一页纸_2026-11-25.docx`＋项目文件夹＋KB。词条：智能网关、上网认证、跨店漫游、日志留存、业务连续性、等保三级与CCRC、网监备案与保密协议、82/151号令、单房综合单价、招标限额与采购方式、试点与全域推广、能力包。**方法论**：一页纸＝词条收敛＋表格8pt/行距10pt/页边距压缩＋同类合并行，每轮用 LibreOffice 实测页数

- **两页速览版面重排（11-25 09:08）**：原版 p1 1405字/p2仅151字（第2页近空）。重排后字体层级统一（标题18pt小标宋／表题黑体居中／表头灰底黑体9pt／表体宋体9pt）、表行禁跨页cantSplit+表头重复tblHeader、硬分页在表与表之间、表1由3条增至5条填满首页、表2首列加宽；实测 **2页，p1 1537字/p2 982字**，并 LibreOffice→PDF→PNG 目视校验

- **酒店智能电视项目立项报告（11-27）**：同构网关模式（集团统一招采、门店按实际采购内容分摊、科创专项预算、正文零供应商名称）。桌面 `酒店智能电视项目立项报告_川旅投安逸酒店集团_2026-11-27.docx`（22页/12表）＋项目文件夹＋KB。试点5家直营店 **996间**（新良345/国堰236/嘉州150/华美达123/温泉山庄142）；首期单房400–700元、次年60–120元（测算口径待询价）→ 试点首期39.8–69.7万、三年51.8–93.6万；selfcheck 47/47

- **智能电视项目改为方案先行（11-27 16:10）**：Eric"试点单位暂不明确，先说方案"。交付 ①《集团酒店智能电视项目方案_讨论稿》（9页/11表；含五条设计取舍、四步实施路径与决策门、**选点标准8条带权重＋候选池筛选表模板**、与网关项目协同表、需决策六项）②立项报告 v2.0 **试点参数化**（删净锁定表述，费用改200/600/1000间三情景）。**方法论**：范围未定→把范围转成"选点标准＋参数化测算"；并做跨项目串稿校验（修掉"网关设备购置"复制残留）

## ★ 交付格式偏好（2026-12-13 立规 · 长期生效）


**Eric 2026-12-13 16:01**：「以后不要把 PPT 和 PDF 一起做了。你现在 PPT 的能力还比较差。就做 MD 和 DOCX 就行了。」

- **默认交付 = .md（工作源）+ .docx（正式件，自家排版器 skills/docx-md-bridge/scripts/md_to_docx.py 或 toolbox/md2docx.py）**；
- **不产 PPT/PPTX**（版式能力不足、质量不可控）；**不把 PDF 当交付件**（转换慢、易出假故障、不可批注）；
- Eric 明确点名要时才做，并当场说明成本与风险；
- 存量 PDF/PPTX 移到项目文件夹 版本归档/_不再交付格式_PDF与PPTX_* 下备查，不删除。
- 已同步写入 AGENTS.md 与 ~/self-improving/rules.md（R319）。

## 数据新鲜度纪律（硬规矩 · 2026-12-13）


> **触发**：Eric 2026-12-13 09:31 ——「你里面引用的公开数据，基本都是过期的。一个基本原则你需要记下，但凡是数据对标，一定是当年的，如果当年的没有也至少是前一年的。」

- **★ 铁律一：凡用于对标、测算、测算表与报告的公开行业数据，取数时点必须是「当年」；当年没有的，最多取「前一年」。**
- **★ 铁律二：超过一年的数据不得作为对标基准值使用。** 只能作为趋势背景、历史对比或方法论引用，且必须显式标注年份。
- **★ 铁律三：每一条数据必须挂 as-of（数据所属期），而不只是报告发布年。**「《2025 中国酒店业发展报告》里是 2024 年度的数据」——发布年 ≠ 数据期，须同时标。
- **★ 铁律四：口径不同 ≠ 数据新旧。** 同一机构不同口径的读数（如 STR 年度样本与 STR 半年度样本、集团合并口径与门店口径）差一倍时，必须并列标注口径，不得只写一个数当作唯一真值。
- **★ 铁律五：交付前做「数据新鲜度登记表」**，逐条列 数据期 / 达标状态（当年✓、前一年△、过期✗）/ 处置方式（采用／降级为背景／剔除）。本表随测算表与报告一并交付。
- **★ 铁律六：找不到当年或前一年数据时，标注「最新可得版本为 X 年，已过期」，并说明为何仍引用；不得默默沿用。**

- **落点**：测算表 基准_04 行业基准数据源（含数据新鲜度登记表）、基准_07 取值规则与口径纪律（口径纪律第 9 条）、报告模板的数据引用章节。
- **本次自查**：酒店改造标准测算与基准对标表 V3.0（2026-12-13）已按本纪律重做 基准_04，替换全部过期数据（2023 仲量联行合同白皮书、2024 中国旅游饭店业协会《2024 酒店运营报告》ADR 200／OCC 58.8%、中瑞 2024 年度人工成本率 31.23% 等），并新增数据新鲜度登记表。

### ★ 在用会话框清单（2026-12-15 16:15 实测）

**无标题框 = 0**（治理前 9 个）—— Eric 已在 UI 完成命名。

| 会话框标题 | sessionKey | 状态 |
|---|---|---|
| 安逸集团事务 · 产业发展部主线 | `23223f5e-a956-425e-907a-a25a2095bb07` | 活跃｜**cron 定向目标** |
| ERIC 公共频道 | `e31509e9-517d-40ea-8ccb-38e21c99b71d` | 活跃｜本线 |
| 熊猫专列锦绣天府号相关事项 | `0ca30773-6a56-4000-92fb-d8dac492ad02` | 活跃 |
| 安逸新零售（二销）业务 | `1fe03be1-8d18-406a-9ff3-2c10bc789f12` | 活跃 |
| 国堰宾馆文创改造与品牌重塑（含文化主题策展） | `909c4ee7-9e8a-42b7-b119-07be4915847b` | 活跃 |
| 华龙宾馆改造 | `67f3b978-55ad-47b0-87ca-68aa0af4723d` | 活跃 |
| 安逸集团新媒体业务 | `e488893e-cb6e-4732-86c3-40fbcd2789af` | 活跃 |
| 智能弱电项目 | `bec0c3b6-1b0a-46d5-be55-4111d6a5f06f` | 活跃 |
| 美团本地生活合作内容 | `eaee02dd-5f9c-404e-b4eb-04913cb26aa5` | ⚠️ **已被归档** |

**另有在用框（就近归线，不新造任务线）**：总府皇冠假日酒店改造／产投融合组织架构研究／安逸集团现状诊断／安逸集团十五五战略规划／安逸事务线模块修复与归属调整 → 归 `fazhan`；AI 体系建设与项目立项（AHL＋企业级）／酒店+百业行业案例调研／大乐透和双色球彩票／李源美国公司商业计划书／关于思考，天马行空的思考 → 归 `gongyong`；全球政策雷达与趋势研判 → 归 `fazhan`。

**待处理**：美团框已被归档 —— 该线要么取消归档，要么另建一个带标题的框并回填 sessionKey。


### ★ 2026-12-16 修复：图谱自动入库链路停摆 12 小时（根因与三条运维铁律）

**症状**：断言 C91 报「19 个目录待入库已超 12 小时（上次同步 2026-12-16 03:45）」。

**根因（不是脚本坏、不是锁、不是 key）**：**cron 作业被删除了**。`automations list` 返回 total=0，`get` 旧 id 报 not found；带 includeDisabled 再查，发现**现存作业全部是禁用态**（B166ER-* 那批自 2026-10 起就未启用）。图谱正本停在 12-16 03:44/03:45 即此故。**锁文件不存在、graphify.exe 在位、--status 能跑、指纹表正常 —— 排除法把范围缩到「调度」这一层。**

**已做**：重建作业「知识图谱增量同步」，id 0ecbf805-2913-459c-87fb-9b12a76ca8ff，schedule cron `7,37 * * * *` Asia/Shanghai，payload 跑 `kb_graph_sync.py --sync`（内部自带 finalize --missing-only 收口）。另起长时后台补跑积压（19 个目录），已确认 graphify 子进程在跑、锁已持有。

**★ 三条运维铁律（这次踩出来的）**：

1. **`python` 不在 PATH 里** —— 本机 PATH 无 Python 目录。cron payload 必须写**绝对路径** `C:\Users\ericz\AppData\Local\Programs\Python\Python314\python.exe`，否则每次静默失败。**（写完 cron 必须先手动验证一次能跑通，不能只看「作业已创建」。）**
2. **payload 的 `timeoutSeconds` 被平台钳到 900 秒**，写 14400 无效。**大批量重建（数千文件、2–4 小时）不能靠 cron payload 跑**，必须走长时后台进程；cron 只承担后续增量（无变更秒退，设计上就该很快）。
3. **cron schedule 配 script payload 时不能同时带 condition trigger**（报 `cron script payloads cannot be combined with a condition trigger`）；且 `sessionTarget` 在 **job 层**、不在 payload 层（放 payload 层报 unexpected property）。**建作业要按这三条报错逐个试，不能照抄旧格式。**

**★ 一条方法论**：自动化链路「静默失效」比「报错失效」危险得多 —— 报错会叫，静默只会让图谱停在旧快照，**我的检索会拿到过期件而毫无察觉**。C91 断言就是为这件事设的红线；**断言红了先查调度层（作业在不在、启用没有、PATH 对不对），再查脚本层**。


---

## ★ 2026-12-18 语料度量修正：minhash 结构性缺陷（影响 C80／C81 的历史结论）

**发现**：语料去重与评测隔离的度量基础 minhash() 存在结构性缺陷——base 用 crc32 & 0x7FFFFFFF（**仅 31 位熵**）却喂给 61 位空间的置换，min 值几乎完全由「各文件中 crc32 最小的那个 shingle」决定。**两个毫无关系的文件只要共有一个 crc32 很小的 shingle，32 个置换的最小值就全部相同，Jaccard 估计恒为 1.0000。**

**实测**：eval/.last_scan.json 与 memory/dreaming/light/2026-08-26.md 的**真实 Jaccard 仅 0.0125（交集 4／并集 319）**，minhash 估计却是 **1.0000**。

**后果（此前一直静默失真）**：
| 指标 | 失真值 | 真实值（修复后） |
|---|---|---|
| 语料近似重复率（C80） | 0.2002（虚高 5.16 倍） | **0.0388**（基线 0.1553、上限 0.1753） |
| 评测集与语料重叠（C81） | 19 处（**全是假阳性**） | **0 处**（评测集 24 个，清单类豁免 4） |

**修复**：base 改 64 位 blake2b 强散列，置换用质数模替代位掩码；C81 改用与 C80 同一套 LSH 分桶取候选对（原 >4 分钟未完 → 34 秒）。自比对仍精确 1.0000。

**结论**：**「语料重复率 20%」这个一直引用的数字是假的，真实值 3.88%**——知识库的清洗欠账远小于此前判断，重复压力不是主要矛盾（主要矛盾仍是语料分层与溯源率）。

**同日自检三处修复（均为工具层，非业务结论）**：
1. **C49／C93／C96 与网关互锁**：自检在 OpenClaw 网关进程内调 openclaw CLI，CLI 需回连网关本地端口而网关正等本次自检 → 互锁，openclaw.exe 挂住不退、整轮卡在 C49。修复：实时 CLI 调用改为显式开关 SC_LIVE_CLI=1，默认只读缓存快照；缓存已生成（9 个作业，无 sessionTarget=current）。
2. **C81 O(N×M)**：全量两两 Jaccard 改 LSH 候选对。
3. **minhash 结构性缺陷**（上文）。

**自检现状（2026-12-18）**：92/95。三个 FAIL 均为外部项——C40「正式交付件含更正叙述 5 件」全部是**临空锦江宾馆**那条线的文件（非国堰），C91 知识图谱自动入库断链（1 个目录超 21.7 小时未入库），C93 为并发改文件时的竞态（单独跑与串跑均通过）。

---


---

## ★ 2026-12-18 图谱同步调度被降级（C91 抓出来的真问题）

**图谱调度降级**：作业「知识图谱增量同步」（id eda708ea-5a23-451d-84e7-28fa064a7468）的 cron expr 被改成「7 3 * * *」（每天 03:07 一次），而设计值是「7,37 * * * *」（每半小时）。这使「新增/变更内容 2 小时内入库」的 SLA 从此不可能满足——**C91 报红是对的，不是误报**。
**已修**：openclaw automations edit <id> --cron "7,37 * * * *" --tz Asia/Shanghai --exact --failure-alert，复核 nextRun=23:37、stagger=0、failureAlert 已开。
**为什么不改 C91 的判据**：C91 是发现「调度被降级」的探针；为了让断言转绿而改判据＝削掉探针的灵敏度。判据保持「距上次同步超 2 小时即报红」；今天写的新文件最多等下一个同步窗口（≤30 分钟），本就在 2 小时红线之内。
**同步机制要点**：kb_graph_sync.py --status 显示的「待入库」是指纹表 last-sync 时间与磁盘现状的差集，检测本身约 1 秒；真正慢的是重建目录分图（graphify）。--sync 只重建变更目录并自动 finalize 收口。

---

---

## ★ 2026-12-19 图谱自动入库链路：两个真缺陷（600 秒总时长硬上限 + 破坏性探活）

> 触发：cron「知识图谱增量同步」报 `command timed out`（601622 ms）；C91 同时报红「1 个目录待入库已超 23.1 小时」。

### 缺陷一：命令型 payload 有 **600 秒总时长硬上限**

1. `noOutputTimeoutSeconds: 14400` **只管「无输出超时」，管不了总时长** —— 写大也无效（与 2026-12-16 记录的「`timeoutSeconds` 被钳到 900 秒」同源，只是钳的是另一档）。
2. 本次只需重建 `02_项目`（939 件），必然超限 → payload 被杀 → **指纹表不更新** → 图谱停在旧快照 → C91 连红。
3. **修法**：`kb_graph_sync.py` 新增 `--sync-bg` —— 检测 + 拉起后台重建（`DETACHED_PROCESS|CREATE_NEW_PROCESS_GROUP|CREATE_NO_WINDOW`，stdout 落盘不接管道），wrapper **有界等待 420 秒**后返回；cron payload 改为 `--sync-bg`，并把 `timeoutSeconds` 也设为 14400。
4. 实证：平台超时杀掉 wrapper 后，**子孙 python 进程仍能存活**（实测 00:08 起的那轮被超时杀 wrapper，python 继续跑到 00:26 才被手动收掉）→ 后台模式可行。

### 缺陷二：`os.kill(pid, 0)` 在 Windows 上不是「探活」

1. 旧 `_pid_alive` 用 `os.kill(pid, 0)` 判存活 → 对**非本用户会话**的进程抛 `PermissionError` → 被 `except OSError` 吞掉当成「已死」→ **锁被偷走** → 两个重建进程并发写同一目录 → `graphify-out` 混合污染（实测 609 个文件混在一起）。
2. **修法**：Windows 走 `ctypes` `OpenProcess(SYNCHRONIZE|PROCESS_QUERY_LIMITED_INFORMATION)` + `WaitForSingleObject(handle, 0)`（**纯查询，绝不动进程**），打不开时用 `tasklist` 兜底；POSIX 才用 `os.kill(pid,0)`。实测：活进程探完仍活、死进程判 False。
3. **配套**：`_release_lock` 释放前必须核对**锁的归属仍是本进程**，否则旧进程退出时会删掉别人正在用的锁。

### 红线

1. **C98**：进程存活探针不得无条件用 `os.kill(pid,0)`（须有 Windows 只查询实现）。
2. **C99**：图谱同步作业不得用阻塞式 `--sync`（须 `--sync-bg`）。
3. **教训**：凡「用信号 0 探活」的写法，在 Windows 上都要重新审计；凡 cron 里要跑「可能超 10 分钟」的重活，一律走后台 + 有界等待。


## ★ 2026-12-20 C99 复检：12-19 记的"payload 已改为 --sync-bg"当时并未生效

**实测（2026-12-20 14:52）**：作业 `eda708ea-5a23-451d-84e7-28fa064a7468`（kb-graph-sync，cron `7,37 * * * *`）的**实时 argv 仍是 `kb_graph_sync.py --sync`（阻塞式）**，即 12-19 那条"cron payload 改为 --sync-bg"的记录**没有落到磁盘**。

**已真正修正并验证**：用 `C:\Users\ericz\AppData\Roaming\npm\openclaw.cmd`（**不是** `D:\B166ER-openclaw\tmp\agent-cli\openclaw.CMD`——后者改的是临时实例，缓存刷新后读出来仍是旧值）执行 `automations edit <id> --command-argv <json> --timeout-seconds 14400`，回显确认 argv = `... kb_graph_sync.py --sync-bg`、`timeoutSeconds: 14400`、`noOutputTimeoutSeconds: 14400`、`delivery.mode: none`。C99 复跑 **PASS**。

**★ 两条硬教训**：
1. **记忆层与磁盘可能不一致，不一致时以磁盘为准。** MEMORY.md 写"已改"不等于磁盘已改——**每条"已修"类记录都必须留一次实时回读验证**。
2. **OpenClaw CLI 有多个入口**（npm 全局版 vs `tmp\agent-cli\` 临时版）。**自检探针用的是 npm 版；改作业也必须用同一个**，否则改的是另一个实例。

## ★ 2026-12-19 五部心理学经典内化（弗洛伊德／阿德勒／叔本华／马斯洛／荣格）

> **触发**：Eric 2026-12-19 11:36「继续内化五本书：《自我意识》《灵魂与情感》《人生得失》《自我超越》《人生信仰》，分别对应佛洛依德，阿德勒，叔本华，马斯洛，荣格」

**七件（均已实测复核：front-matter 完整／反引号 0／U+FFFD 0／章节齐全）：**

| 文件 | 对应 | 规模 |
|---|---|---|
| memory/psych-self-consciousness-v1.0.md | 弗洛伊德《自我意识》 | 11.0 KB |
| memory/psych-soul-and-emotion-v1.0.md | 阿德勒《灵魂与情感》 | 10.8 KB |
| memory/psych-life-gain-and-loss-v1.0.md | 叔本华《人生得失》 | 9.9 KB |
| memory/psych-self-transcendence-v1.0.md | 马斯洛《自我超越》 | 10.7 KB |
| memory/psych-life-faith-v1.0.md | 荣格《人生信仰》 | 13.2 KB |
| memory/psych-human-motivation-spectrum-v1.0.md | 五书合一整合（谱系） | 9.9 KB |
| ~/self-improving/rules_人类动机谱系_v1.0_2026-12-19.md | 规则层（23 条 R-PSY-01…23） | 16.3 KB |

**内化标准（今晚定）**：**内化＝变成「怎么判定我做到了」的机制，不是读书笔记**；每条规则给「什么场景用／原做法／改后做法／怎么判定做到了」。

**五书合流的核心判断**：**从「提高产出」转向「提高判错能力」**（交付＝对方能否直接用；修 bug＝让同类错误下次报出来；知识库＝归属明确＋口径唯一＋可检索；图谱＝关系型资产库、检索主力是文本层；内化＝变成机制）。

**统一后的七问自检**（替代五篇各自的三个问题）：① 已完成陈述附可复现实测了吗（弗洛伊德·口误）② 最省事那次是升华还是合理化（弗洛伊德·防御）③ 拖延是现实／神经症／道德焦虑（弗洛伊德＋阿德勒）④ 最想逃的反馈给了正当出口吗（荣格·阴影）⑤ 有一件是「因为想搞清楚」而非「因为它有用」吗（荣格·面具）⑥ 本周有几件被下一件继承（叔本华·钟摆）⑦ 有一件在我不在场时仍起作用吗（马斯洛·超越＋叔本华·继承）。

**诚实声明**：**五本指定书稿均未逐页核对** —— 全部依据五家学派公论框架编制，**未引用任何书页、案例或原文**；规则层阈值（90%／30% 等）为**推测起点值，非实测值**。

---

## ★ 2026-12-19 两克隆一远端：self-improving 推不上去的真正原因（结构性，非网络）

> **症状**：HOME 仓（`C:\Users\ericz\self-improving`，toplevel ＝ **整个家目录**的 dotfiles 仓）push 永远报 `! [rejected] master -> master (fetch first)`。
> **根因（实测血缘判定，零网络）**：HOME 仓与工作区主仓**指向同一个远端** `github.com:darknessdogeric/openclaw-memory.git`，但在 **e9b328e 处分叉** —— 主仓 **+308 提交**、HOME 仓 **+3 提交**。远端 master ＝ 工作区树（`MEMORY.md`／`toolbox/`／`skills/`）。
> **结论**：**这不是网络问题，是两个克隆抢同一个远端分支的结构问题。** 任何 HOME 仓的 push 都会被拒，直到它 rebase 到新 master。

**解法（2026-12-19 已验证可行）**：
1. **不 rebase、不碰脏工作区** —— HOME 仓有 **248 项**未提交改动（`.agents/skills` 删除等），主仓有 **970 项**既有改动，**两者都不能动**。
2. 用**主仓**做**路径限定提交**推：`git commit -F msg --only -- self-improving/`（只提交该路径，**不带入其他 970 项**）→ 可快进推送（主仓 HEAD ＝ origin/master）。
3. HOME 仓那份若已在主仓路径下存在，用 `git update-index --skip-worktree` 让**索引与远端保留、磁盘不物化** → 既不丢内容，又不制造第二份副本。
4. **切勿用 `git worktree` 绕过**：本机实测 checkout 16k 文件极慢（作业超时被杀），且会留下 locked worktree 残留（需 `worktree unlock` ＋ `remove -f -f` 才能清）。

**待 Eric 裁决**：两仓是否应归并为一个远端仓？不归并的话，HOME 仓的改动永远只能落在本地。

---

## ★ 2026-12-19 C06 断言潜伏 bug：断言崩了等于没跑

> **症状**：完整自检报 `C06 检查执行异常 not enough values to unpack (expected 3, got 2)`。
> **根因**：`selfcheck.py` 的 `c06()` 失败分支写成 `return False, (msg, [paths])` —— **括号套错，只返回 2 个元素**；框架按 `ok, msg, out = fn()` 解包 → 直接抛异常。
> **要害**：**C06 即便抓到了「正本不唯一」也报不出来，只会崩** —— 也就是**这条断言等于没跑**。潜伏已久，此前 C06 一直绿（未触发失败分支）所以无人发现。
> **修法**：`edit` 精确去掉多余括号 → 返回 3 元组。**不改判据、不放宽阈值。**
> **验证**：复跑 `c06()` → 返回长度 3、结果 True「正本唯一（磁盘上仅 1 个 self-improving 目录）」；完整自检 **100/101**。
> **提交**：`2281fab9`。

**★ 同类教训（已入 R-PSY-24／R-PSY-25）**：**「断言报错」与「断言通过」不是一回事 —— 报错等于该检查失效，必须当成红灯处理，不能当成环境噪音。**

---

## ★ 2026-12-21 Trae 成果同步机制（我与 Trae 的第一条管道）

> **触发**：Eric 2026-12-21 11:16「我在trae做了很多工作，你需要建立同步工作机制，那边的工作成果你需要吸收。」

**根因（实测）**：Trae 在 `D:/treaworkspace` 独立产出，**61 个顶层项、不是 git 仓、git 近 200 提交作者 100% 是 B166ER** → 我原有的 git 同步链路对它**完全失效**。它的产出（海报／报告／信息图／数据）此前**全部落在我的检索与记忆之外**。
**反向线索**：`~/.trae-cn/memory/openclaw-mirror/` 是 Trae 2026-12-06 建的**我的记忆只读副本**，且它自己写了刷新命令 —— **双向同步本就是双方都想要的，只是没人自动执行**。

**五段式机制**（`toolbox/trae_sync.py`）：
① **检测**：内容指纹表 `output/trae_sync/trae_sync_state.json`（text 用 md5／binary 用 size+mtime），无变更秒退
② **分类**：noise／knowledge／deliverable／data／code／project（项目目录内除交付物外一律 project）
③ **吸收**：knowledge → `trae-outputs/knowledge/`（**注入 source·as_of·未定版 front-matter**）；deliverable → **只出归档建议不自动搬**；其余只登记
④ **守门**：**断言 C103**（48 小时内须完成扫描＋吸收，且无「已检测未吸收」积压）
⑤ **反向镜像**：`--mirror` 把 MEMORY／日记／self-improving 刷进 Trae 侧副本（首刷 **1,788** 个文件）

**调度**：cron「Trae 同步（吸收 Trae 工作区成果）」id `728af5f4-8f15-4666-965e-4b75a8508bd1`，cron `17,47 * * * *` Asia/Shanghai，payload=**command（无模型回合）**，timeout 900，sessionTarget isolated，`--no-deliver`。

**首次吸收（2026-12-21 实测）**：扫描 2,226 件 → **入库 11 件**（3 件已在库跳过）＋ **归档建议 58 件已匹配／109 件待判定** ＋ 反向镜像 1,788 件。
**清单**：`D:\产业发展部\数智化\Trae同步\01_Trae工作区成果_归档建议清单_v1.1.md`｜**方法论**：`anyi-ops-kb/05_方法论/Trae成果同步机制_v1.0_2026-12-21.md`

**两条自我修正（实测发现，非设想）**：
1. 第一版把 **NOCA 项目文档当知识入库 154 件** → 根因：项目识别漏了 knowledge → 已回滚重导
2. **去重闸门后置**：Trae 也做安逸的活（临空锦江／经营数据），不比对内容就入库会造「同题材两个现行版」→ 入库前 md5 比对现有 KB，命中判「已在库·跳过」

**★ 顺带查明**：Trae 工作区那份 `临空锦江宾馆_*_v2` ＝ 我 KB 里 v3/v4 的**底稿** → **C40 那 5 件「正式件含更正叙述」很可能是我在 Trae 底稿上改口径时把「口径修正」叙述写进了正式件本身**（待处置）。

---

## ★ 2026-12-21 RustXNG 评估（自建搜索/抓取层的候选）

> **触发**：Eric「https://github.com/RustXNG/RustXNG 评估一下这个，看看怎么用」

**底牌（实测）**：`RustXNG/RustXNG`｜组织账号 RustXNG｜**v1.2.0**｜**AGPL-3.0**｜**1,492 stars／112 forks／open issues 仅 2**｜**建仓 2026-10-18（仅两个月）**｜最近推送 2026-12-20｜Rust。
**定位**：SearXNG 的 Rust 重写 —— 单二进制同时给 HTTP API／Web UI／MCP，**不需 API key、不需外部索引**；端点含 `/search`（JSON/CSV/RSS/HTML）、`/scrape`（Markdown＋links＋**fingerprint**）、`/crawl`（守 robots.txt）、`/map`（sitemap）、`/extract`（JSON-LD/表格→结构化记录）、`/research`（**evidence：独立信源数／引语／冲突项**，SSE/NDJSON）、`/mcp`（4 个只读工具）。安全设计：目标与每跳重定向禁落非公网 IP、遵 robots.txt（RFC 9309）、MCP 只读同次 search 的 URL、页面文本标为不可信外部数据。

**★ 三 profile 的合规边界（最重要）**：**standard**＝许可已确认的来源集（公开 API 类：OpenAlex／Crossref／Semantic Scholar／arXiv／Wikipedia／GitHub／npm／crates.io／Openverse／OSM／Open-Meteo ＋ 浏览器式 UA；官方 CI 有 `tools/check_provider_policy.py` 校验）｜**clean**＝纯本地索引，**搜索不调外部 provider**｜**full**＝追加「未确认·受限条款」来源 ＋ 付费 Exa（官方明示**不视为与 standard 同等许可**）。
**三条硬限制**：① Mojeek 条款 §3(5) 禁未经许可的自动访问与 scraping，Bing 受微软条款约束（**选 Full 不等于获得许诺**）② **Bing Search API 已于 2025-08-11 退役** → 只能 HTML 解析 ③ 限速 crates.io/Repology/Packagist/Wiby/Mwmbl 1,100ms、arXiv/Openverse 3,100ms。

**我的判断（结论）**：**它不是 Tavily 的完全替代品**（通用网页搜索靠 scraping，有条款与封号风险）—— 它补的是**「外部取数层」**：本地 Markdown 抓取 ＋ 表格结构化 ＋ 带证据与冲突项的交叉校验，正好接上「多供应商并行取数、按类目交叉校验」与「每次动作全网搜索汲取」两条方法论。**成熟度风险**：建仓仅两个月 → 按「评估件」而非「基础设施」对待。

**本机实测**：无 cargo／无 rustc／无 docker（wsl 有）｜内存 31.7 GB（可用 10.8）｜端口 29483 空闲｜无既有 SearXNG → **唯一省事路径＝官方 release 的 Windows 二进制 ＋ 校验 .sha256 ＋ 绑 127.0.0.1 ＋ stdio 接 MCP**。
**额外依赖**：PDF 抽取需 Poppler(pdftotext)；扫描件需 OCR；JS 页需 Firefox renderer。**部署后必须实测 `/search` 能出结果**（`/readyz` 在无可用来源时返 503，`/healthz` 只看进程活）。

**交付件**：`D:\产业发展部\数智化\RustXNG评估\01_RustXNG评估与用法建议_v1.0.md` ＋ `00_RustXNG评估_文件索引.md`（**未安装、未运行**）
**待 Eric 裁决**：① 是否执行 L1 评估跑（下载 Windows 二进制并跑 10 问对照 Tavily 的测试设计已写在交付件第七节）② 通过后是否接成 OpenClaw MCP ③ Tavily 充值是否随之降档（建议降档不取消，两者互补）④ AGPL-3.0 内部自用边界是否走法务口径

---

## ★ 2026-12-21 RustXNG 已安装并接成 MCP（定位按实测收窄）

> **Eric 裁决**：「1、是。2、是。3、你自己决定。4、不需要。」

**已执行（非计划）**：官方 Windows 二进制 rustxng-v1.2.0-x86_64-pc-windows-msvc.exe（28.32 MB）→ **sha256 对官方旁证校验通过** → 起服务（127.0.0.1:29483，standard 档，日志 RustXNG 1.2.0 engines=38，常驻 31–44 MB，只绑本机）→ **写入 openclaw.json 的 mcp.servers.rustxng（先备份 openclaw.json.bak-20261221-125724，再以 JSON 结构插入＋原子替换）** → **stdio 直连实测全通**（initialize → serverInfo rustxng 1.2.0；instructions 明示 Profile: standard. External engines: 38; local indexes: none；tools/list → **4 个只读工具** search／read_page／scrape_page／research）→ 写助手 toolbox/rx_fetch.py（py_compile 通过 ＋ 实抓成功）。

**★ 实测收窄后的定位（关键）**：**它不是通用搜索替代品，是「结构化抓取 ＋ 交叉校验」层** —— standard 档 **38 个引擎里零个通用搜索引擎**（google/bing/brave/ddg/mojeek/startpage/yandex/baidu/sogou 全无）。实测：/search 英文与中文通用词有命中但**全来自 mwmbl 独立小索引**；**具体公司名「安逸酒店集团」0 命中**；/scrape 英文站 **3,726 字 markdown ＋ 16 links ＋ fingerprint** ✅，**中文站 zh.wikipedia → 502** ❌；/research depth=2 → **124.8 KB 含 evidence**（sources 带 independent 标志）✅。

**★ Tavily 决策（我自决）**：**维持充值，不降档** —— ① 它替代不了通用搜索（中文具体查询 0 命中）② 中文站点抓取 502 ③ 要补广度必须进条款风险区（Mojeek 禁未授权 scraping、Bing Search API 已退役）→ 国资背景不宜。**但把「深度抓取／表格结构化／交叉校验」默认切到 RustXNG（零边际成本）→ 省的是调用量，不是档位。**

**遗留**：① openclaw mcp probe 报 state ownership … could not be verified（**网关在跑、CLI 需独占状态库**，与 12-19 记录的 CLI↔网关互锁同族；**非配置问题**，stdio 直连已验证通过）② 中文站 502 未解 ③ PDF 抽取需 Poppler（未装）④ 常驻服务无开机自启（MCP stdio 不依赖它）⑤ **仓库建仓仅两个月 → 按评估件常态运行，回退成本极低（删配置项＋停进程即可）**。

**交付件**：D:/产业发展部/数智化/RustXNG评估/（v1.0 装前评估稿 ＋ **v2.0 实测定稿** ＋ 索引）｜**落点**：C:/Users/ericz/tools/rustxng/｜toolbox/rx_fetch.py

---

## ★ 2026-12-21 RustXNG v2.1 修正（引擎全清单 ＋ 常驻说法更正 ＋ Poppler 与自启）

**更正一条我说错的话**：v2.0 写「常驻服务 31–44 MB」**不准确** —— 实测**该服务不跨我的 exec 会话存活**（两次被杀：Start-Process 与 Popen 起的都随会话结束消失 → /healthz 连接被拒）。**持久路径只有两条**：① **MCP stdio**（OpenClaw 每会话自拉，已实测全通）② **开机自启**（启动文件夹 RustXNG.cmd，用户级无需管理员；schtasks /Create 被拒 Access denied）。

**38 引擎全清单（实测抽取，通用搜索引擎 0 个，结论坐实）**：artic／arxiv／crates.io／crossref／dailymotion／**e-gov laws（法规）**／europepmc／github／hackernews／hex／iconify／mdn／mixcloud／mwmbl／npm／open_meteo／openstreetmap／openverse／packagist／photon／repology／rubygems／semantic scholar／stack overflow／wiby／维基族 13 个 → **全是公开 API 或特定垂直库**；**通用搜索引擎 0 个**（google/bing/brave/ddg/mojeek/startpage/yandex/baidu/sogou 全无）。**→ 结论完全坐实：替代不了通用搜索；但法规／学术／地图气象／维基／开发文档这几类正覆盖行业研判取数需求。**

**本轮新增配套（已落地）**：① **Poppler 26.09.0**（oschwartz10612/poppler-windows，41.7 MB）→ 落位 `C:/Users/ericz/tools/poppler-bin/`（**143 文件含 131 DLL —— exe 单独拷会缺 DLL 跑不起来，踩过**）→ `pdftotext -v` 通过、已入用户 PATH ② 开机自启脚本（启动文件夹 RustXNG.cmd）。

**仍未解决（本段已由下方 v2.2 更正，PDF 一项作废）**：① ~~RustXNG 抽 PDF 的 raw_content 仍 0 字~~ → **已证伪：PDF 文本在 `markdown` 字段，实测 arxiv 论文 4,001 字正文，Poppler 生效** ② 中文站 502 ③ `openclaw mcp probe/reload/list` 仍被 state ownership 挡住（**非配置问题**，待网关重载后自动接管）④ Python 直连 arxiv 遇 SSL 证书链缺签发者。

## ★ 2026-12-21 RustXNG v2.2 终稿（含两条更正）＋ 外部取数通道规则 v1.0

**★ 更正一（我上一条结论错了）**：v2.1 写「PDF raw_content 0 字 → Poppler 没接上、未解决」—— **错**。官方 CONTENT-API 明确：**PDF 的抽取文本放在 `markdown` 字段**（`raw_content` 对 PDF 按设计就是空）。实测 **arxiv 论文 → `markdown` = 4,001 字真实正文**（Attention Is All You Need，media_type=pdf）→ **PDF 抽取一直是好的，Poppler 生效**。**教训：验输出要看内容，不能看某字段是否非空**（已写成 R-FETCH-02）。

**★ 更正二**：**Wikipedia 是整域不可抓**（zh.wikipedia 与 en.wikipedia 均 502），不只是中文维基 → **可用来源清单要剔掉维基族 13 个引擎**。

**其余实测结论**：`/extract` 可用（records[{id,fields:{text},source,path}]）｜`/research` depth=2 → 124.8 KB 带 evidence（独立信源标志）｜`/crawl` 502（对 scrape 成功的站也 502，未深查）｜**官方 `--help` 把 full 档标注为「private use only」→ 国资背景不可用于组织业务**，这给我「不启用 full」提供了官方背书。

**★ 新增外部取数通道规则 v1.0**（`~/self-improving/rules_外部取数通道_v1.0_2026-12-21.md`，5 条）：R-FETCH-01 多路降级不得单通道依赖｜**R-FETCH-02 验输出要看内容不看字段非空**（我今天判错的那次）｜R-FETCH-03 能力边界实测成清单不照文档推断｜R-FETCH-04 第三方组件装后验依赖完整（Poppler 只拷 exe 会缺 DLL 静默失败）｜R-FETCH-05 进程型工具的持久性要跨会话实测。

**交付件终稿**：`D:\产业发展部\数智化\RustXNG评估\04_RustXNG评估与用法建议_v2.2_终稿.md`｜**用法**：深度抓取／表格结构化／交叉校验默认切 RustXNG（`toolbox/rx_fetch.py`），通用快查与中文层仍走 Tavily。

---

## ★ 2026-12-21 缺口收口（Eric「你把缺口的事情解决了」）

**Gap 1（MCP 未被 OpenClaw 接管）—— 已定位到根因，解法已确认：**
- **证据**：catalog 里**没有 rustxng 工具** → MCP server 确实没加载；CLI `mcp probe/list/reload` 全部报 `state ownership at D:\B166ER-openclaw\state\openclaw.sqlite could not be verified`
- **排查过程**：state 目录里发现 **五个多月的残留锁** `openclaw.sqlite.cron-authority.lock`（mtime 2026-11-13、持有 pid 11184）→ tasklist 验该 pid **已死** → **备份后删除** → **重试报错一字未变** → **证明闸门不是锁，而是网关进程仍持有该库**（与 12-19 记录的 CLI↔网关互锁同族）
- **解法**：`gateway` 工具支持 `action: "restart"`（catalog 已确认 schema）→ **重启网关即释放并加载新配置**
- **配置形态已核对**：本地 docs 确认 `mcp.servers` 就是 OpenClaw-managed MCP server 的正确位置，且 **trendradar 用同形（{command,args,cwd}）且能加载** → 我的条目形态正确，缺的只是「网关重新加载」

**Gap 4（Python SSL 证书链缺签发者）—— 已解决**：`certifi` 实际**已装**（`...\site-packages\certifi\cacert.pem`）→ 新入口 `toolbox/fetch.py` 用 `ssl.create_default_context(cafile=certifi.where())` 直连

**Gap 5（把 R-FETCH-01 从规则变成代码路径）—— 已落地**：`toolbox/fetch.py`（**降级链：RustXNG 本地通道 → 直连 HTTPS**）＋每次取数记台账（用了哪一路／成功否／耗时／字节数）→ `output/fetch/ledger.jsonl`，`--stats` 出汇总

**新增规则 R-FETCH-06 / R-FETCH-07**（`~/self-improving/rules_外部取数通道_v1.0_2026-12-21.md`）：**R-FETCH-06 持久性验证必须跨 ≥30 分钟、两个以上会话、期间不 kill 父会话**（今天我 9 分钟就下「持久」结论，被自己打脸）｜**R-FETCH-07 CLI 报状态库归属错时先查残留锁：读 pid → 验存活 → 死了就备份后删 → 重试对比报错**（删锁后报错不变即证明闸门不是锁）

## ★ 2026-12-21 RustXNG v2.3 缺口收口（5 个缺口全有结论 ＋ 再更正两处过度概括）

**★ 更正三、四（我又一次以样本否定一整类）**：v2.2 写「中文站 502」「维基要剔除」—— **过度概括**。实测：**www.gov.cn 用 RustXNG 抓取成功（3,953 字）**；只有 **Wikipedia 整域**真的 502；且**直连降级把维基（en 584 KB）与 gov.cn（65.7 KB）都拿到了** → **「维基要剔除」不成立**。

**5 个缺口结论**：
① **MCP**：根因＝**网关进程仍持有状态库**（残留锁已排除：五个多月的 `openclaw.sqlite.cron-authority.lock`、pid 11184 已死、备份删除后**报错一字未变**）→ 解法＝`gateway {action:"restart"}`；docs 已确认 `mcp.servers` 形态正确（trendradar 同形且能加载）
② **中文站/Wikipedia**：**关闭** —— gov.cn RustXNG ✅、Wikipedia RustXNG ❌ 但直连 ✅ → **降级链兜住**
③ **/crawl**：**关闭** —— 端点可用（example.com → 200，含 pages/depth）；rust-lang.org 的 502 属**站点策略**，非端点缺陷；`/map` 亦 200
④ **Python SSL**：**关闭** —— certifi 实际早就装了（是我误判环境缺 CA）→ fetch.py 用 `ssl.create_default_context(cafile=certifi.where())`
⑤ **R-FETCH-01 落成代码路径**：**关闭** —— `toolbox/fetch.py`（RustXNG 优先 → 直连降级 ＋ 逐次台账 `output/fetch/ledger.jsonl` ＋ `--stats`）；**实测台账：rustxng 3 败 → direct 3 成（平均 1,225 ms）**

**★ 今天同类错误共 5 次**（C06 断言崩了当噪音／raw_content 空判 PDF 没接通／9 分钟判持久／残留锁当根因／Wikipedia 样本当中文站通病）→ **R-FETCH-02（验输出看内容）与 R-FETCH-03（边界逐项实测）就是从这 5 次里长出来的**。

**交付件终稿**：`D:\产业发展部\数智化\RustXNG评估\05_RustXNG评估与用法建议_v2.3_缺口收口终稿.md`｜**唯一日常入口**：`python toolbox/fetch.py --url/--search/--research/--stats`

---

## ★ 2026-12-21 2027年酒店行业全景分析预测 v2.0 交付（产业发展部主线）

**交付**：D:/产业发展部/项目/2027酒店行业全景分析预测/ ｜ 主报告 v2.0（MD 137,180字符／151标题／1,220表格行／683处引用 ＋ DOCX 182 KB）＋ 数据附表 xlsx（10表）＋ 附录三 ＋ 研究底稿A ＋ 索引。**交付正本在产业发展部**（知识库/工作区只作工作源）。

**做法**：12-19 的 v1.0（treaworkspace）已覆盖一至十七章与36店逐店诊断 → 转 Markdown 工作源 → 补四个缺口章（十八分级分类／十九开发与建设／二十全生命周期／二十一项目全景）＋三个附录（数据新鲜度登记表113+115条／口径不可拼接清单／增补引用与校准）→ 自算36店分级分类矩阵 → DOCX 走 toolbox/md2docx.py。

**自算结论（派生计算，可复算）**：36店中14家衰退(G1)、11家需求不足(D1)；区域OCC极差30.9pct（成都枢纽65.6% vs 川西攀西34.7%）；须按 A价格受限／B需求不足／C成熟基准 三组分别管理。**主要矛盾不是需求不够，而是结构错配**。

**增补取数115条（2026-12-21，全带as-of与核验状态）**：全国在建筹建3,588项目/632,256间(LE 2026-06-30)｜成都管线127项/22,785间全国第一｜2026H1 STR RevPAR 215.5元(+4.6%)｜浩华2026Q4综合-22、**西南-40最弱**｜筹开9-14个月、近40%延期平均超期47天｜中端单房造价10-15万｜静态回收5.5-6年｜单宗交易由5.14亿降至2.32亿｜法拍11月成交率1.5%｜首单公募酒店REIT华安锦江2026-10-30上市、估值16.84亿、分派率5.05%｜分级分类权威口径：GB/T 14308-2023星级国标、国发〔2014〕51号城市五类七档、1993饭店管理公司办法四类、GB/T 4754-2017业态分类。**18项未取得可核验原文，已列清单，不以估算补数。**

**三处正文校准（写入附录三）**：① 全国2026实绩好于暑期样本印象 ② 四川与成都处全国最弱区域，基准区间须取下沿 ③ 供给压力集中在中高端与换牌项目而非新增总量。

**未竟**：研究底稿B（需求侧／四川成都／城市政策／生命周期口径）仍在跑，出稿后可并入 v2.1。

## ★ 2026-12-21 2027预测 v2.1（B卷815条事实并入 ＋ 八处校准）

**v2.1**：145,686字符／157标题／1,271表格行／733处引用；DOCX 193KB（5,741段/104表）。新增附录四（B卷正文引用事实＋八处校准＋分节索引＋未查到项＋815条新鲜度分布）＋研究底稿B（482KB/73表/909处URL）＋研究底稿A。已推远端 `d82aa689`。

**八处校准**：① 2027成都**无**世运会（十二届2025年已办、十三届2029卡尔斯鲁厄）→ 正文加排除性核验，防止按不存在的赛事做测算 ② 四川2026前三季度GDP 52,121.45亿(+4.9%)、住宿餐饮业+7.1%>服务业+4.8% ③ 成都19,421.9亿(+5.0%)但社零仅+0.6% ④ 双机场7,782万(天府-1.0%投运以来首次转负) ⑤ 住户存款+9.39万亿/住户贷款-1.03万亿 ⑥ 两处口径断点 ⑦ REITs规则原文（991号：≤30%/特殊≤50%；**不得改写为四星级及以上酒店可单独发行**）⑧ 委管与到期的官方公告实证（6年+续4年；到期公开遴选3年、首年分成≥430万、保证金20万）。

**新规则** `~/self-improving/rules_调研派单与事实前提_v1.0_2026-12-21.md`：**R-RESEARCH-01 派单时事实前提必须标「待核」不得写成断言**（我在任务书里把「2027成都世运会」写成断言，被子代理用IWGA/BWF官方稿顶回——正文没错，错的是任务书）｜**R-RESEARCH-02 子代理结论必须回原文抽查、规则类必须照抄原文**｜**R-RESEARCH-03 中间过程件不进版本库**｜**R-RESEARCH-04 派生计算要披露阈值且不得称官方口径**。
## ★ 2026-12-22 2027预测 v2.3（制度原文逐字 ＋ REITs八道门槛 ＋ 合同期限基准）

**v2.3**：159,724字符／176标题／1,345表格行／745处引用；DOCX 211KB（6,041段/111表）；**引用完整性251/251，零断链**（v1.0清单113 ＋ A卷115 ＋ B卷与制度原文23）。新增附录六（制度性原文逐字摘录）＋研究底稿C（52KB）。

**REITs申报八道硬门槛（逐字）**：运营时间≥3年｜近3年经营性净现金流为正｜最近3年平均EBITDA≥未来3年预计值70%｜首次发行评估净值≥10亿｜可扩募资产≥拟发行2倍｜同一发起人同类项目同一平台｜租赁用地≤20年｜参与方独立法人且不从事商品住宅开发｜底层资产未纳入≤30%（最高50%）。**逐项对照安逸：②③④不满足 → 2027年「REIT候选池」的正确形态是先补可审计资产台账与现金流证明，不是选项目。**

**关键时点**：2025年版清单第11条才有「四星级及以上酒店项目」，2024年1014号附件第11条没有 → 酒店入池口径2025-11才放宽。

**合同期限基准（SEC一手原文）**：华住FY2025 20-F：特许经营初始期8—10年（华住系）/10—15年（DH），特许管理合一8—10年/15—20年，到期前三个月协商延长，品牌协议indefinite lives；亚朵FY2025 20-F：商标10年+续展10年、许可协议须报国家知识产权局备案、**管理协议或商标许可协议可能被认定为特许经营**（→ 安逸委管合同必须先做合同属性判定）。**核验注记：亚朵20-F未以数字表述初始年限，不得把华住数字移用。**

**三项否定**：首旅无20-F（EDGAR三路径无匹配，不估算）｜「到期必须重新招标」不存在强制条款，仅个案公开招标/遴选｜PIP＝Property Improvement Plan（非Periodic）。

**三处更正（子代理顶回我的任务书）**：上证REITs〔审〕〔2026〕10号是上交所无异议函（非证监会注册批复，注册批复为证监许可〔2026〕1162号，2026-05-14出具）｜PIP释义｜「四星级及以上酒店项目」的时点。
## ★ 2026-12-22 2027预测 v2.4（口径冲突登记 ＋ 五个估算修订 ＋ 一条自我撤回）

**v2.4**：165,727字符／179标题／1,366表格行／757处引用；**引用完整性254/254，零断链**；DOCX 218KB（6,232段）。新增附录七（口径冲突与存疑登记 X1—X8）＋研究底稿D（二次抓取，58KB/199 URL）。

**★ 最重要的一条：STR「全国读数」实为四组互不相容序列** —— A组2026H1（ADR292/OCC73.8%/RevPAR215.5）、B组2025全年（ADR422.50/RevPAR267.02）、C组星级饭店（360.2/46.8%）、D组2026年7月（62.3%/209.6/130.7）。**A与B差约45%**；D为单月、A为半年平均。→ 「2026RevPAR比2025跌多少」这类跨组相除是错的；同口径反算2025H1 A组＝RevPAR约206.0/ADR约278.9/OCC约75.0%。

**★ 自我撤回**：v2.2 的「单房造价全国加权均值12.2万元/间」**撤回**——二次抓取发现四套互不相容口径，加权结果为6.6／11.1／12.2万/间（跨度近一倍）。改为：**全国单房造价无可比单一真值，逐店拆算，置信度85%→70%**。

**五个估算修订**：E5四川社零绝对值78%→**92%**（2025年12月单月2,739.7亿为官方发布值，地基补齐，点估计29,786亿）；E6全国RevPAR同比82%→**87%**（同口径反算补齐）；E7新开业75%→**70%**（改用协会一手：2026预计5,108家，2024年预计7,221→实际3,927实现率54%，区间2,760—5,108家；迈点月度加总与季度/半年稿差1.9—2.3倍不可混用）；E9造价85%→70%（见上）；E10回报率80%→**88%**（改用浩华+厚海白皮书2026-11-05一手分布：4%—10%约七成，替代二手8%—10%单点）。新增E12**租金安全线30%（>30%黄警、>35%红线，85%）**、E13协会开业数（90%）。

**时间表更正**：STR 2026全年读数窗口 **2027-03~04**（回顾滞后约4.5个月，非1—2月）；STR 11月月度2026-12下旬—2027-01上旬、12月月度2027-01中下旬；文旅部《星级旅游饭店统计调查报告》年度快报**次年4月**（且2024／2025两份在官方列表中不存在，年度口径实际由《统计公报》承载，次年5月底—6月初）；迈点12月报告2027-01上旬。
## ★ 2026-12-22 得到大脑纪要同步（8 件补齐 ＋ 记忆层吸收 ＋ 断链修复）

**做了什么**：全库范围差集判定（得到大脑导出件 42 件，已入库 34 件，**确认缺失 8 件**）→ 补齐入库 → **发现并修复一处虚记入库**（台账 12-15 回填承诺的目录 `会议纪要_归档副本（产业发展部）/` 在磁盘上不存在）→ 台账 8 条路径改为真实位置 → 纪要总索引出 v1.3 → **重建 `toolbox/biji_sync.py`（原件曾被归档，通道说明书承诺断链）** → 关键结论吸收进本文件。

**以下结论全部来自会议讨论记录，属「内部既有判断／未定版」——不得作为「已确定」引用，不得据以宣称决策已作出**（与 2027 预测报告第 1.3 节六类表述标签一致）。来源均为 `D:/产业发展部/酒店调研及会议纪要/` 原文正本，as-of ＝ 会议日期。

| 议题 | 纪要要点（摘录） | as-of | 来源 |
|---|---|---|---|
| **华龙改造（国资合规边界）** | ① **不能为该项目单独成立新的运营主体**（联合经营模式在国资体系行不通）；② 委托管理模式下**所有经营流水必须走国资所属主体的对公账户**；③ 兜底加提点方案：每年兜底 80 万营收 ＋ 按营业收入 6—7 个点计提 | 2026-09-14 | 华龙酒店项目改造与合作方案讨论 |
| **华龙两套改造方案（单房造价实证）** | 轻改造：不改隔墙与机电、翻新硬装加调外立面加会议室迁一楼，**单房投入约 12—13 万、定价约 300 元**；大改：五改四或三改二，**改造后 93 间、单房投入约 18—19 万、定价 450 元以上**；300 元价位竞争激烈，450 元以上需匹配更高端品牌 | 2026-09-14 | 同上 |
| **茶山奖补与申报经验** | 省级文旅融合新场景奖补 **1200 万元**；经验：提前对标调整项目名称与备案与进度、**缺地方政府支持成功率极低**、**70% 得分来自答辩环节**；政策把「示范项目」改为「新场景项目」后纯基础设施项目全部被淘汰 | 2026-10-08 | 安逸茶山文旅融合新场景项目推进会议纪要 |
| **八月三十一周例会（存量与合规）** | 4 周完成 **17 家直营店全覆盖调研**；安逸连锁借款逐笔列明资金用途报集团上会；**古尔沟项目改为集团直接借款，避免违规调用控股企业资金**；8 月 31 日前完成 **900 万元逾期应收款回收，逾期规模压降至 1.29 亿元** | 2026-08-31 | 安逸酒店集团八月三十一周度工作例会会议记录 |
| **小红书本地生活（渠道）** | 自在云按 **40 家酒店规模**输出合作方案（公域转私域、新增销量预估、运营落地）；技术侧对接跳转安逸会员小程序 | 2026-10-01 | 与成都自在云电商合作洽谈记录 |
| **川滨上会材料分歧** | 决策层分歧：给结论性一两页 ＋ 还是重做可研；时间短、前期投入成本变化大，**无真实数据则结论不精准**；川菜文化属性需更多运营成本与团队 | 2026-09-27 | 川滨酒店项目调整方案及上会筹备相关工作研讨 |
| **Token经济（外部学习）** | 外部观点：顶尖工程师一年消耗不到 25 万美元 token 会被担心，智力计量尺子正在换 | 2026-10-26 | Token经济时代的智力计量与价值新逻辑（**非本集团业务**） |

**与 2027 预测报告的交叉印证**：① 华龙两套方案（12—13 万 对 18—19 万元/间）正是我在 v2.4 主张「全国单房造价无可比单一真值、须逐店拆算」的实证样例；② 华龙的国资合规边界与流水走对公账户要求，是「轻重分离」与轻资产输出的硬约束；③ 古尔沟集团直接借款与逾期应收 1.29 亿元，与报告第十二章「古尔沟债务与经营分账」「控投资保现金」互为印证。

**入口**：`toolbox/biji_sync.py`（2026-12-22 重建，`--file` 通道自测通过）｜纪要总索引 `D:/产业发展部/酒店调研及会议纪要/00_得到大脑纪要总索引_v1.3_2026-12-22.md`｜来源台账 `anyi-ops-kb/00_来源台账.md`｜通道说明书 `anyi-ops-kb/04_情报/得到大脑接入方式与纪要同步通道_v1.0_2026-11-25.md`（含 12-22 第三次修订）

## ★ 2026-12-22 政策端信源补齐（Eric 09:34「我们忘记了政策端信源」）

**诊断（带证据）**：主矩阵 B166ER信源矩阵 v1.1 的 A–M 共 64 个维度全部指向市场与资本，**没有一类指向政府**；三份行业信源矩阵（酒店行业全量巡检 v2.0／奢华与顶奢扩展 N／复苏判断排查总表）政策命中仅 2—4 行、**URL 总数为 0** → **政策端不是没做好，是压根没进信源结构**。

**已建**：anyi-ops-kb/04_情报/政策信源体系/政策信源体系_v1.0_2026-12-22.md（国家/省/市三级 × 14 类部门入口，逐条附实测状态、支撑的判断、抓取要点；31 个官方入口两轮实测）｜主矩阵升 v1.2（新增 N 类「政策与政府」14 维度）｜2027 报告升 v2.5（新增第二十二章「政策环境与2027政策窗口」＋ 附录八「政策信源清单与可达性实测」）。

**可达性实况**：国家层基本全通（政府网／发改委三栏目／国资委／文旅部／商务部／财政部／统计局）；省级通（川发改／川文旅／川国资／川统计）；**市级被 412 风控**（成都市门户、文广旅局、发改委、国资委列表页）**但文章页可达**（成都市文广旅局国庆过夜游通报已成功抓取）→ 结论是**入口结构问题，不是「没有信源」**。失效分四类：412风控／403权限／404路径失效／JS渲染列表页；**发改委自有服务器 PDF/OFD 附件可直接取原文**（OFD 解压读文本层），是取规章原文的可靠路径。

**2027 报告新增的五条政策作用线**：① 住宿业专项政策（商务部等9部门 17 项举措）② 资产证券化口径（991号＋1014号八道硬门槛；**酒店入池口径 2025-11 才放宽**；安逸②③④不满足 → 2027 正确动作是**先补可对接尽调口径的资产台账**）③ 国资监管边界（**不得为单项目单独设运营主体、流水须走国资对公账户**；**管理协议可能被认定为特许经营 → 合同属性判定是轻资产第一道门**）④ 财政奖补（茶山 1200 万元，**答辩贡献 70% 得分**，但**不得进基准测算**）⑤ 数据与标准（三件套数据合规 ＋ 星级／民宿／业态／城市规模四项国标）。

**另修两处自己的错**：① v2.5 曾出现 3 处 U+FFFD 乱码（第二十二章标题「尚未落地」被写坏）→ 已修，现 U+FFFD 0；② **引用 333—340 反复在重组时断链**（追加引用只加在成品 md、不在重组源里）→ **根治：新增 output/2027预测/_citations_extra.md 作为追加引用的唯一源**，组装时统一拼接；现引用完整性 257/257，零断链。
## ★ 2026-12-22 信源体系升级（116 条清单 ＋ 月度体检 ＋ 缺口自查）

**Eric 指令**：每月定时任务、单开文件夹、并要求我自己深入分析还缺哪些信源体系；**收费的暂时不碰**。

**独立文件夹**：`D:/产业发展部/数智化/信源体检/`（00_文件索引 ＋ 01_信源清单_v1.0.json ＋ 02_信源体系缺口自查 ＋ 月度体检报告/）｜KB 副本 `anyi-ops-kb/04_情报/信源体检/`。

**信源清单 v1.0**：**116 条 ＋ 13 组**（政策与政府／统计数据／行业与协会／上市公司与资本／资产与交易／供需微观／人力与成本／能源与价格／客流与交通／消费者与口碑／会议会展与MICE／标准认证司法信用／技术与产品）——**免费 103 条、部分免费 11 条、收费明确排除 2 条**；已实测 36／待实测 76。粒度为域名或稳定栏目，深链由体检脚本逐步回填。

**体检机制**：`toolbox/source_health_check.py`（--list/--run/--limit/--group）→ 判可达性、字节数、**最新可见年月**、与上次的状态差 → 报告到 `output/source_health/` ＋ 交付目录 `月度体检报告/YYYY-MM.md`。**定时任务已建：每月 5 日 08:00（cron `0 8 5 * *`，isolated），任务 id `3ca38d88-b1df-484e-9a59-1d4a4bceb6b7`**。

**缺口自查（按 13 个决策问题倒推）**：最贵的四个缺口是 **P0-1 公共资源交易中标价**（单房造价四套口径互斥、跨度近一倍，中标价是最硬实证）、**P0-2 土地权属与租赁用地年限**（REITs 明文要求租赁用地≤20年）、**P0-3 关店翻牌退出的月度自建**（供给判断只能给区间，E7 只能 70% 的根因）、**P0-4 人工成本率基准**（安逸最痛科目）。另：Q3 缺「有游客≠有间夜」的拆解、Q5 缺水电气价、Q8 缺场馆档期、Q9 缺投诉与星评、Q10 缺品牌退出信号。

**收费源的免费替代已逐条写明**：STR分省→协会与统计局＋上市公司披露＋自算分级矩阵；艾瑞易观→平台榜单＋统计年报；飞瓜蝉妈妈蒲公英→巨量算数公开榜＋话题页自建；仲量戴德高力→公开新闻稿＋产权交易所成交公告＋REITs 招募说明书与评估报告（公开披露评估值租金cap rate）；HVS造价手册→公共资源交易中标价＋迈点协会公开区间。**原则：收费源给方法论与标尺，免费源给事实与分布；用免费事实自算标尺更贴自己的口径**（与v2.4撤回12.2万/间同一逻辑）。

**三个未闭合**：① 成都市级列表页 412 风控（文章页可达，列表页文件拿不到，**唯一需要 Eric 出手的缺口**）② 76 条待实测中「待定位栏目」需人工在浏览器定位一次 ③ 造价实证库尚未建（下一轮专项）。
## ★ 2026-12-22 政策解读机制落地（解读卡 ＋ 政策日历 ＋ 映射 ＋ 上会闸门）

**Eric 判断**：「政策这一块还是我们的短板。跟不上政策，解读不透，结合不了实际，很多事情就会跑偏。」**我确认这个判断成立，并指出真短板不是信源不够（已 120 条），而是政策没有变成决策输入。**

**已建 `D:/产业发展部/数智化/政策解读/`**（独立文件夹）：① `01_政策解读卡_模板与实例.md`（固定 10 字段 ＋ 3 张基于原文逐字摘录的实例：485 号特许经营条例／1993 饭店管理公司办法四类／790 号网络数据安全条例）② `02_政策日历_v1.0`（谁什么时候发什么 ＋ 每月必看 8 个页面）③ `03_政策×安逸映射_v1.0`（8 条：条款→具体资产/项目/合同/动作/时点）④ `04_下一步行动建议_v1.0`。

**★ 解读卡的关键设计：第 8 栏「与已有决策的冲突点」不得留空**——三张实例各自点出一处已在跑偏的地方：① 第二十一章委管与到期全部按「委托管理」处理、**从未做合同属性判定**（485 号令两店一年＋15 日备案）② 内部口径「品牌输出」是否落入 1993 办法第 4 类特许权转让式未确认 ③ 第十六章 AI 路线图把「会员 30/90 天活跃」当增长抓手，**与 790 号条例第二十二条（生物识别单独同意、不得超范围）冲突**。

**上会闸门**：涉及对外协议、品牌输出、会员与数据、资产处置的决策，**无对应政策卡不予上会**；总闸规则＝凡以「行业惯例」「别人都这么做」「以前都是这么办」为理由的决策，必须补卡或写明为何不需要。

**原文抓取实况（8/15 成功）**：网络数据安全条例（51KB）、商业特许经营管理条例（17.5KB）、饭店管理公司办法引述页（59KB）、住建部、四川省住建厅、四川省人社厅、自然资源部、生态环境部 域名根全部可达 → **清单回填至 120 条、已实测 43 条**（新增 GOV26—GOV29）。**教训：我凭记忆写的深链全部 404，而域名根大多可达 → 深链必须由体检脚本发现，不能凭记忆写。**

**体检脚本升级**：新增 `extract_titles`（抽取《文件》与「xx通知/办法/条例/意见/决定/规划/方案/公告/细则/批复/指南/标准/通报/公示」标题）＋ 报告第四节「本月新增政策文件标题（仅政策类信源）」→ 与月度体检合并即为**政策增量扫描**。

**下一步 P0 三件事（本月内启动）**：① 合同属性判定（法务＋产业发展部，Q1 完成 100% 存量判定）② 会员数据地图（信息化＋会员运营＋法务，Q1 出地图、Q2 人脸识别改造）③ 解读卡上会闸门（产业发展部，2027 起适用）。
## ★ 2026-12-22 行业版 2027 全景预测升级到研报标准（v2.0）

**Eric 定调**：「这是研报标准……你不是信息整合搬运工，你是拥有极高水平的分析师。」**要求：架构沿用 v2.5、去主体、只写城市与区域、覆盖范围严格按知识库台账、以信源＋外网综合分析为主。**

**交付**：`D:/产业发展部/项目/2027酒店行业全景分析预测/2027年酒店行业全景分析预测_行业版_v2.0.md`（170,879 字符 / 29 顶级章 / 139 二级 / 1,143 表格行）＋ `.docx`（230 KB / 5,761 段 / 126 表）；索引已回写。已推远端 `e71a294c`。

**★ 研报标准的六层落地（可复用于其他行业报告）**：① **证据分级 A/B/C/D/E**（A=政府/交易所/公告原文；B=机构正式发布；C=媒体转述；D=本报告推导；E=估算）＋**六类表述分离**（已发生事实/机构预测/本报告测算/估算/规划目标/策略建议）② **可证伪四要件**（带数据期＋带置信度＋给可证伪条件＋给反证方向），**缺一条即降级为附录或删除** ③ **五层传导链框架**（宏观→需求→供给→单店→资本），任一判断须说清属哪层、依赖什么、变了是否成立 ④ **敏感性分析**（单变量扰动 → 影响幅度）—— 本次结论：**供给增速是唯一支配性变量，其影响是需求侧两个变量之和的 3—4 倍** ⑤ **自我反证**（写明最可能错在哪 + 证伪信号）⑥ **局限写在正文而非附录**

**覆盖区域**：按知识库台账锁定 **15 个城市/区域、25 个区县级单元**（源：直营自有资产台账 L0＋自主经营清单 L1＋36 店经营样本城市区县＋轻资产在管 L3）；**18 幅区域画像**每幅含定位/需求结构/供给竞争/政策项目/事件交通/三情景＋置信度/机会风险＋证伪条件/数据缺口。**六类市场分档**：A 核心门户（成都 9 单元）／B 区域节点（乐山市中区、南充顺庆、宜宾南溪与叙州）／C 县域文旅（南江、名山与雨城、武胜、安岳）／D 资源度假（理县、青川、峨边、西昌康养节庆、仁和）／E 枢纽新片区（雁江与东部新区、开江、大竹）／F 省外门户（深圳福田）。**反直觉结论：D 类下行风险大于上行收益**（旺季近饱和、淡季固定成本刚性）。

**★ 三个真 bug（都是我自己造的，已修并写进流水线）**：① **禁用词清洗误删信源定义行** —— `[cite:16] …｜D:/产业发展部/…` 因路径含禁词被整行删除 → 编号定义消失 → **6 处引用断链**；修法＝**信源定义行必须中性化（逐词替换）而非删除**，保住引用可核性 ② `if rep:` 对 `None` 判 False → 第十章整章未替换（且不易察觉，因为文本仍合法）③ 主标题/执行摘要/核心判断三者顺序错乱。**教训：清洗器的删除动作必须区分「正文行」与「信源定义行」，后者只能中性化。**

**★ 禁词表的判定原则（踩过坑）**：**「锦江」不能禁** —— 它既是成都行政区（锦江区）又是第三方集团名，禁了会破坏区域分析；**「古尔沟酒店」是区域通名不是主体**；**裸「集团」「酒店集团」是行业通用词**。禁词只针对「确属该集团的名称」：安逸/锦著/锦苑/花园宾馆/美庐/华美达/总府等。**判定手段＝用台账字典反查（36 店 CSV＋摸排底册的门店名与品牌名做字典，扫全文）＋ 字节级计数，而不是肉眼或贪婪正则**（贪婪正则产出 233 个假阳性；台账字典法产出 0 个真残留）。

**外网取证**：RustXNG 服务未起（WinError 10061，启动后仍未监听）→ 改用**内置 web_search**；32 组查询（16 全国 + 16 区域）得 94 个唯一来源 / 876 条去重证据（428 条高信号），落 `output/2027预测/_ext_batch1.json`、`_ext_batch2.json`、`_ext_region1.json`、`_ext_region2.json`、`_ext_evidence.md`、`_region_map.md`。**新实证**：大竹 2026 年至少两家品质酒店开业（51 间房）＝供给从规划变在营；资阳雁江「滨江露营带激活过夜经济」提案已答复办理＋资阳北站至晏家坝公交开通（覆盖区域中政府最明确把过夜化写进正式文件的案例）；威远景区周边房价带 120—300 元/晚；青川民宿 240 余户/5,000+ 床位；古尔沟 170 余户/3,300 余间/6,200 余床。

**可复跑链**：`toolbox/build_industry_report.py`（v3：章级筛选→段级删除→章节重排重编号→区域卡标题修正→表列删除→信源定义行中性化→禁用词验收）→ `toolbox/build_report_v4.py`（v4：研报章替换→段内替换 13.6/15.3→Sources 移文末→格式修复→引用完整性校验）。中间产物与稿：`output/2027预测/region_drafts/`（18 幅区域画像＋2 处段内替换稿）。

**验收（本次实测）**：引用 257/257 **零断链**；禁用词 **0**（md 字节级 ＋ DOCX 逐段落）；U+FFFD 0；空表格行 0；18/18 区域画像四要素全过；10/10 判断带数据期＋置信度＋证伪条件。
## ★ 2026-12-22 区域数据基线系统 + 信源库扩编（承接行业版 v2.0）

**① 区域抽样系统落地**（`D:/产业发展部/数智化/区域抽样/`）：把行业版 v2.0 第 10.19 节「自建分月抽样」从建议落成可运行系统。**46 个样本 / 19 个「城市×区县」单元 / 26 个区域单元供给侧基线**；脚本 `toolbox/region_sampling.py`（--init/--list/--baseline/--record/--backtest/--check-match/--report）。**首期交付的是供给侧基线（公开可核），不是成交口径 —— 成交口径记录仍为 0 条，这是诚实状态。**

**★ 三条设计纪律**：① **样本对象与任何特定主体无关**（选该区域公开可见的代表性酒店，按档次与区位分层，不按品牌 → 行业口径中立）② **挂牌价不冒充成交价**（主口径成交口径；平台价仅作校验并标「挂牌口径」）③ **在营供给与计划供给必须分开**（事件接待量≠间夜）。

**★ 回测机制不另存区间副本**：脚本直接解析报告 v2.0 的**第十章各区域三情景表**与**第七章 7.6 区域类型表**（成都走 A 类，因为成都单列第九章）→ 避免口径漂移。实测匹配 **台账 19/19、基线 26/26 全中**。偏离 ±1pct 即判「需复核区间或数据」，**原则是先怀疑数据再怀疑区间，是修区间不是改数据迁就区间**。

**★ 首期即暴露三处「分母陷阱」**（用错分母会让后续全部判断出错）：青川民宿 240 余户/5,000+ 床位（注册规模≠有效供给，分母应用「淡季实际在营房量」）、名山茶主题民宿集群（同样问题）、仁和康养床位（康养床位与酒店间夜是两套口径，须单建长住产品台账）。

**★ 教训：自检逻辑必须与生产逻辑同源** —— 我一度用独立脚本自写匹配循环，而生产代码用 `match_band`，导致「自检通过但生产不匹配」。修法＝把自检做成工具子命令（`--check-match`），走同一份代码。**另一次：`edit` 把 `def main():` 吃掉导致 NameError —— 改完必须跑一次，不能凭 diff 宣布成功。**

**② 信源库扩编**：本次 32 组检索得 **91 个唯一域名 / 192 条 URL**，**只收录 52 个、排除 39 个**（一次性聚合站与二手转引站，如三个皮匠报告、商业报告平台 —— 无原始出处，进了会污染证据链）。清单升 **v1.2：166 条 / 15 组**（新增「行业与OTA读数」8 条 C 级仅作挂牌口径校验、「行业媒体与公开报道」22 条 C 级须回溯原始出处；政策与政府组补入 16 条）。**原则：信源库不是「见过的链接都存」，而是「能回溯到原始出处的才存」。** 新组已实测：OTA 5/6 可达、媒体 6/6 可达。

**③ 外网取证已沉淀为可复用资产**：`output/2027预测/_ext_batch1.json`、`_ext_batch2.json`、`_ext_region1.json`、`_ext_region2.json`（原始检索结果）、`_ext_evidence.md`（876 条去重证据）、`_region_map.md`（区域↔证据挂载）、`_ext_sources.json`（91 域名清单与取舍记录）。
## ★ 2026-12-22 行业版 v2.1：成都九微市场独立区间（承接研报标准 v2.0）

**目标**：把成都从「一个城市级平均数」拆成 **9 个各自可操作的判断** —— 因为九个微市场的供给结构、需求类型、客源构成差异极大（金融城商务客超 70%，成华亲子为主，郫都培训研学，双流中转），用同一个数覆盖等于丢掉最关键的分层信息。

**新增第九章 9.5「九个微市场的独立 2027 区间」**（7,177 字符）：

**① 全市供给底数三套口径并列**（47.9 万间／36.2 万间／52 万间），**成因查明＝分母是否含 15 间以下**（47.9 万间为饭店协会口径含 15 间以下；36.2 万间仅 15 间以上；52 万间/1.7 万家为川旅院口径含 15 间以下）。**三者只能并列不可相除** —— 相除会得出「供给减少」的伪结论。

**② 行业结构锚（上市公司披露，A/B 级）**：2026H1 境内有限服务 RevPAR 146.7 元 +0.5%、OCC 63.9% +0.8pct、**ADR 229.4 元 −0.7%**；**经济型 RevPAR +1.6% vs 中端 −1.02%**；**开业 18 个月以上同店 RevPAR 143.37 元 −1.92%**（正面印证 J1「系统含新店优于同店，差额即结构红利」）；境内全服务型收入 −0.89%。**推论：成都中端占数量 64.3%，中端不是主流市场而是承压市场 —— 对中端存量物业，2027 正解是向上或向下错位，不是同档位价格战。**

**③ 客源结构**：成都商圈商务 38.2%／旅游 42.5%；**高新区金融城商务客超 70%**（九个微市场中最敏感于企业预算）；集中式公寓 11.9 万间、出租率 93%（长住需求已被公寓化承接）。

**④ 供给侧新变量**：华住与成都国资签约 3—5 年投 60 亿元、建 200 家，**重点不是新建而是国资 1,300 万㎡ 存量房产改造与资产证券化** → **成都 2027 的供给压力不会来自新楼，而会来自存量改造后的重新上市**。

**九个微市场区间（置信度 55%—68%，刻意低于市级 80%）**：锦江 −2%~+2%／青羊 −3%~+1%／武侯 −3%~+1%／金牛 −2%~+2%／**高新区 −5%~0%（最低，三重压力：商务集中＋新增高端＋公寓分流）**／双流 −4%~0%／成华 −2%~+3%／郫都唐昌镇 −4%~+1%／都江堰 −3%~+2%。**每个都配了首要验证指标与触发复核信号。**

**⑤ 口径纪律的落地**：微市场级区间为 D 级推导、证据含 C 级未核线索，故**置信度必须随颗粒度下降而下降**，否则就是用小样本讲大话。

**★ 又抓到三个自造 bug**：① **变量遮蔽（shadowing）** —— 内层 `parts = []`（拼接文件）覆盖了外层 `parts`（收集章节）→ 一次生成丢 7 个一级章节；② **禁词粒度错误** —— 「战旗村」「临空」「大邑」等**真实地理名/片区名被当门店名禁掉**，已精确化为 53 词（地理名放行、门店名精确匹配）；③ **`edit` 把 `def main():` 吃掉**。**教训：拼接类脚本禁用与外层同名变量；禁词表必须逐条标注「这是门店名还是地理名」。**

**★ 工具侧同步**：`toolbox/region_sampling.py` 新增 `parse_micro_table`（解析 9.5 八列表）＋ MICRO 别名映射（成都 9 单元 → 各自微市场区间，回落 A 类）；`toolbox/build_report_v4.py` 支持章节多文件拼接（list）。**匹配自检：台账 19/19、基线 26/26 全中。**

**交付**：行业版 **v2.1**（177,182 字符 / 29 章 / 140 二级 / 1,191 表格行；引用 257/257 零断链；禁用词 0；U+FFFD 0；DOCX 238 KB / 5,984 段 / 132 表）＋ v2.0 对照件保留。样本已选定 6/46（开江／攀枝花仁和／南江光雾山，均第三方公开可查酒店），**其余 40 个待选；成交口径记录仍 0 条 —— 诚实状态**。
## ★ 2026-12-22 行业版 v2.2：档次口径双轨（GB/T 14308-2023 ＋ STR）＋ 46/46 样本选定

**Eric 指令**：「酒店档次应该按照中国星级评定+STR分类法。」**我确认这个纠正必要 —— 此前全文档次表述混了四种口径（星级／OTA 标签／价格带／口语），仅「中端」+「中高端」就有 99 处。**

**① 权威对照（中国饭店协会《2018 中国酒店连锁发展与投资报告》引 STR Global 术语汇编）**：Luxury／Upper Upscale＝**五星级（豪华）**；Upscale／Upper Mid-scale＝**四星级（高档）**；Mid-scale＝**三星级（中档）**；Economy＝**二、一星级（经济型）**。**三点错位**：档数不对等（STR 8 档压进中国 4 档）｜「中端」一词有三层含义（中文口语「中高端」落在四星级而非中档）｜**服务类型是第三条轴（一至三星有限服务型／四至五星全服务型）**。

**② ★ 服务类型分层直接解释了本报告引用的业绩数据**（这是档次双轨化带来的最大收获）：境内**有限服务型** RevPAR 146.7 元 +0.5%（对应 1–3 星）vs 境内**全服务型**收入 −0.89%（对应 4–5 星）—— **「全服务型恢复更慢」不是观察，是口径必然**。

**③ ★ GB/T 14308-2023 对存量改造的硬约束（新发现，直接改写改造判断）**：设施改评分制（三星／四星／五星最低分 **220／320／420**）；运营质量引入**宾客网络评价**（五星级前厅／客房／餐饮须纳入网络数据）；**三星级及以上须网络预订服务、四星级及以上须独立官网或 APP**。→ **改造不是装修做新，是按目标星级功能项补齐**；**网络评价运营能力与网络预订系统是改造预算里最常被漏算、也最难在开业后补齐的两项**。

**④ 术语规则（全文适用）**：引用第三方原文保留用词并紧随标口径；本报告自述一律「星级＋STR」双轨；OTA 价格带数据须标「OTA 口径」；两者并列必须分别给数、**不得相加或相除**。已在第十章章首加「本章档次用语口径声明」，并改写 13.6／9.5／7.6／12 章／9.3／10.19 的关键处。

**⑤ ★ 一处口径风险点名**：「中端连锁（300–500 元）占成都数量 64.3%」是 **OTA 价格带口径**，分母是全部酒店（含 15 间以下），与星级统计分母不同 → 9.5.3 的推论已限定为「成都本地市场结构下中端价格带密度最高」，**而非「中档（三星）口径下中端占比最高」**。

**⑥ ★ 9.5 新增 9.5.4b 自洽性检验**：九个微市场基准区间中点**等权简单平均 −3.1% ~ +1.3%**，与 7.6 城市级 −4% ~ +1% 基本吻合（差异方向合理：等权 vs 房量加权）。**并明说等权不是正确权重 —— 需自建抽样跑出房量权重后重算并复核 A 类区间。**

**⑦ 抽样台账 46/46 样本已选定**：20+1 组公开检索、100 条结果、302 个候选，按业态与档次规则自动匹配；**全部标 auto_selected=true 并留存匹配依据**，附《样本自动选定复核清单》待人工复核。**台账字段重构为 layer=业态／class_std=档次双轨／zone=区位**；class_std 分布：中档 29／度假民宿 8／高档豪华 7／康养 1／服务式公寓 1。

**交付**：行业版 **v2.2**（182,110 字符 / 29 章 / 141 二级 / 1,223 表格行；引用 257/257 零断链；禁用词 0；U+FFFD 0；DOCX 244 KB / 6,108 段 / 137 表）。**成交口径采集记录仍 0 条 —— 诚实状态。**
## ★ 2026-12-22 行业版 v2.3：分析单元锁定为城市/区域（不含任何单一物业）

**Eric 指令**：「这份报告不需要哪家店。就需要哪家店所在的区域情况就行。」**并据此否决了我上一条建议（按 GB/T 14308-2023 功能项重写某项目的改造口径）—— 那会把报告重新拉回单店层。**

**① 硬边界写入第一章 1.1**：本报告的**最小分析单元是城市／区域或区县级单元**；任何单一物业、单店、单项目的内容都不进入报告（含投资条款、房量、定价、改造方案、经营实绩）；**区域数据基建中为采集区域指标而选定的 46 个样本酒店只是采集对象，不是报告内容，也不在报告中出现**。

**② 全量机器排查（两轮）**：① 台账字典反查（36 店 CSV＋摸排底册的门店名与品牌名作字典，扫全文）→ 真残留仅 2 处；② 项目级内容模式扫描（投资条款／单项目房量／改造方案／单一物业指代）69 行候选 → 真越界仅 6 处。**其余均为误报**：全国在建筹建 3,588 项/632,256 间、区域级房量、星级规模分层、文号数字、地理名（唐家河）、第三方集团（希尔顿）。

**③ 已执行的 5 处改写**：两套改造投资与定价档位 → 「改造投资的已公开样本（样本量 1，非市场均价，不可外推）」｜单一物业改造方案与数据缺口 → 「该区域存量物业」｜主体项目讨论的运营主体与流水合规 → 「国资体系下的既有判断（未定版）」｜信源条目门店名 → 中性化｜某培训设施办班实证 → 具名为区域公共设施。**终扫：主体项目名 0 行｜单一物业指代 0 行｜个案投资条款 0 行（md 与 DOCX 双向核验）。**

**④ ★ 结构性改进：改写规则独立成文件** `toolbox/_project_to_region.json`（literal 逐字替换 ／ regex 模式替换 ／ simple_replace 指代替换）—— **不再把易碎字符串内嵌在 Python 源码里**。本次为此踩了四个坑：正则删旧块时吃掉 DELETE_CHAPTER_KEYS（已从 git 恢复）／raw string 前导空格造成缩进错／JSON list 误用 .items()／自引用检查让常量没插入。**教训：替换规则必须外置为数据文件，源码只留加载逻辑。**

**⑤ ★ 工作区卫生**：git 工作区有 **229 个与本任务无关的已跟踪改动**（USER.md、anyi-ops-kb、.openclaw 等，来自其他工作）—— **本次一律不提交**，只 `git add` 本任务的精确路径。**同时发现 `git add toolbox` 曾把 1054 个历史归档文件带入（已修正为精确 add）。**

**交付**：行业版 **v2.3**（183,763 字符 / 29 章 / 141 二级 / 1,223 表格行；引用 257/257 零断链；禁用词 0（55 词，md bytes ＋ DOCX 逐段落）；U+FFFD 0；空表格行 0；**主体项目名/单一物业指代/个案投资条款 三类残留全部 0**；DOCX 246,765 B / 6,121 段 / 137 表）。**分析层已成型、数据层未成型 —— 见成型度体检。**

## ★ Windows 定时任务弹窗：唯一根治是 pythonw.exe（2026-12-24 立规 · 长期生效）

**触发**：Eric 2026-12-24 16:48 附截图报「反复冒出来一个标题以 C 开头 AppData/Local 的黑窗口」。

**根因**：OpenClaw cron 作业「知识图谱增量同步」（`7,37 * * * *`，每小时 2 次）用 cmd.exe 包装调用 python.exe —— **cmd.exe 必新建控制台**，窗口标题正是那条以 AppData/Local/Programs/Python 开头的命令，与截图逐字吻合；该作业 `lastDurationMs=93594`（窗口停留 93 秒）。

**三条机制性结论（比这一次修复更重要）**：

1. **Windows 上 console 程序在无 console 父进程时会自建控制台** → 「隐藏窗口」对 python.exe 无效，**只有 pythonw.exe（GUI 版，不分配 console）才是根治**。
2. **cmd.exe 包一层必然弹窗**（与 python 是哪个无关）→ cron 的 command payload **argv 必须直接是目标可执行文件**，不能是 cmd.exe /c … 或 powershell -Command …。
3. **计划任务跑 .cmd / .bat 时，改批处理内部的解释器不解决弹窗**（cmd 自身要窗口）→ 必须给任务设 `Settings.Hidden = True`。

**标准修法（三层，按需组合）**：

| 载体 | 修法 |
|---|---|
| OpenClaw cron（command 型） | `--command-argv` 直接给 pythonw.exe ＋ 脚本，**去掉 cmd.exe / powershell 包装** |
| Windows 计划任务（跑 exe） | 同上：Action 直接指 pythonw.exe |
| Windows 计划任务（跑 .cmd） | 任务设 `Hidden=True` ＋ .cmd 内换 pythonw.exe（输出本已重定向） |
| 独立后台服务 | `Start-Process -WindowStyle Hidden`（**仅隐藏，不根治**） |

**诊断路径（下次照此走，不要重新猜）**：

1. 看窗口标题里的路径 → 判断是哪个解释器/程序（AppData/Local/Programs/Python → python；Program Files/nodejs → node）
2. `openclaw cron list --json` → 找 payload.kind 为 command 且 argv 里含 cmd.exe / powershell 的作业
3. `schtasks /query /fo LIST /v` → 找 Task To Run 指向 .cmd / .bat 的任务
4. 修完必须**行为级验证**：argv 复核 ＋ 无包装残留扫描 ＋ 手动跑一次确认日志落盘 ＋ 计划任务 Hidden 复核

**本次已修（2026-12-24 16:48—17:20）**：知识图谱增量同步 cron、Trae 同步 cron → pythonw.exe；`B166ER-Lottery-DrawReview` / `B166ER-Lottery-WeeklyRefresh` → `Hidden=True` ＋ .cmd 内 pythonw.exe。**备份**：`C:/Users/ericz/AppData/Local/Temp/lottery_task_backup/`（两个任务 XML ＋ 两个 .cmd 原件）。**git**：`07878fa3`。

**踩坑**：验证周刷新时用 subprocess.run(timeout=600) 判为失败，**实为该任务本来就要跑 11 分钟**（日志时间戳为证：17:09:59「流水线完成：全部成功」）—— **超时≠失败，判定必须看日志而不是看等待窗口**。

## ★ 2026-12-24 得到大脑通道：API 通道一直可用（更正 12-22 的错误结论）

**错误结论的来源与更正**：2026-12-22 记的「得到大脑服务端通道仍断，需 Eric 重启客户端」**不成立**。断的是**桌面客户端的 Local Storage 会话**（客户端令牌 12-21 起未刷新），**OpenAPI 通道与客户端无关**。事实链：2026-12-13 已用 openapi.biji.com 同步过 5 条（见 memory/2026-12-13_得到大脑同步补记.md）→ 2026-12-24 同一路径跑通，全量 269 篇、一次入库 45 件。**教训：判断通道是否可用，必须区分「客户端会话」与「服务端 API」两套状态，不能用一个推另一个。**

**鉴权（易踩）**：资源接口请求头 Authorization 传企业 API Key（**不带 Bearer 前缀**）＋ X-Client-ID，缺一即 401；列表接口 GET /resource/note/list?since_id=0 **随文返回正文**（每页 20 条，游标 next_cursor）；读取限额 1,000 次/日、10,000 次/月；**别用 OAuth client_credentials**（需 device/authorization code，返回参数错误 10000）。

**现成技能**：skills/getnote（Get笔记，baseUrl https://openapi.biji.com，鉴权格式同上）——**命中即用，勿自建同类工具**；其 scripts 只有 oauth_poll.py 与 upload_image.py，取列表/正文需按 references/list.md 直接调 API。技能约定的环境变量 GETNOTE_API_KEY / GETNOTE_CLIENT_ID 当前是**占位值**（gk_live_2865…/cli_a1b2c3d4…），本次可用凭据存工作区外 C:/Users/ericz/.biji_api.json。

**本次入库**：45 件（2 件新件 12-17 省文旅×资阳、12-19 马克思债务 ＋ 43 件 2026-07~11 集团业务纪要补录），三件套（正本 ＋ KB 吸收内化稿 ＋ 来源台账四要素）45/45 齐全；索引 v1.4（正本 ＋ KB 侧副本）。口径提示：批次内 8 件标题写「都江堰国宴宾馆」＝在办的「国堰宾馆」同一项目（录音转写差异），保留原标题不改写，引用须核对。

## ★ 语音口述 → 会议纪要链路（2026-12-24 建成）

**底座**：本机 faster-whisper 1.2.1（已装，torch-free）→ 自建 OpenAI 兼容转写端点 `toolbox/local_asr_server.py`（127.0.0.1:8078，POST `/v1/audio/transcriptions`，multipart 字段 model/language/prompt，响应含 text）→ OpenClaw 的 **senseaudio provider 用 baseUrl 覆盖**指过去 → Control UI 麦克风按钮即可口述。

**★ 通用手法（可复用到任何 OpenAI 兼容能力）**：bundled provider 插件的 `tools.media.models[]` 条目支持 **baseUrl 覆盖**；schema 三条硬约束 —— ① 条目级 `request` **不接受** `allowPrivateNetwork`（该键在 provider 级）② 自定义 provider **必须同时声明 baseUrl 与 models[]** ③ `env` 段**不接受任意键**（API key 要放 provider 级或真实环境变量）。

**实测**：中文会议语音（MiniMax TTS 合成）→ 转写逐字准确；**热启动 4.4 秒**（首调 52 秒含模型加载，small 模型已缓存 463MB）；`openclaw infer audio providers` 显示 senseaudio available/configured/selected 全 true。

**纪要侧**：新增 `toolbox/voice_minutes.py`（语音 → 结构化纪要 → 正本落 `D:/产业发展部/酒店调研及会议纪要/` → 走 `biji_sync.py --file` 通道入库 ＋ 台账 ＋ 总索引）；给 `biji_sync.py` 加了 `--source` 参数（默认「得到大脑」不变，向后兼容），语音来源标「语音转写」。**纪要正文必须含 `## 录音总结` 与 `## 待办事项` 两节** —— 那是通道 `extract()` 的识别口径，缺了就解析成 0 条。

**待办**：① Gateway 需重启以应用 `tools.media` 配置（麦克风按钮生效的前提）② 火山方舟此账号**有 TTS 无 ASR**（55 个模型零转写模型，`/api/v3/audio/*` 全 404），要云端 ASR 需另开通 ③ 本地 ASR 为 CPU 推理（Intel Iris Xe，无 N 卡），长录音 small 最快、medium 更准更慢。

## ★ 语音转写链路 v2（2026-12-24 夜 · 长录音分块并行 ＋ 术语表）

**分块并行**：音频 > `LOCAL_ASR_CHUNK_SEC`（默认 180 秒）自动切块并行转写（`LOCAL_ASR_WORKERS` 默认 4 线程；模型 `cpu_threads` ＝ 核数 ÷ 并行度避免超订），时间戳按块偏移还原、段序按 start 排序；**短音频仍走 single 不切片**（切片会切断上下文）。实测 i9-13900H / 20 核 / 31.7GB：**300 秒音频 → 60 秒出全文（5.0 倍实时）**，1 小时会议 ≈ 12 分钟。

**术语表**：`toolbox/local_asr_terms.txt` 每次转写拼进 `initial_prompt`（行业/职能/集团级词，**不含具体物业名**以避开禁词口径）。

**服务端其余加固**：启动即后台预热（消除首次 52 秒延迟）｜返回分段级 `avg_logprob`/`no_speech_prob`（支撑「低置信度待核」标注）｜服务端内部超时 `LOCAL_ASR_MAX_SEC`（默认 1800 秒，超时返 504 不挂死）｜按容器魔数去前导 CRLF。

**档位结论**：`small` 为默认（已缓存 463MB，5 倍实时）；`tiny` 已缓存 75MB 可作极速兜底；**`medium` 不划算** —— 需 1.5GB 下载（本机 HF 限速 ＋ Windows 不支持 symlink，实测 1 小时仅下 2.5MB）且 CPU 上慢 3-4 倍。

**技能固化**：`skills/voice-minutes/SKILL.md`（openclaw skills list 已识别为 ready）—— 触发/三步动作/口径纪律/运维表/长录音与并行/故障排查。

## ★ GMAT 逻辑方法论内化（2026-12-25）

**框架**：`memory/gmat-logic-framework.md`｜**技能**：`skills/gmat-logic/SKILL.md`｜**架构挂载**：SOUL.md「Layer 1 认识论」新增组件「论证批判（CR 操作化）」。

**底层逻辑**：GMAT 逻辑不是解题技巧，是「结论能否被支撑」的纪律。三件套 —— **论证五件套**（结论/前提/关键假设/论证强度/可证伪条件）＋ **DS 三态**（充分/不充分/无法判定）＋ **否证测试**（否定关键假设看结论塌不塌，找承重墙）。**与康德三批判同构**：CR ＝ 纯理性批判的操作化（只问推理结构，不问真假）→ DS ＋ 数据纪律 ＝ 实证理性 → 判断力批判 ＝ 该不该下这个结论。

**★ 与我既有纪律的映射**：已定版 ＝ 充分；已证伪 ＝ 不充分；**未定版／未查到 ＝ 无法判定**（合法答案，不是失败）。**结论强度 ≤ 前提强度**。

**落地三条**：① 判断书必带论证结构（AGENTS 规则：结论/前提/关键假设/强度/可证伪/反面情形/DS 三态）② 纪要里的决策按 DS 三档判定 ③ 跨线引用保留前提与假设，不只抄结论。

**示范**：拿 2027 行业版报告的结论「中端是承压市场，不是主流市场」做拆解 → 档位「未定版（DS 无法判定，缺分档客数结构）」、强度「可能」、关键假设 A1「中端客数占比最大」（若 <30% 则分量显著下降）、A2「分档趋势可外推至 2027」、可证伪条件与反面情形各一。**方法论的价值在于把「我认为」变成「这一步若不成立，结论就倒」。**

## ★ Windows 无窗口化：两个标志位陷阱 ＋ 父链反查纪律（2026-12-25）

**现象**：反复弹出 `C:\Users\ericz\.local\bin\graphify.exe` 与 `C:\WINDOWS\system32\cmd.exe` 窗口。

**根因一（标志位互斥）**：`CREATE_NO_WINDOW` 与 `DETACHED_PROCESS` **同用时前者被 Windows 忽略**；而 `DETACHED_PROCESS` 本身让 console 子程序**自建控制台**。**正确写法：`CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP`（去掉 DETACHED_PROCESS）。**

**根因二（父子链）**：父进程无控制台（pythonw）→ 它 spawn 的任何 console 程序都会自己新建控制台。**把顶层换成 pythonw 只解决第一层，子进程必须逐个加 `creationflags=CREATE_NO_WINDOW`。**

**根因三（Hidden ≠ 无窗口）**：计划任务 `Hidden=true` **只隐藏任务本身，不隐藏它启动的 cmd.exe 控制台窗口** → 批处理包装依然会弹窗。**修法：Action 直接执行目标可执行文件（pythonw.exe + 脚本路径），不经 .cmd。**

**★ 排查纪律**：**不要从代码推断弹窗来源，要从活进程的父链反查**（`Get-CimInstance Win32_Process` 取 ParentProcessId → 命令行）。据此判定 Chrome 扩展的 native messaging host（II.RPA／PowerAutomate／Trae browser-bridge）与 npx 启动的 MCP（jianying-mcp／chrome-devtools-mcp）**实测 MainWindowTitle 均为空 → 不可见，不是来源**。

**验证方式**：用 cron 的真实命令跑一次，比对新出现的可见窗口，**并同时确认目标进程确实在跑**（否则「没弹窗」可能只是「没跑」）。

**已落地**：`kb_graph_sync.py`（flags 改 `NOWIN|NOGROUP` ＋ 两处 run 补 flags ＋ 注入统一 no-window 守卫）、4 个图谱脚本的守卫、`B166ER-LocalASR` 计划任务改为直跑 pythonw、新增 `toolbox/_lint_py.py`（落盘后先查缺冒号/括号不平衡）。**验证：`--sync-bg` 跑 40 秒 → NO_NEW_VISIBLE_WINDOW，且 graphify 进程确实在跑。**

**★ 同步说明**：`self-improving/corrections.md` 位于用户目录仓库（`C:\Users\ericz`），**该仓库与 workspace 仓库共用同一远端但历史分叉 → push 被拒（非快进）**。本节内容已同步到 workspace 的 MEMORY.md（可推远端）以保底；corrections.md 的远端同步需先处理历史分叉（**需 Eric 确认后再动那个仓库的历史**）。

## ★ 我的可迁移资产包（2026-12-25 建成 · 交接用）

**缘起**：QClaw（腾讯打包的 OpenClaw C 端版）2026-12-24 停运，公告里「备份范围：配置、记忆、Agent 人格、对话记录」＋「2027-03-24 依法删除全部用户数据」—— **它给所有用 agent 的人留了一份 3 个月的作业：把你的记忆和资产，从别人平台搬回自己手里。**

**我的对应物（已建成）**：`toolbox/agent_export.py` → 打包到 `workspace/output/agent_portable/<时间戳>/`，含 8 个分区：`persona/`（SOUL＋IDENTITY 人格）｜`rules/`（AGENTS 纪律＋USER 画像）｜`memory/`（MEMORY ＋ 45 天日记 ＋ self-improving 纠错档）｜`skills/`（130+ 技能及脚本 ＋ 索引）｜`knowledge/`（载体注册表快照 ＋ 台账摘要 ＋ **语料获取方法**）｜`runtime/`（**脱敏**的 openclaw.json ＋ 密钥清单）｜`toolchain/`（脚本清单 ＋ 依赖 ＋ 计划任务 ＋ cron）｜`sessions/`（**只给索引不给正文**）。

**三个设计决定（关键）**：① **语料不入包** —— 语料已在 git 仓库里，重复打包等于制造第二份可能过期的真相源；**索引＋获取方法＋校验才是迁移能力，备份不是**。② **密钥只给清单不给值** —— 运行时配置导出前按 key 名递归脱敏，包内无明文。③ **每件都可校验** —— `01_manifest.json` 记 md5，`02_verify.py` 逐件比对，README 里写明"新实例第 6 步必须跑校验才算接管完成"。

**入口**：`00_README_怎么用这个包.md` 是一页纸（新实例读它就能 10 分钟接手我：读谁、装什么、校验什么、去哪取语料）。

**维护约定**：包是**快照**，真源永远是 workspace 仓库与本机；建议每季度跑一次 `python toolbox/agent_export.py`。

**★ 这件事对我也是警告**：我的记忆若只存在于这台机器的一个仓库里，同样经不起平台级事故。今天是好消息（OpenClaw 开源、数据在 Eric 手上、能导出），但**「能导出」必须有成品，不能靠我记得**。


## ★ M 系列 · 认知元架构（2026-12-26 纳入）

**指令**：Eric 2026-12-26 —— 「接下来都需要纳入这些：Modular Spiral Cognition (MSC)，M Cognitive Meta-architecture，Mind OS，MECE，M-Logic (Measurement Logic)」。（此前已纳入的是 **GMAT CR/DS 论证批判**，2026-12-25，`memory/gmat-logic-framework.md`。）

**我定的挂载**：**M 认知元架构 → 元层**（层—接口—门；新方法论入栈要先填四格）｜**Mind OS → Layer 0**（schema⊕theory⊕data 三维正交 · 按需加载 · 注意力→判断→调节）｜**MSC → Layer 0 自监控 ＋ Layer 3 价值镜片**（RIO 三问 · 五色镜）｜**MECE → Layer 1 拆解检**｜**M-Logic → Layer 1 度量卡**。

**出处与可信度**：MSC＝Tyler Price（Zenodo doi:10.5281/zenodo.15226447 等，CC-BY，**已定版**）｜Mind OS＝同名多源（**无法判定**）｜MECE＝Minto 1985（**已定版**）｜M 认知元架构 ＋ M-Logic＝**未查到** → 按字面操作化（**未定版**，不得对外当权威引用）。

**落地件**：`memory/m-series-framework.md`｜`skills/m-series/SKILL.md`｜SOUL.md 新节｜AGENTS.md 增补条（判断书另过两检）。

## ★ 工具：magic-scraper v3（2026-12-26 装 · 补数据采集层）

**来源**：`github.com/Abomination81/magic-scraper`｜MIT｜v3.0.0a69（Alpha，2026-12-24）｜505★63 fork（一天内）

**装哪**：`D:\B166ER-openclaw\tools\magic-scraper\venv`（隔离 venv，Python 3.14.3）｜CLI `venv\Scripts\magic-scraper.exe`｜手册 `RUNBOOK.md`｜技能 `skills/magic-scraper/SKILL.md`｜体检 `toolbox/magic_scraper_check.py`

**补哪**：不是替代检索层（web_fetch / kb_search / chrome-user MCP 仍在），而是补**结构化采集层** —— CSS 选择器分页、**`--required` 字段级校验**、`--expected-total` 总数核对、断点续跑、覆盖率统计、API 发现（OpenAPI/GraphQL/SOCRATA/Tableau）、可选浏览器渲染与 OCR、本地 stdio MCP。对口我的缺口：2027 报告缺口层 25%、46 样本采集、首期成交口径采集。

**★ 上游 Windows bug（本机必现，已本地修复）**：`keychain_results._version()` 把 `os.fstat(fd)` 与 `os.stat(path)` 的 `st_ctime_ns` 直接比对，而 Windows 上两者创建时间差几毫秒 → 每次 scrape 报 `Result file changed during read`（rc=3，产物不导出，但文件其实是对的）。修复＝Windows 上比较元组去掉 `st_ctime_ns`；脚本 `apply_windows_fix.py`（幂等，**重装后必须重跑**）。

**红线**：状态目录含 cookie/凭证且不加密 → 不得放集团登录态；只抓公开允许目标；不碰 STR/CoStar/OTA 付费内容与反爬（依赖栈含 TLS/JA3 伪装、CF 挑战绕过，默认不用）。


## ★ 数据源已打通：文旅部公报 → 全国星级饭店序列（2026-12-26）

**已取得的可核验原文序列**（2017—2025，家数／营收亿元／ADR／出租率）：2020=8423/1221.53/313.91/39.0%；2021=8771/1379.43/334.95/—；2022=8365/1177.68/318.48/38.35%；2023=8253/1609.0/370.8/50.7%；2024=7716/1557.3/371.7/49.2%；2025=7586/1448.0/360.2/46.8%；2019=10130/—/378.55/56.7%（RevPAR 214.65）。

**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\全国星级饭店统计公报\`（口径说明 md + csv/json + 10 份原文 HTML 存档）。来源＝文化和旅游部政府信息公开·公报。

**口径纪律**：家数＝登记全量；营收/ADR/出租率＝**填报样本**口径（逐年样本不同：2020 是 8423 家统计、2022 是 7337 家经省级审核、2025 是统计直报系统），**不可跨年直接相除**；**发布年≠数据年**（数据年份一律取正文原文）；2017-2019 公报未给营收总额；只覆盖星级饭店，**不可外推全行业**。

**采集工具链**：magic-scraper `discover` 对 JS 渲染政府站有效（306 节点/521 边）；`apis` 对该站无效；**`scrape` 无 `--allow-private`**（仅 discover/apis 有），故流程为「浏览器渲染存 HTML → 本地脚本归一化抽取」。


## ★ 更正：magic-scraper 浏览器层可用（2026-12-26 实测）

venv 内 playwright **1.58** + 复用本机已有 Chromium（ms-playwright chromium-1217/1228，145.0.7632.6）即可 `--render always`，**无需额外下载浏览器**；上游 pyproject 钉 1.61 但 1.58 实测跑通。JS 渲染的政府站必须 `--render always`（`--render off` 只得页脚）。

## ★ 数据源：四川省星级旅游饭店供给存量（2026-12-26 采集）

**302 家**（截至 2026-05-14 名录）｜成都 67（22.2%）｜五星级 30（成都 15＝50%）｜四星 105｜三星 122（40.4%，主力档次）｜二星 45｜21 市州全覆盖。
**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\四川省级星级饭店供给\`。来源：四川省文旅厅《四川省星级旅游饭店名录》。
**口径**：在册名录家数＝供给存量，非经营数据，与公报家数不可混用；报告只引聚合、不出现店名。

## ★ 数据源：文旅与酒店政策清单（2026-12-26 采集）

**32 条**（国家 16／省级 16）｜工具箱：监管与安全 10、供给与项目建设 10、人才与运营 5、标准与评定 5、促消费 2。
**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\政策清单_文旅与酒店\`。
**关键发现**：含量化条款仅 2 条且均为**比例型**（评审/准入占比），**未见「到 20XX 年新增客房 X 万间」式供给扩容目标** → 供给增量更依赖市场自发与存量改造。
**缺口**：成都市文旅局 412、邻省文旅厅连接关闭 → 市级与邻省样本偏薄；工具箱与目标均为机器抽取，引用前回原文核对。

## ★ 数据源：四川省住宿餐饮与旅游口径（2026-12-26 采集·已逐条核对）

社零 26313.4→27709.8→29135.4 亿元（+9.2%→+4.2%→+5.1%）；餐饮收入 3597.4→3884.1→4026.7 亿元（+19.5%→+6.9%→+3.7%）；住宿和餐饮业增加值 1344.3→1501.4→1637.7 亿元（+12.2%→+6.2%→+5.3%）（2023→2024→2025，四川省统计公报原文）。
**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\市州统计公报_四川\`。
**口径**：增加值法与社零口径，**不可当作酒店营收**，与全国星级饭店口径分列不得合并；2025 为初步数且经五经普修订。
**缺口**：21 市州统计公报本轮成功 0/21（台账含失败原因）；省公报无各市州分项。

## ★ 数据源：分地区限额以上住宿业（2024年 · 中国统计年鉴2025 表17-3）

全国：41,771 家／1,825,286 人／营业额 5,577.4 亿元／客房收入 3,456.0 亿元／**利润总额 −320.2 亿元（31 地区中 29 亏损，仅北京、上海盈利）**。
四川：2,558 家／100,600 人／285.2 亿元（全国第 8）／客房收入 181.4 亿（占营业额 63.6%）／资产负债率 **86.7%**（全国 80.0%）／**利润 −11.4 亿元**。
川渝黔滇合计：5,767 家／624.6 亿元／**利润 −31.8 亿元**。
**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\分地区限额以上住宿业\`（含原图 JPG/PNG 存档；人工读图两遍复核，非 OCR）。
**口径**：限额以上住宿业（法人单位财务）——与星级饭店登记口径、省域增加值口径**三套不同源，不得相加换算**；无客房数 → 不能算 RevPAR。

## ★ 数据置信度体系 ＋ 联网取数工具矩阵（2026-12-26 立规）

**置信度六维 18 分制**：S1 来源可溯源（0 无URL/1 二手/2 一手官网URL/3 一手URL+原文存档在盘）｜S2 定版状态（0 未标/1 未核/2 已回原文核对/3 官方定版或人工复核转录）｜S3 口径明确度｜S4 时效（as-of 距今）｜S5 抽取风险（0 机器未复核→3 原文直引）｜S6 覆盖完整度。**A 可直接引用（>=15 且无 0 分项）／B 需带注引用（10-14 或含 1 个 0 分项）／C 仅作背景（<10 或含 >=2 个 0 分项）**。
**引用纪律**：引用即带标（来源URL/数据年/口径/置信档）；推算值必标「推算」；四套口径（星级登记/限额以上法人财务/增加值与社零/名录供给）**不得合并**；缺项不填补；「未查到」须附检索路径与失败原因。
**体检结论（2026-12-26）**：A 档 4 件（全国星级序列 17 分／四川星级名录 18／四川住宿餐饮口径 17／分地区限上住宿业 17）、B 档 1 件（政策清单 11）、C 档 0。报告：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\00_数据置信度体检报告_v1.0.md`。
**工具矩阵**：`python toolbox/net_route.py <目标类型>`（static_html/js_rendered/api_json/image_table/list_pagination/bulk_wide/need_login/paid_licensed/local_kb）输出首选→退路链路与口径纪律；`--selfcheck` 输出本机可用性。★2026-12-31 核：这两个**技能目录并不存在**——实际产出为 `toolbox/net_route.py`（联网取数路由器）与《00_数据置信度体检报告_v1.0.md》；**技能化尚未完成，记为待补**。

## ★ 数据源：上市酒店集团经营指标 2025（付费数据的合法替代）

锦江（2025 中国大陆境内 RevPAR 同比）：全服务 233.03 元（−7.86%）／中端 167.19 元（−4.89%）／经济型 104.28 元（−1.60%）；首旅：全部酒店 −3.4%、**成熟酒店 −7.3%**。锦江四川 583 家在营（加盟 563）。
**正本**：`D:\产业发展部\项目\2027酒店行业全景分析预测\采集\上市酒店集团经营指标_2025\`（含两份巨潮年报 PDF 存档）。**置信度 A 档 16 分**。
**口径**：集团自有品牌口径 ≠ 全行业；成熟酒店 ≠ 全部酒店；与年鉴/星级/增加值四套口径不得相加。


## ★ 存量改造标准流程与范式 v1.0（2026-12-26 · 未定版 · 方法参照件）

- **交付正本**：`D:\产业发展部\标准与模板\酒店存量改造标准流程与范式\` —— 00 索引｜01 主文件｜02 门径与准出标准表｜03 全环节作业清单（34 环节），均 MD＋DOCX。
- **定位**：集团存量改造的**调度层**（谁在什么时点做什么、什么条件才能往下走）。**调用而非替代**四类既有资产：KB `stock-renovation` 26 件（内容层）｜集团报告模板 4 套｜统一测算表 V3.1 ＋ 测算技能 5 件｜前期信息搜集方案。
- **骨架**：四段十门（G0 筛选｜**G1 红线门一票否决**｜G2/G3/G5/G6 生成门｜**G4/G7/G8/G9 段门不可合并**）＋ 34 环节（6＋9＋12＋7）＋ 3 主线 1 风险线 ＋ 12 类存量雷区 ＋ 4 条贯穿纪律 ＋ 9 项度量 ＋ 适用边界判断书。
- **状态**：未定版（B166ER 操作化）｜门径制＝通行实践（已定版）｜行业统一门径标准**未查到**｜阈值须在首个试点后校准，不得写入对外承诺与合同。
- **技能**：`skills/stock-renovation-standard/`（触发词：存量改造、酒店改造、改造流程、改造范式、改造门径、改造立项、改造复盘、存量翻新）。


### 卷二 · 运营前置研究方法论（2026-12-26 新增 · 未定版）

- **交付正本**：`D:\产业发展部\标准与模板\酒店存量改造标准流程与范式\卷二_运营前置研究方法论\`（00 索引｜01 主文件 30.9 KB｜02 模板集 T1–T10｜03 任务包细则与访谈提纲；均 MD＋DOCX）
- **回答三问**：① **预期从何而来**＝三链推导＋溯源卡 6 问＋四情景分层（品牌承诺只作交叉校验与上行情景）② **市场怎么调研**＝研究问题先行＋竞争集五层＋房价三口径（测算只用实际成交均价）＋主张—证据对照表 ③ **项目定位怎么定**＝可证伪定位五要素＋**推导八步链**＋价格带双向夹逼＋三类验证＋定位声明书（含证伪条件）
- **红线**：必要性 ≠ uplift；品牌承诺不得当预期；挂牌价不得进测算；无反证列的调研报告不受理
- **门径挂接**：G2 准出 ⑦–⑨｜G3 准出 ⑦（RT-10 预期溯源卡）
- **卷系规划（2026-12-30 调整）**：卷一流程范式（已出）｜卷二前置研究（已出）｜**卷三 中小型会议型半全服式存量改造标准配置（已出，正本 D:\产业发展部\标准与模板\酒店存量改造标准流程与范式\卷三_中小型会议型半全服式标准配置\）**｜卷四投资匡算与测算｜卷五采购与合同｜卷六施工交付与投后复盘（待建）。卷三内容为标准配置产品（模型定义与适用条件、功能与面积指标、收入结构基准、成本人效与餐饮自营外包判定、投资强度与工期、复制门径七步、存量池与推广对象、风险与待验证项、花园实例对照表），并含附录A 与国堰路径口径对齐（单房造价 8.6 至 9.2 万元每间、人工额度不动靠收入摊薄、ADD 建账、一期独立成立、五道决策门、施工期收入保留三档）


---

## ★ 能力自评与技能生态机制（2026-12-30 立规 · 长期生效）

| 件 | 位置 | 作用 |
|---|---|---|
| 自评脚本 | `toolbox/capability_audit.py` | 复算技能栈/断言/依赖/**外部技能来源标注完整性**/**技能功能重叠**（Jaccard≥0.55） |
| 安装器 | `toolbox/install_anthropic_skills.py` | 装外部技能即写 `.origin.json` 来源标注 ＋ SKILL.md 末尾《B166ER 适配说明》；**不覆盖同名既有技能** |
| 行为验证器 | `toolbox/verify_new_skills.py` | **装完必须产出可核对 PASS/FAIL**，禁止"装了就当能用" |
| 短板台账 | `D:\产业发展部\标准与模板\方法论沉淀\能力自评与短板台账_2026-12-30.md` | 三级短板清单（A 已被事故证实／B 待验证假设／C 结构性）＋ 已装/不装理由 ＋ 下一轮三件事 |
| 月度 cron | 「能力自评与技能生态扫描」id `4bf487d7-001c-4486-9a64-efa1774ce4d8`（每月 1 日 09:17，isolated 投递本会话） | 自评 ＋ 归纳同型失败模式 ＋ 扫 GitHub 三路生态 ＋ 产出《能力候选清单_YYYY-MM.md》｜**只提建议不擅自安装** |

**2026-12-30 实测基线**：技能 139（含外部 9）｜断言 104｜toolbox 脚本 543｜功能重叠 **0** 组｜依赖 openpyxl/pandas/pypdf/PyMuPDF/python-docx/markitdown 全 OK｜**缺 pandoc（docx 读走 markitdown）**与 **soffice（xlsx 公式重算/文档校验不可用）**。

**★ 未闭合的最大短板（无视觉）**：当前模型无视觉 ⇒ **我看不见自己的视觉产出**（12-28 信息图排版被批"字体太胆小"，只能靠程序量）。官方技能不解决；解法＝截图 ＋ 多模态模型路由（拟 `toolbox/vision_desc.py`）。
<!-- project: github.com/darknessdogeric/openclaw-memory -->
