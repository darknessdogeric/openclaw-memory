# 规则：OpenClaw 自动任务（automation）自愈与投递（Windows 环境 · 2026-10-25 实战）

> 来源：Eric 2026-10-25 心跳全量自检（一次心跳内修复 5 个 automation）
> 状态：已生效（实战沉淀，非推断）
> 关联：rules_OpenClaw配置与自动化踩坑_v1.0_2026-10-24.md（R-AUTO-01~08）
> 优先级：R-AUTO-01~08 是配置层，本文件是**自愈层 + 投递层**

---

## R-HEAL-01：心跳必做「全量 automation 状态扫描」，不能只看最近报错

**症状**：以为只有 1 个任务坏了，实则全库有 5 个 error。

**为什么必须全量扫**：`openclaw automations list` 一行一个任务，Status 列直接给出
`ok` / `error` / `error (2x)` / `error (4x)` / `idle` / `skipped`。
**一次 list 就能拿到全局真相**，比逐个 get 快一个数量级。

**命令**（用 `.cmd` shim，见 R-AUTO-01）：
```python
CLI = str(Path(os.environ['APPDATA']) / 'npm' / 'openclaw.cmd')
subprocess.run([CLI, 'automations', 'list'], capture_output=True, text=True,
               encoding='utf-8', errors='replace', timeout=90)
```

**Status 语义**：
| 状态 | 含义 | 是否要动 |
|---|---|---|
| `ok` | 上次成功 | 否 |
| `ok (suppressed)` | 成功但输出被抑制（如月度复盘） | 否 |
| `error` | 上次失败 | **要** |
| `error (N x)` | 连续 N 次失败 | **要，且 N 越大越急** |
| `idle` | 从未跑过 | 查原因 |
| `skipped` | 主动跳过（如 heartbeat 未到点） | 否 |

---

## R-HEAL-02：`error (N x)` 的 N 是「连续失败」，不是「历史累计」

本次实测：知识库月度更新 `error (2x)`、SCM 季度更新 `error (4x)`、大乐透 `error (5x)`。
**N 持续增长 = 任务在持续烧预算**（每次失败仍会占用 agent turn 与工具调用）。
`autoDisabled: None` 表示还没被自动禁用，但**趋势比绝对值更危险**。

**心跳动作**：见到 `error (N x)` 且 N≥2 → **本轮就修**，不要「等它自愈」。

---

## R-HEAL-03：失败任务的三层根因排查法（照这个顺序，不要跳）

```
第1层 配置层：automations get → 看 payload.message 里的路径/命令是否真实存在
第2层 依赖层：message 里引用的文件、脚本、技能、CLI 是否真的在磁盘上
第3层 执行层：脚本本身能否跑通（直接 exec 一次，实测耗时）
```

**本次实战**（大乐透 5 连败）三层的真实答案：
- 第1层：`timeoutSeconds=300`，但实际需要更久 → 超时不够
- 第2层：message 引用 `HOTEL-SCM-酒店采购全品类百科.md`（**全盘不存在**）→
  真实文件是 `memory/酒店供应链全景知识库.md`
- 第3层：脚本 `lottery_v5.py` 0.1s 就能跑完，**时间黑洞不在脚本，在 agent 自由发挥**

---

## R-HEAL-04：多源交叉验证必须「按源去重计票」

**症状**：3 个源，实测显示「2/3 源一致」→ 判 🟢🟢。**但那 2 票其实来自同一个源**——
该源分页返回了两页，同一期在两页里各出现一次，被我按行计票 → 虚高。

**正确做法**：用 `set` 存**源名**，不存行：
```python
detail.setdefault(key, {...})['srcs'].add(source_name)   # 源名去重
best_n = len(latest['srcs'])                              # 不同源的数量
```

**置信度映射（Eric 四档制）**：
| 条件 | 档位 |
|---|---|
| 含官方一手源（体彩/福彩等） | 🟢🟢 |
| ≥3 个独立源一致 | 🟡🟡 |
| 仅 1-2 源 | 🟠🟠 |
| 纯推算 | 🔴🔴 |

**同时要修源解析器**：本次 500.com 返回 0 条，原因是 HTML 结构理解错了
（真实是 `td[1]=期号, td[2..6]=前区, td[7..8]=后区, td[15]=日期`，
且每行首个 `<td>` 被 `<!--...-->` 注释包裹需先剥离）。
**源返回 0 条 ≠ 源不可用**，先打印原始 HTML 片段定位，别急着改判「单源」。

---

## R-HEAL-05：`delivery.mode=none` 意味着「结果送不到人」

**症状**：任务 `lastStatus=ok`，但 Eric 从没收到过报告。

**真相**：这批任务的 `delivery` 是 `{"mode":"none"}` 或 `{"mode":"none","channel":"webchat"}`，
而 `webchat` **不是已知 channel**（`openclaw channels list` 显示 "no configured chat channels"），
报错原文：`delivery.channel is not a known channel: webchat`。

**唯一可靠的投递方式 = 在 message 里显式要求 `sessions_send`**：
```
最后用 sessions_send 把整段汇报发到 sessionKey=agent:main:main（不要只在本地输出）。
```
**验证方法**：看目标任务 message 里是否含 `sessions_send` 或「推送到 main session」——
含的（如 Full-Scan）就是能送达的那批；不含的（「ok」但没送达）就是漏了。

---

## R-HEAL-06：修 `delivery.channel` 的正确顺序

直接 `--best-effort-deliver` 会报 `delivery.channel is not a known channel: webchat` 而**整条 edit 失败**。

**正确顺序**：
```bash
openclaw automations edit <id> --clear-channel     # 1. 先摘掉非法 channel
openclaw automations edit <id> --best-effort-deliver  # 2. 再设 best-effort（会补 --announce）
```
结果：`delivery = {"mode":"announce","bestEffort":true}`。
**同时**必须靠 message 里的 `sessions_send` 兜底（announce 在无 chat channel 时会 fail-closed）。

---

## R-HEAL-07：改 automation 的 message 必须「单行 + 参数分次下发」

见 R-AUTO-02。补充本轮实战：
- 一次 edit 带 4 个 flag（`--message` + `--timeout-seconds` + `--best-effort-deliver` + `--enable`）→ **后 3 个被吞**
- **每个 flag 单独发一次 edit**，然后 `automations get` 回读核验 4 个字段
- 回读必查：enabled / timeoutSeconds / message 长度 / message 是否含新脚本 / 是否仍含旧错误路径

---

## R-HEAL-08：脚本能跑 ≠ 任务能跑；`automations run` 是入队

同 R-AUTO-04 的补充：
- `openclaw automations run <id>` 返回 `{"enqueued": true}` = **已入队，任务还没跑**
- 验证必须等 `lastRunAtMs` **变化**且 `lastStatus` 落 `ok`
- 等待上限 = `timeoutSeconds × 1.2`

---

## R-HEAL-09：把「agentTurn 自由发挥」改写为「确定性脚本 + 只跑一条命令」

**判据**：任务步骤里出现「查询/对比/更新/生成报告」且对象是**本地文件或固定网页** → 机械任务。

**改法三段式**（本次对 KB 周维护与大乐透各做一次，全部从 timeout 变成 <30s）：
1. 写确定性脚本：内含每个外部调用的**独立硬超时** + **总预算** + 结构化 JSON 输出
2. message 改成：「执行单条命令 X，把 stdout 原样回报 + 强约束（不要自行做 Y）+ 汇报要求」
3. timeout 设成「实测最坏耗时 × 10」

**实测收益**：
| 任务 | 改前 | 改后 | 结果 |
|---|---|---|---|
| 技能市场扫描 | 190.7s 超时（10 连败） | 81.8s | ok |
| KB 周维护 | error（路径+脚本双错） | 26.7s | ok |
| 大乐透开奖检查 | error 5 连败（300s 超时） | 21.5s | ok |

---

## R-HEAL-10：脚本侧防「Windows 管道死锁」的三件套

见 R-AUTO-03 的落地版（本轮 3 个脚本全部采用）：
1. `stdout` 走 **临时文件**（`tempfile.TemporaryFile`）而非管道
2. 超时用 `taskkill /PID x /T /F` **杀整棵进程树**（.cmd→cmd.exe→node.exe 层层持句柄）
3. `stdin=subprocess.DEVNULL` + `creationflags=CREATE_NEW_PROCESS_GROUP`

---

## R-HEAL-11：破坏性脚本先做「影响面取证」再跑

KB 周维护会 `unlink()` 0 字节文件。**执行前**先读 `scan_report.json` 的
`issues.empty_files` 全量清单，确认删的是垃圾而不是有效文件。
本轮实测 0 个空文件 → 该步实际是空操作，风险为零。
**原则**：任何带 `unlink`/`rmtree` 的脚本，先列清单再执行；清单为空或全为临时产物才放行。

---

## R-HEAL-12：`git add -A` 在脏工作区是危险动作

本轮实测工作区有 **2859 条未提交变更**（含 `.backups/`、`__pycache__/`、`.bak/` 等）。
自动化任务里写 `git add -A && git commit && git push` 会**把这些垃圾一起推上远端**。

**正确写法**（已在 SCM 任务 message 中改好）：
```bash
git add memory/酒店供应链全景知识库.md memory/scm-kb-iteration-log.md
git commit -m "SCM KB季度更新" && git push
```
**并在 message 里显式禁止**：`禁止 git add -A`。

---

## R-HEAL-13：文档声称的能力 ≠ 实际实现的能力

本次 `kb_routing_table.py` 的 docstring 写着 `用法: python kb_routing_table.py [--apply]`，
但**代码里根本没有 `--apply` 实现** → 周维护任务每轮都报「136 条待登记」，**永远无法闭环**。

**巡检必查**：凡是 message / 报告里承诺的「已自动完成 X」，去脚本里 grep 一下 X 是否真存在。
**症状特征**：报告里反复出现同一个「待办 N 条」，N 永不下降 → 一定是能力缺失，不是数据没跑。

---

## R-HEAL-14：多个任务并行改同一份共享文件 → 必须指定「单一事实源」

**本轮真实案例**：凌晨两个执行体同时改路由登记——
- Full-Scan 任务（5320468d）自行新建 `apply_routing.py`，把 77 条路由按**文件名**
  写进 `skills/knowledge-base/SKILL.md` 的 AUTO-ROUTING 追加区
- 主会话心跳把 `kb_routing_table.py --apply` 改为按**全路径**写进 `routing-index.md`
→ 同一批 148 个文件**两套格式并存**，路由匹配时互相干扰。

**收敛四步（先验证无损，再动手）**：
1. **验证冗余**：区内 77 条是否已被新索引 100% 覆盖？按 basename 比对 → 缺失 0 条 = 纯冗余
2. **验证核心完整**：剥离后 12 条核心 KB、14 类语义表、章节数是否全在？
3. **指定单一事实源**：选 `routing-index.md`（全路径、无歧义、文件级）
4. **另一方改为委托**：`apply_routing.py` 改成薄壳 → `subprocess` 调 `kb_routing_table.py --apply`（幂等）

**判据**：文件名 vs 全路径 —— 全路径唯一（本次 basename 歧义 1 处：hotel-industry-knowledge-base.md ×2），
文件名在跨目录仓库里必然撞车。**路由类登记一律用全路径。**

---

## R-HEAL-15：`SKILL.md` / `MEMORY.md` 不能承载增长型索引

**本轮实测**：SKILL.md 从 5,301 B / 143 行 → **13,925 B / 234 行**（被自动追加 88 行路由表）。

**为什么严重**：这两个文件**每次会话都加载**（SOUL/IDENTITY/MEMORY/SKILL 是常驻上下文），
每涨 8KB 就是每轮会话的固定 token 税。路由表是**周级/月级增长**的，不该塞进常驻上下文。

**正确结构**：
```
SKILL.md（常驻，轻量）  →  一行指针 + 一节说明
   └─ skills/knowledge-base/routing-index.md（按需加载，12-17KB，含全量路径表）
```
**原则**：常驻文件只放「决策骨架」；易膨胀的明细放独立文件，用指针引用。
同理适用于 `MEMORY.md`（长日志 → `memory/YYYY-MM-DD.md`）。

---

## R-HEAL-16：脚本里的 `WORKSPACE` fallback 常是「开发机路径」

**症状**：`kb_rag.py stats/search/ask` 全部崩：
```
sqlite3.OperationalError: unable to open database file
```
**根因**：`WORKSPACE = Path(os.environ.get("WORKSPACE", r"C:\Users\Administrator\.openclaw\workspace"))`
—— fallback 指向**另一台机器**（`Administrator` vs 本机 `ericz`）。环境变量没设时就用错路径。

**正确写法**（与路径无关，天然可移植）：
```python
WORKSPACE = Path(os.environ.get("WORKSPACE") or Path(__file__).resolve().parent)
```
**巡检命令**（全库扫开发机路径残留）：
```powershell
Get-ChildItem -Path . -Recurse -Include *.py -File |
  Select-String -Pattern 'C:\\Users\\Administrator|D:\\B166ER-openclaw' | Select-Object -First 20
```
**注意大小写陷阱**：`D:\B166ER-openclaw` 与 `D:\B166ER-OpenClaw` 在 Windows 上是同一目录，
但 git 提交记录里会显示成不同路径 —— 提交前统一大小写，避免「看起来新建了文件」。

---

## R-HEAL-17：Windows 控制台 GBK → 任何打印 emoji 的脚本都要重配 stdout

**症状**：`kb_rag.py stats` 修好路径后仍崩：
```
UnicodeEncodeError: 'gbk' codec can't encode character '\u2705' in position 11
```
**根因**：Windows 控制台默认 GBK，无法编码 ✅/❌/🔍/📄 等 emoji。

**修法（每个脚本都要加）**：
```python
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass
```
**推论**：本项目脚本风格里大量用 emoji 做状态标记 → **每个**打印 emoji 的脚本都要这一行。
`errors='replace'` 兼顶生僻字符（如 📈 变体选择符）。

---

## R-HEAL-18：Windows 上用 Python 回写文件会改行尾 → git 全文件 churn

**症状**：只改了 4 行，commit 却显示 `1788 insertions(+), 1788 deletions(-)`（整个文件被重写）。

**根因链**：
1. 仓库约定行尾是 **LF**（`core.autocrlf=false`、无 `.gitattributes` → git 按字节比较）
2. `Path.read_text()` 默认 `newline=None` → **universal newlines**，读入时 CRLF 被转成 LF
3. `Path.write_text()` 默认 `newline=None` → 写回时 **LF 被译成 `os.linesep`（Windows=CRLF）**
4. 于是工作区文件从 LF 变 CRLF → git 看到每一行都变了 → 全文件 churn

**致命细节**：`read_text`→`write_text` 往返**看起来内容没变**（改写后自己比对 `content 相同`），
但行尾已经翻了。**只比对内容会漏掉这个问题。**

**修法（按优先级）**：
1. **最稳：加 `.gitattributes`**，让 git 负责归一化
   ```
   * text=auto eol=lf
   *.py  text eol=lf
   *.md  text eol=lf
   ```
2. **绕过读写默认行为**（改既有大文件时）：
   ```python
   raw = path.read_bytes()
   fixed = raw.replace(b'\r\n', b'\n')      # 归一化到 LF
   path.write_bytes(fixed)
   ```
3. **改完立刻验**：`git diff --numstat` 看增删行数是否等于预期
   - 预期 5 行、实际 1788 行 → 行尾被翻了

**修复已污染的提交**（如果已推送）：
```bash
# 先把工作区改回 LF，再 amend，最后强推
git add -- <file>
git commit --amend --no-edit
git push --force-with-lease origin master
```
`--force-with-lease` 而非 `--force`：远端有他人新提交时会拒绝，避免覆盖别人的工作。

**本项目教训**：仓库没有 `.gitattributes`，是本次 churn 的根本原因。**应尽快补上**，
否则每一次 Windows 上的脚本回写都会重复踩坑。

---

## R-HEAL-19：任何「修复 / 清洗 / 恢复」类脚本的三件套铁律

**本轮血泪**：我为修 U+FFFD 编码损坏写了脚本，**用 HEAD 覆盖了工作区**，
把 1658 行追加型日志截成 79 行，丢了约 105 KB 历史。

**三件套（缺一不可）**：
1. **先备份**：原文件复制到 `.tmp/`，命名带时间戳（如 `xxx_2026-10-25.bak`）
2. **先记录三元组**：`(bytes, lines, 坏字符数)` 写进日志，出事后可精确对账
3. **写回后逐项对账**：三项任一不符 → **立即中止 + 回滚**，
   绝不能以「结果看起来更干净」作为覆盖理由

**危险信号识别**：
- 「新增段 = 0 行」→ 说明锚点判定失败，**必须中止**
- 目标文件的行数**大幅减少** → 说明发生了截断，必须中止
- 任何「内容变少了」的写回 → 一律视为异常

---

## R-HEAL-20：内容较旧的版本不得覆盖内容较多的版本

**判据**：覆盖前必须做**超集校验** —— 旧版内容是否是新版的子集？
- 本例中 HEAD(79 行) 显然不是工作区(1658 行) 的超集（它是**前缀**，不是超集）→ 禁止覆盖
- **追加型日志文件**（每轮 append 一段的清单/审计/进度文件）特别危险：
  git 里的版本天然是"截至某轮的旧前缀"，用它覆盖 = 抹掉增量

**正确做法**：
- 追加型文件 → 只做**定点编辑**（edit 工具 / 精确 replace），不做整文件覆盖
- 需要「去掉坏字符」时 → 在原文件上**就地清洗**并保留行数不变，而不是换成旧版

---

## R-HEAL-21：恢复源必须先全量枚举，恢复后必须如实报告缺口

**本轮**：从 `git stash@{0}` 恢复成功，但它是 10-24 的快照，
比截断前的工作区少 2–3 轮 → **永久缺失约 42–63 行**，git 无对象可找回。

**恢复源枚举清单（按优先级，全部查完再决定用哪个）**：
```
1. git stash@{0..N}          （注意：可能是较旧快照）
2. git reflog / HEAD@{1..N}
3. git fsck --dangling       （慢，大仓库慎用，可放后台）
4. .backups/ 每日/每周全量快照
5. obsidian-vault / archive 等镜像副本
6. 全盘同名文件（按 bytes/lines 排序）
```
**恢复后必须做的三件事**：
1. 与原始三元组对账（bytes/lines/坏字符数）
2. **明确量化缺口**（缺几行、缺哪几轮）
3. **如实向用户报告缺口**，不许说"已恢复"了事

---

## R-HEAL-22：`taskkill` 中断 git 会留下 `.lock` 残留，永久毒化后续 fetch

**本轮血泪**：技能市场扫描对 evolver 仓反复报 `error: fetching ref refs/remotes/origin/xxx failed:
reference already exists` —— 看着像"远端有奇怪的嵌套分支"，实际是**我自己造成的**：
扫描脚本用 `GIT_TIMEOUT=10` + `taskkill /T` 强杀正在 fetch 的 git，
git 来不及删锁文件 → `.git/refs/remotes/origin/**/*.lock` 残留 **85 个**（最老 10-09）。

**症状特征（识别用）**：
- `git fetch --force` / 强制 refspec / `remote prune` 全部无效
- 本地远程跟踪 ref 数量**远少于**远端（本地 3 个 vs 远端 416 个 ref）
- 报错的是 `refs/remotes/origin/<name>` 而**不是** `refs/tags/<name>`

**诊断命令**：
```powershell
Get-ChildItem -Path skills -Recurse -Filter *.lock -Force |
  Where-Object { $_.FullName -like '*\.git\*' }
```
**修复**：删除 `.git` 下的 `*.lock`（**只删 .lock，不动任何 ref / 对象 / commit**）：
```python
for lk in (repo / '.git').rglob('*.lock'):
    if lk.is_file():
        lk.unlink()
```
**修复后**：`git fetch` 立即恢复（evolver：rc=1 → rc=0，远程跟踪 ref 3 → 8）。

**预防（已写进 skill_market_scan.py）**：
1. 每次 fetch **前**先清 `.lock`（幂等、零风险）
2. `GIT_TIMEOUT` 从 20s 提到 **30s**，降低中途被杀概率
3. 依然保留 `taskkill /T`（不杀会挂死）—— 靠"清锁"兜底，而不是靠"不杀"

**通用原则**：**任何用 timeout 强杀外部进程（git / npm / pip）的做法，都会留下该工具的中间态文件**。
强杀是兜底不是常态；强杀之后必须清理中间态，否则故障会持续存在且看起来像"数据坏了"。

**连带收益**：三分类逻辑（已更新 / 已最新 / 需人工分叉 / 失败）让失败有了行动价值 ——
`evolver` 现在被正确判为 `ahead 115, behind 149 → 需人工 rebase/merge`，
而不是含糊的 `err`。**分叉绝不自动改写**（会丢本地未推提交）。

---

## R-HEAL-23：Python docstring 默认**不是** raw string —— 提交前必须编译校验 git blob

**本轮又踩（第 3 次同类事故，而且是我自己刚写完规则又犯）**：

1) 把 C 盘权威采集器收编入 git 时，我在模块 docstring 里插了一段说明，
   内含 `C:\Users\ericz\.openclaw\data-acquisition\data_collector.py`
   —— **在非 raw 的 docstring 里，`\U` 是非法转义** → `SyntaxError: (unicode error)
   'unicodeescape' codec can't decode bytes` → **文件根本 import 不了**，
   而我已经 commit + push，且 cron 的 message 刚改成指向它 → **下一次 20:00 必然失败**。

2) 写这条规则时，我又在 Python 脚本里用 `"""..."""` 包裹了含 `r"""` 的文本，
   结果**脚本自己**在解析期就 SyntaxError，连规则都没写进去。**连续三次踩同一个坑。**

### 为什么高频踩

- Python 的 `"""..."""` **默认不是 raw string**。
- `read_text()` 读进来的内容里只要有 `\X`（X 非合法转义）就会在 **import 时**才炸，
  **不是你写完的时候** —— 而 Windows 路径 `C:\Users\...` 恰好含 `\U`、`\t`（tab）。
- **更隐蔽的一种**：把含 `r"""` 的 Markdown 文本**嵌进 Python 源码字符串**时，
  内层 `"""` 会直接终止外层字符串 → 脚本在**解析期**就挂。

### 铁律（四条）

1. **模块 docstring 一律用 `r"""`**（只要里面有路径或正则）
2. **改完立刻 `compile(src, path, 'exec')`** —— 编译校验 < 0.1s，比 smoke test 快 100 倍
3. **提交后再校验 git 内版本**：
   ```python
   rc, o, e = run(['git', '-C', WS, 'show', 'HEAD:<file>'])
   compile(o, 'blob', 'exec')   # ← 专门抓「工作区改了但提交的是另一个版本」
   ```
   **第 3 步是我这次漏掉的**：工作区编译通过 ≠ 提交进 git 的那份能编译。
4. **不要把含代码片段的 Markdown 嵌进 Python 源码字符串** → 用 `write` 工具把内容落成
   `.md` 文件，脚本只做「读文件 + 追加」，彻底消除转义陷阱。

### 配套

把「编译校验」写进提交前的固定动作（任何 `.py` 变更后），不要依赖「我以为它能跑」。

### 同源事故索引（本项目已发生 3 次）

| # | 事故 | 根因 | 规则 |
|---|---|---|---|
| 1 | `skill_market_scan.py` 报 `SyntaxWarning: "\B" is an invalid escape sequence` | docstring 里 `D:\B166ER...` | R-HEAL-17 |
| 2 | `酒店供应链全景知识库.md` 整文件 1788 行 churn | `write_text()` 把 LF 译成 CRLF | R-HEAL-18 |
| 3 | 采集器 docstring 的 `\U` → 已推送的版本跑不起来 | docstring 非 raw | R-HEAL-23 |

**三次都是同一类根因的变体：Python 字符串/行尾的隐式行为没被显式约束。**
**结论**：凡涉及字符串字面量与文件字节，一律**显式**指定（`r` 前缀 / `newline=` / `read_bytes`），
不依赖任何隐式默认值。

---

## R-HEAL-24：投递通道必须**唯一** —— `announce` 与显式 `sessions_send` 互斥

**症状**：同一 cron runId 的报告，在主会话里**重复投递 5–8 次**
（实测 `run:425185a0` 8 次、`run:407654ce` 5 次、`run:231b0b55` 2 次），
每次内容完全相同 → 持续消耗 Eric 的上下文。

**根因（2026-10-25 取证确认，不是猜测）**：
- 7 个任务全部是 `delivery.mode = announce` + `bestEffort = true`，
  **同时** message 里又写着「用 sessions_send 发到 sessionKey=agent:main:main」
  → **同一份报告走两条路送达**
- **反证**：知识库月度更新 / SCM 季度 / 大乐透三个任务**原本就是 `delivery.mode = none`**，
  各自**只投递 1 次**；我把它们统一改成 `announce` 之后才开始重复
- **执行侧排除**：同一 runId 在 `automations runs` 里**只有 1 条执行记录**
  → 确认**不是重复执行**，是**重复投递**

**教训：修「投递不出去」时，不能只加通道，还要先确认已有几条通道。**
我当时看到 `mode=none` 就判定「送不出去」→ 直接加 announce，
**没检查 message 里已经有一条 sessions_send 路** → 变成双路。

**正确做法（本次修法）**：
```bash
# 保留 message 里的显式 sessions_send（它是已实证可送达的那条路），
# 关掉 runner 侧的 announce 回退 → 只剩一条路
openclaw automations edit <id> --clear-channel
openclaw automations edit <id> --no-best-effort-deliver
# 结果：delivery = {"mode":"none"}
```
**选哪条路的标准**：
| 场景 | 用哪条 |
|---|---|
| 已在 message 里写了 `sessions_send` | **只留 sessions_send**，`delivery.mode=none` |
| 没有显式投递指令，依赖 runner | 留 `announce`（但需确认有可路由的 channel） |
| 两者都有 | **必须删掉一个** —— 否则同内容双投 |

**注意**：`--best-effort-deliver` 隐含 `--announce`（CLI help 明写
"also implies --announce when used alone"）→ 想退回 `mode=none`
必须显式配 `--no-best-effort-deliver`，光删 `--best-effort-deliver` 不够。

**巡检命令**（一眼看出是否双路）：
```python
for aid in job_ids:
    d = json.loads(run([CLI, 'automations', 'get', aid]))
    has_send = 'sessions_send' in (d.get('payload') or {}).get('message', '')
    mode = (d.get('delivery') or {}).get('mode')
    if has_send and mode in ('announce', 'auto'):
        print('双路投递！', aid)
```

---

## R-HEAL-25：验证「内容是否完整」不要用布尔标记计数；「按标记数回滚」是破坏性动作

**本轮实战**：我为核对日记完整性，写了个脚本用 26 个**字符串标记**逐个 `in txt` 判断，
再按「命中数」挑「最全版本」并回滚。结果：

1. **假阴性**：文件里写的是千分位 `9,900`（逗号），我标记写的是 `9900` → 判成「缺失」，
   4 个关键数字被误报为丢失。**差点**为了修复一个不存在的问题，
   把已经正确的文件回滚到更旧的版本。
2. **回滚机制本身危险**：脚本逻辑是「谁的标记命中多就用谁覆盖工作区」。
   若当时工作区其实是正确的、只是标记写错，**这行代码会主动毁掉正确内容**。
3. **字符串标记还受格式影响**：千分位、全半角、`→` vs `->`、中英标点，
   任一不一致都会产生假阴性。

### 正确做法

**A. 核对完整性 → 列实际结构，不要布尔计数**
```python
for i, ln in enumerate(txt.splitlines(), 1):
    if ln.startswith('##'):
        print(i, ln)          # 眼睛直接看小节是否齐全
```
或者用**不易变**的硬标记（数字本身、专有名词、版本号），
且**同一数字要用文件里的真实写法**（`9,900` 就写 `'9,900'`）。

**B. 要不要回滚 → 先看被删了什么，再决定**
```python
rc, o, e = run(['git','-C',WS,'diff','HEAD~1','--', rel])   # 看被删的行
```
- 被删行 = **重复内容** → 回滚安全
- 被删行 = **独有内容** → 回滚就是数据丢失
**绝不能**用「标记命中数」当唯一判据去自动覆盖工作区。

**C. 回滚前先备份**
```python
shutil.copy2(path, path.with_suffix('.bak-' + ts))
```
（事故 A 我就是靠这个 + stash 才救回 105 KB 的。）

**D. 脚本自检**：任何会**写工作区**的脚本，先跑 `--dry-run` 并打印「打算做什么」，
确认后再执行；写完立刻 `git diff --stat` 看增删行数是否等于预期。

### 与已有规则的合并

- 写回前备份 + 三元组对账 → **R-HEAL-19**
- 旧版不得覆盖新版（除非超集校验）→ **R-HEAL-20**
- 恢复源全量枚举 + 如实报缺口 → **R-HEAL-21**
- 本条补的是：**「如何判断内容完整」** 与 **「自动回滚必须先看 diff」**

---

## 关联

- 《OpenClaw 配置与自动化踩坑 v1.0》：R-AUTO-01~08（配置层）
- 《市场分析与调研 v1.0》：R-市场-01 四级取数 SOP（多源交叉 = L1 信源矩阵环节）
- 《信源与数据获取》：R-信源-01 四级取数优先级
- Eric 铁律（2026-10-11 23:53）：报告/数据必须逐点标注年份、口径、信源、置信度四档；
  缺失标「未取得/推算/待补」；🟠🟠/🔴🔴 不得以确定语气对外

---

## R-HEAL-26：能力判定必须**同时看 summary 与 desc**，且短词一律加词边界

**本轮实测踩到 2 处假阴性**（与 R-HEAL-24 的「子串假阳性」同族，方向相反）：

| 误判 | 现象 | 根因 |
|---|---|---|
| rollinggo 系列「监控/提醒」判成 **NO** | 实际 summary 明写「低价监控提醒」「Price Monitoring + Alert」 | 我的探针**只扫 `description`（SKILL.md 全文），没扫 `summary`** → 而 summary 才是能力一句话摘要 |
| `nash-equilibrium`「外部依赖」误命中 `Key` | 命中的是 **"skillKey"** 里的 Key | 短词无词边界 → 又是子串假阳性 |

**铁律**
1. **能力判定 = summary（能力摘要）+ description（细节全文）两处都扫**，只扫一处必然漏
2. **英文短词一律加 `\b`**（`Key`/`API`/`alert`/`map`/`ota`…），中文不受影响
3. **判定结论要能自证**：每个 YES 都要附命中原文片段（我的探针已输出 `«命中词»`），便于人工复核
4. **版本号只认 manifest**（`tags.latest` / frontmatter `version`）：**search 结果不含版本**，
   用 search 的输出说「无版本号」会**误判**（本轮 4 条全被误判为无版本，实测全有版本）

**为什么值得单列一条**：这类误判会直接改变给 Eric 的建议（把「有版本、值得评估」说成「无版本、装不了」），
且**不会报错、只会悄悄给错结论** —— 与 R-HEAL-25「完整性要可机器读」是同一类风险。


---

## R-HEAL-27：改共享脚本前，先看「工作区是否已被别人改过」；整块替换 = 覆盖别人的变量定义

**本轮实测事故链**（2026-10-26 16:41-17:01，技能市场扫描器）：
1. 我要改 `toolbox/skill_market_scan.py` 的差分逻辑（单轮差分 → 累计 slug 池）
2. **cron 那轮的 agent 已先一步改了工作区里的同一文件**（引入 `_seen` / `true_new` 两个变量 +
   报告段 + 结果字段），但**还没提交**
3. 我用「按行号整块替换 253-283 行」改差分块 → **把它的变量定义覆盖掉了**，
   却保留了它写的**报告段和结果字段**（都在引用 `_seen` / `true_new`）
4. → `NameError: name 'true_new' is not defined`（行 447）
5. 更糟：我**第一次修的时候只补了 `POOL` 常量就提交推送了**（`7362dadd` / `42d3caa8`）
   → **连续两次把坏版本推到 master**，18:41 那轮 cron 必挂

**铁律**
1. **改任何「不是我创建的」文件前，先 `git status` + `git diff` 看工作区**。
   若工作区已有未提交改动 → **先读懂那些改动**（可能是并行 agent 的），再决定改法。
2. **整块替换（按行号/正则切片替换）= 高危**。优先用「精确文本替换」或**新增而非覆盖**。
   替换前必须确认被替换区间内**没有其他人的新增定义**。
3. **提交前必须端到端跑一次该脚本**（不是只做 `compile()`）——
   `compile()` 通过 ≠ 运行通过（本轮两次都是 compile 通过但运行炸）。
4. **「修 bug 的提交」必须是能独立运行的版本**。若修复依赖另一处未提交改动，
   就要么一起提交，要么先合并对方的改动 —— **不能把半成品推上 master**。
5. **坏版本已推的处置**：立刻接着推一个**跑通的**修复提交（不重写历史），
   并在报告里**如实说明推了坏版本、已修好**（不隐瞒）。

**与前 5 条的关系**（同一条主线：静默给错结论）
- R-HEAL-24 正则子串假阳性 → 判定逻辑给错结论
- R-HEAL-25 标记假阴性/自动回滚 → 状态判断给错结论
- R-HEAL-26 漏扫字段 + 短词假阳性 → 能力判定给错结论
- **R-HEAL-27 覆盖并行改动 → 直接把脚本改坏并推到 master**（从「结论错」升级到「**产物坏**」）

**为什么单列**：前 5 条都是「结论不准但产物是好的」，这条是**产物本身是坏的、且已进入主干**。
根因仍是同一个：**没有先看状态就动手改**。


---

## R-HEAL-28：解析/抽取类逻辑，**宁可留空，不可填错**（title/label/字段映射通则）

**本轮实测事故**（2026-10-26 22:00 采集轮，采集器自己标出）：
`hangyan` 标题映射 `title_mapped` 仅 **2/4**，把**正文片段**当成了图表标题。

**根因与两代修法（都只修了一半）**
1. 原逻辑：回溯窗口内取「**最后一个** `alt`」→ 该 alt 若不带标题后缀 → 错配。
2. 第一版修法：只认**带完整后缀**的 alt → 仍**二次错配**：
   固定 3000 字回溯窗口会把**上一张卡片**的 alt 带进来（后一张卡片若无带后缀 alt → 继承上一张的标题）。
3. 最终修法：**按卡片分段**（片段 = 上一个锚点结束 → 本锚点开始）+ 只认带后缀的 alt + **无匹配则留空**。

**通则（不限于标题）**
1. **「缺值」与「错值」不同级**：缺值会被下游发现并补采；错值会**静默污染**下游每一条结论。
   → 抽取不确定时**留空 + 显式打标**（如 `title_unmatched` / `delta_comparable=False`），
   **不要**用一个「看起来合理」的字符串去填。
2. **回溯/邻域取值必须界定边界**：固定字数窗口（`[-3000:0]`）在结构化 HTML 上**必然越界到邻居**。
   → 改用**结构分段**（上一个同类锚点 → 本锚点）或 DOM 父子关系。
3. **修法要能自证**：用夹具（fixture）构造「含错例」的 HTML，断言输出；
   并**同时打印旧逻辑输出做对照**（证明确实修好了、而不是换个错法）。
4. 抽取结果要**带可观测计数**（mapped / unmatched），让下一轮一眼看出是「采集缺失」还是「抽取失败」。

## R-HEAL-29：网络判据必须与实际动作**同栈**；Windows 上 git **不读**系统代理

**本轮实测事故**（2026-10-26 18:22 技能市场扫描）：
- 报告结论「evolver / open-design-skill neterr，建议人工排查代理/域名」→ **方向错**。
- 硬证据：裸 TCP 直连 github.com:443 **超时**，但 Python urllib 同一时刻 **HTTP 200**
  → 差异是 **urllib 读 Windows 注册表系统代理**（`ProxyEnable=1`、`127.0.0.1:7900`），**git 不读**。
- 更坑：修的过程中两次测出**相反结论**（19:05「直连不通、git 1.1s 成功」vs 19:1x「直连通、git 探针不通」）
  → 路由本身在抖，**唯一可靠路径 = 显式代理**。

**通则**
1. **预检必须与实际动作同栈**：用裸 socket 判「网络 OK」不代表 git/curl/pip 能用
   （各自有独立的代理/TLS/证书栈）。→ 预检就用**实际要用的那条命令**做一次最小探测。
2. **Windows 专项**：git/curl 默认**不读** WinINET 系统代理；Python urllib 会读。
   → 要让 git 走代理，显式 `-c http.proxy=… -c https.proxy=…`（代理地址从
   `urllib.request.getproxies()` 取，保证与 Python 侧一致）。
3. **「瞬时抖动」与「确定性故障」要分开**：实测同一条命令 1.1s 成功 / 21s 超时都出现过
   → neterr 应判为**瞬时抖动并重试一次**，而不是直接建议人工排查（会把 Eric 引去做无用功）。
4. **熔断连带 ≠ 该对象故障**：因网络熔断被跳过的项要**显式标注「连带，非该对象故障」**，
   否则报告会读成「大面积失败」，误导判断。
5. **不确定就取硬证据，不给方向性建议**：本轮若直接照抄报告建议「人工排查代理」，
   就是把一个 30 秒能修好的配置问题，升级成 Eric 的手工任务。


---

## R-HEAL-30：任何「判级/记分/算钱」的表，必须双重核对；**量级不可能 = 表错了，不是数据错了**

**本轮实测事故**（2026-10-26/27，大乐透 `dlt_check.py` 的 `PRIZE` 表）：
1. 旧表沿用 9 档奖级，且把 (2,0)/(1,1)/(1,0) 三个**非中奖**类也算中奖，另把若干档位错位一级。
2. 后果一：算出「单注任中奖 1/2（56.8 pct）」；后果二：算出固定奖 EV **15.66 元/2 元注 = 投入的 783 pct**。
3. 后果三（最严重）：**历史复盘出现幻觉赢**——tracker 记的「26118 +395元」「26119 +140元」在官方规则下不成立，
   成因是「只中 1 个前区号」被判成九等奖 5 元；而我此前把这些「战绩」当作真实战绩用于其它判断
   -> **基于错误数据的结论**。该表**从未报错**，只是安静地一直算错。

**铁律**
1. **规则类常量必须来自官方当期一手数据**（本次：体彩 sporttery API 92~116 期 `prizeLevelList`），
   **不许凭记忆写**——官方 2026-01-15 已改规则（9 档 -> 7 档），记忆里的表就是旧的。
2. **物理量级自洽性检查**（硬门禁）：
   - 中奖概率必须在 0~1 且与组合枚举一致；
   - EV 换算成「占投入百分比」后若 **>100 pct**（或与官方返奖率差一个数量级）-> **表的定义错了**，
     不是数据错了。官方返奖率 ~51 pct 是现成的校验锚点。
3. **算钱/记分的表改动后，必须重算历史记录**并显式标注「此前结论作废」——
   错的表会持续产出「幻觉赢」，而下游（战绩、策略、报告）会把它当真。
4. **规则变更要有切换点**：本次用「期号 26014（2026-02-02）起 7 档，之前 9 档」双表并存，
   而不是就地改表（就地改表会让历史复盘无法复现）。
5. **金额类数据优先取官方当期值**（本次：奖池>8亿时三至七等奖会临时升级 -> 硬编码金额必错）。

**为什么单列**：前几条（R-HEAL-24~29）都是「判定逻辑给错结论」；
本条升级为「**算钱的表错了 -> 直接改写账面战绩，且下游据此下的判断全部作废**」——
这是本系列至今影响最大的一次。根因仍是同一句：**没有对产物做独立校验**。

---

## R-HEAL-31：抓取失败**不得覆盖**上一次的有效状态；状态文件要有「失败留痕、不清空」的保护

**本轮实测事故**（2026-10-27 09:10）：我为验证复盘链路跑了一次 `dlt_check.py --no-update`，
恰逢三个源同时 SSL 失败 -> 脚本把 `dlt_check_last.json` 覆写成空壳（`issue=None` / `recent=0` / `sources=null`），
**上一次有效的最近 8 期开奖数据被抹掉** -> 下游复盘无数据可对，且我后续脚本直接 KeyError 崩掉。

**铁律**
1. **状态/缓存文件的写入必须先判成功**：抓取结果为空或 `issue` 缺失时，
   **不写主状态文件**，改写 `*.failed` 并打印显式告警。
2. **「跑一次验证脚本」也要考虑失败路径**：验证动作会改状态时，先备份状态再跑；
   本轮靠官方 API 缓存 + 500 双源重建才恢复。
3. **状态文件要能被外部重建**：本次用官方 API 92~116 期缓存 + 500 双源交叉把 `recent` 重建回来
   -> 说明「状态可从一手源重建」比「状态永不丢」更可靠，两者都要做。
4. **恢复动作要先查证再动手**：不要凭印象重写状态文件；先确认是「被清空」还是「本来就空」，
   并从一手源重建（本次重建后 head=26122、🟢🟢 2 源一致，与被清空前一致）。


---

## R-HEAL-32：**「取不到」必须记为未知（-1），不能记为 0**；且判据字段要认权威端点

**本轮实测事故**（2026-10-27，技能市场扫描的 `installs`）：
1. 扫描器读 `it.get('installs')` → 但 ClawHub **search API 根本不返回该字段**
   （`install` 对象只有 kind/reference/sourceUrl；`metrics` 只有 bookmarks/rolling60DayInstalls）
   → 恒为 0 → **THIN→FILLED 的门槛(installs≥3) 永远判不出来**，
   而报告显示的 installs 全部是 0，看着像「都没人用」，实际是「没查到」。
2. 我第一版修法：从 `install`/`metrics` 里猜字段名抽 installs → **自验证一致率仅 2/8**
   （hotel-price-finder 真值 29、hotel-booking-ai 真值 10，猜出来的都是 0）
   → **猜字段名 = 制造新的假数据**，比不修更坏（错值会被当结论用）。

**铁律**
1. **字段取不到 → 记 -1（未知），绝不记 0**。0 是「确认没有人用」，-1 是「没查到」，
   两者混同会让门槛判据**静默反向失效**。
2. **判据字段要认权威端点**：安装数/版本这类只有 manifest（`stats.installs`/`tags.latest`）有，
   search 摘要字段**不能拿来当判据**。
3. **修法必须自验证**：改完要拿权威端点逐个对照（本次 8 个样本 → 一致率 2/8 → 判定修法不可信并回退）。
   **宁可多花一次请求去对账，也不要让错值进入判据链。**
4. **并发 + 短超时**：串行逐个 18s 超时会让 409/超时候选吃光预算（45s 只补 4/46）；
   改 10 并发 + 8s 超时后同量候选可在预算内补齐。
5. **不要用自己草稿的正则去推翻生产结论**（本次我一度把 `booking-com-hotels` 误判成「选址分析 CORE」，
   它其实是酒店搜索工具）→ 判定口径**只有一个来源：生产定义**；草稿只用来提问题，不用来下结论。


---

## R-HEAL-33：判据类字段必须「权威端点 + 持久化缓存」；**状态翻转 = 采集链缺陷信号**，改动后必须双跑对比

**本轮实测事故**（2026-10-27，技能市场扫描的 `installs` 判据）：
1. `ClawHub search API` **不返回安装数** → 旧代码 `it.get('installs')` **恒为 0** →
   `THIN→FILLED` 门槛（installs≥3）**永远判不出来**（且报告显示「装0次」像真值）。
2. 改法一（现场逐个抓 manifest）→ 网络抖动导致**状态假翻转**（实测 `FILLED → THIN` 往返）。
   根因是「判据依赖实时网络」→ 同一份数据在不同时刻给出不同结论。
3. 改法二（批量列表接口）→ 覆盖的是「最近更新」技能，**目标候选不在页内** → 补数仍几乎全失败。
4. 改法三（我自己的探针）→ harness 传参个数错，**37/37 瞬时 TypeError**，得到「0/37」的**假阴性**；
   而真正的单请求实测是好的（`amap-lbs-skill` 装 233）→ **差点把好数据源判成坏**。
5. 最终解：**逐个 manifest 取真值 → 落持久缓存 → 判定只读缓存**（miss 才现场取并回写）。

**铁律**
1. **判据类字段**（安装数/版本/评分）只认**权威端点**（manifest/官方 API），
   摘要型接口（search）**不能当判据**。
2. **判据必须走缓存**：同一份事实不应因网络抖动而改变结论；
   现场抓只用于**首次填充缓存**，不用于每次判定。
3. **取不到 → 未知（-1 / 显示 ?）**，**绝不当 0**；「未查到」与「确认没人用」必须分开。
4. **「状态在两次运行间翻转」= 采集链有缺陷**，不是市场变了 → 改判据后**必须双跑对比**，
   且验证时**必须断言判据集合非空**（本轮我拿两个**空**状态对比，误判成「确定性通过 ✅」——
   **空集相等也是相等**，这是断言缺失导致的假阳性）。
5. **探针失败先怀疑自己的 harness**（参数个数、切片、编码），再怀疑数据源：
   本轮「37/37 全失败」是我传参错误，而数据源其实是好的 → **差一个断言就得出反向结论**。
6. **换判据口径后，必须重算历史结论**并显式标注「此前结论作废」
   （本轮：4 个缺口中 3 个由 THIN 变 FILLED，此前把 4 个都当「待自建」方向错了）。
