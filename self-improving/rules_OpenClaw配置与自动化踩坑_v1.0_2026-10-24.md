# 规则：OpenClaw 配置与自动化踩坑（Windows 环境）

> 来源：Eric 2026-10-24（automation「B166ER-技能市场扫描」10 连败 timeout 修复实战）
> 状态：已生效（实战沉淀，非推断）
> 适用：Windows + OpenClaw + automation/cron + Python 子进程调用

## R-AUTO-01：Windows 下 CLI 入口必须是 `.cmd`，不是 `.ps1`

**症状**：`subprocess.run(['openclaw', ...])` / `subprocess.run(['clawhub', ...])` 报
`FileNotFoundError: [WinError 2] 系统找不到指定的文件`（但 PowerShell 里直接敲 `openclaw` 却能跑）。

**原因**：npm 安装的 CLI 同时生成 `xxx.ps1`（PowerShell 用）和 `xxx.cmd`（cmd/Python 用）。
`CreateProcess` 不会解析 `.ps1`；`subprocess` 直接用裸命令名时按 `PATHEXT` 找得到 `.cmd`，但**传绝对路径给 `.ps1` 就必然失败**。

**正确写法**：
```python
import os
from pathlib import Path
CLI = str(Path(os.environ['APPDATA']) / 'npm' / 'openclaw.cmd')   # .cmd，不是 .ps1
subprocess.run([CLI, 'automations', 'list'])
```
**判断口诀**：Python 调不动某个在 PowerShell 里能跑的 CLI → 换成 `.cmd` shim。

---

## R-AUTO-02：`--message`（或任何 argv）含换行会截断后续参数

**症状**：`openclaw automations edit <id> --message "<多行文本>" --timeout-seconds 900`
执行后 → message 只存了**第一行**，且 `--timeout-seconds` / `--announce` 等**后续 flag 被静默吞掉**（不报错）。

**原因**：Windows CreateProcess 把 argv 拼成单行命令行，含 `\n` 的引号参数会被
Node 的 argv 解析在首个换行处截断。

**正确做法**：
1. **message 写成单行**，详细内容指向脚本文件（口径写在脚本顶部注释里）
2. **参数分次下发**：每次 `edit` 只带 1 个维度（`--message` / `--timeout-seconds` / `--announce` 分开调）
3. 改完**必须 `automations get` 回读核验**，不能信 rc=0

---

## R-AUTO-03：`subprocess` 超时 ≠ 子进程已结束（Windows 管道死锁）

**症状**：`subprocess.run(..., capture_output=True, timeout=20)` 已超时，
但外层 `communicate(timeout=N)` **永久阻塞**，脚本看起来"卡死"。

**原因**：`.cmd` → `cmd.exe` → `node.exe` 的**孙进程仍持有 stdout 管道句柄**，
即使父进程已被杀掉，管道不 EOF，`communicate()` 就一直等。

**正确做法（模板）**：
```python
def run(cmd, timeout):
    with tempfile.TemporaryFile('w+b') as tf:
        try:
            p = subprocess.Popen(cmd, stdout=tf, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL,
                                 creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        except Exception as e:
            return -2, '', str(e)
        try:
            p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(['taskkill','/PID',str(p.pid),'/T','/F'], capture_output=True)
            try: p.wait(timeout=8)
            except Exception: pass
            return -1, '', 'TIMEOUT'
        tf.seek(0)
        return p.returncode, tf.read().decode('utf-8','replace'), ''
```
**要点**：① stdout 走**临时文件**不走管道 ② 超时时 `taskkill /T` **杀整棵进程树**。

---

## R-AUTO-04：automation 手动 `run` 是「入队」不是「执行完」

**症状**：`openclaw automations run <id> --expect-final` 返回
`{"ok": true, "enqueued": true, "runId": "manual:..."}`，耗时 10 秒 —— **但任务还没跑**。
此时立刻 `automations get` 读到的是**上一次失败的旧状态**（旧 lastRunAtMs / 旧 lastStatus），
会误判成"修复无效"。

**正确做法**：轮询到 `lastRunAtMs` **变化**且 `lastStatus ∈ {ok, error, skipped}` 才算落终态。
建议等待上限 = `timeoutSeconds` × 1.2。

---

## R-AUTO-05：automation payload 里的 `cd` 路径必须先核实

**症状**：任务 10 连败，日志显示 `cron: job execution timed out (last phase: tool-execution-started)`。

**真因**：payload 第一行 `cd C:\Users\ericz\.openclaw\workspace` —— 该目录**存在但只有 2 个子目录**，
而真实工作区是 `D:\B166ER-OpenClaw\workspace`（116 个子目录）。
→ 相对路径 `skills/`、`memory/xxx.md` **全部落到空壳目录**；agent 找不到文件 → 反复探索 → 吃光预算。

**排查命令**：
```powershell
foreach ($p in @('C:\Users\ericz\.openclaw\workspace','D:\B166ER-OpenClaw\workspace')) {
  "{0} subdirs={1}" -f $p, (Get-ChildItem $p -Directory -Force | Measure-Object).Count
}
```
**铁律**：写任何 payload 前，先确认工作区真实路径 + 子目录数量；C 盘可能是映射盘。

---

## R-AUTO-06：`timeoutSeconds` 按「实测最坏耗时 × 3–5 倍」设，不按直觉

| 阶段 | 原值 | 实测最坏 | 建议 |
|---|---|---|---|
| 旧 agentTurn（npx clawhub + 空 query + 遍历 skills/ + git pull）| 180s | 190s+ 超时 | — |
| 新确定性脚本（2 查询 × 15s + 8 仓 × 20s）| 180s | 68–83s | **900s** |

**原则**：脚本内部**每个外部调用都有硬超时 + 总预算**，外层 `timeoutSeconds` 留 3–5 倍余量。

---

## R-AUTO-07：纯机械任务改用确定性脚本，别用 agentTurn

**判断标准**：任务若满足「检索 → 比对 → 批量更新 → 写文件 → 汇报」，就是**机械任务**。

**改法**：
1. 写成 Python 脚本（自含硬超时、自带日志、结构化输出）
2. automation 的 message 改成「**只跑这一条命令**，把 stdout 原样回报」
3. 好处：省 token、无 LLM 漂移、**不会因模型自由发挥而超时**、结果可复现

**实测对比**：agentTurn 190s+ 超时 → 脚本 68–83s 稳定完成。

---

## R-AUTO-08：清孤儿进程用 `tasklist`/`taskkill`，别用 `wmic`

`wmic` 在新版 Windows 已移除（`FileNotFoundError: [WinError 2]`）。
替代：`Get-CimInstance Win32_Process`（PowerShell）或 Python `psutil`；
判存活用 `tasklist /FI "PID eq <n>"`。

---

## R-AUTO-09：定时任务必须配「缺席检测」，不只是「在场检测」

**来源**：2026-10-26 月度复盘。9/26 的「B166ER-月度自动复盘」cron **静默失败**——无运行记录、无告警、无退出码可见，缺口直到 10/26 复盘才被发现。期间间隔整整一个月。

**根因**：机制只验证「执行时是否正常」，不验证「是否按时执行了」。任务不跑 = 一切静默 = 以为一切正常。

**规则**：
1. **周期性产出类任务**（月报 / 周报 / 体检 / 索引）必须配一个**独立的存在性校验脚本**，校验「本周期产物是否落盘」：
   - 脚本 `toolbox/monthly_review_check.py`（2026-10-26 落地）——校验当前月 + 上一月产物存在性，缺月 **退出码 1** + 输出补做指引
   - 退出码非 0 = 任务链断了，不是「任务失败」
2. **校验脚本本身要能区分两种空**：
   - 文件不存在 → 未执行
   - 文件存在但 0 字节 → 执行了但写空了（同样是坏）
3. **补做比发现更重要**：发现缺月后当次就要补记，而不是只记一笔「下月修」。

**延伸（待办）**：校验脚本只解决「发现」，还缺「告警」——缺月时需**主动推送**到 Eric，而非仅退出码。

**通用化**：任何「每月/每周应产出 X」的机制，X 的存在性必须有一个**独立于产出链本身**的校验路径。否则产出链断 = 静默 = 假装正常。

---

## 关联

- 《市场分析与调研 v1.0》：R-市场-01 四级取数 SOP（本次 clawhub 即 L1 信源矩阵环节）
- 《信源与数据获取》：R-信源-01 四级取数优先级
- 信源矩阵 v1.1 §4 标准执行清单：本次修复对应清单第 2 步「信源审计」与第 4 步「输出前门控」
---

## R-AUTO-10：trigger evaluation 只有 30 秒预算 —— 禁止在 trigger 里启子进程

**来源**：Eric 2026-11-17（自进化链路重建，缺席告警任务实测）
**状态**：已生效（实战沉淀，非推断）

**症状**：条件触发脚本每次评估都 `cron trigger evaluation timed out`，但脚本逻辑本身完全正确（`triggerState` 里 `checkedAt`／`lastSeen`／`ageDays` 全部正确持久化）。

**真因（易误判）**：★ **不是子进程慢**。实测 Python 冷启动仅 **0.15 秒**、`import` 段 0.01 秒 —— 慢的是 **`exec` 在 trigger 沙箱里的启动开销**，它要付掉 30 秒预算的大头。
**文档规定**：trigger evaluation 每次 **30 秒 wall-clock ＋ 5 次 tool call 上限**；且 **"Fire on failures/timeouts too"** —— **超时同样会触发 payload**。

**★ 最危险的后果**：一个每 30 秒评估一次的 watcher，若每次都超时，等于 **每 30 秒空烧一次 agent turn**，而运行历史里看不出问题（fire:false 不写 run history，只有 error）。

**正确做法（零子进程范式）**：
1. **产出链写一个极小状态文件**（如 `~/self-improving/eval/.last_scan.json`，只存 date/ts/status/exit/ok）
2. **trigger 只做 `read` ＋ 纯 JS 判断**，不启任何进程
3. 文件读不到 → **立即 fire**（沉默即"看起来健康"实则已坏）

**判据**：trigger 里出现 `exec`／`spawn`／`python`／`node` → 一律重写为 read-only。

---

## R-AUTO-11：没有配置任何 channel 时，`announce` 投递必然被阻塞 —— 改落回会话

**来源**：Eric 2026-11-17（同一个事故的第二次复现）
**状态**：已生效（实战沉淀，非推断）

**症状**：任务建成即报
```
deliveryPreview: announce -> last → no route, will be blocked:
Channel is required (no configured channels detected).
```
`openclaw channels list` 直接失败；`--session current` 被 CLI **静默忽略**（回读仍是 `isolated`）；`--clear-channel` 后 delivery 变 `mode: announce` 但仍无路由。

**★ 这与 2026-10-08 记录的是同一个病**：**"5 cron delivery 失败 ＋ 2 cron disabled → 任务实体跑完但 Eric 一份报告都看不到，知识产出 = 数据垃圾。"**

**正确做法**：
1. **产出型任务** → `delivery: none` ＋ 结果写文件（`--no-deliver`）→ 不依赖任何 channel
2. **必须让人看到的告警** → `--session session:<目标会话 key>` ＋ `agentTurn` payload，结果落在那个会话里
   - 目标 key 从 Runtime 的 `sessionKey` 取（如 `agent:main:dashboard:<uuid>`）
   - ⚠️ `--session current` 在 cron 场景**不可用**（静默忽略），**必须写显式 key**
3. **本机现状**：**没有任何 channel**（`channels list` 失败）。故**当前所有对外推送能力为零** —— 以后要真正推送到手机/桌面，必须先 `openclaw channels add` 配一个账号。

**★ 判据**：建完 automation **必须回读 `deliveryPreview`**。若出现 `no route / will be blocked`，**这个任务的产出你看不到** —— 等于没建。

---

## R-AUTO-12：多 agent 配置下，`automations add` 必须显式 `--agent`

**来源**：Eric 2026-11-17
**状态**：已生效（实战沉淀，非推断）

**症状**：
```
invalid cron.add params: Multiple agents are configured, but this operation has no explicit owner.
Select an agent explicitly; CLI callers can pass --agent <id>
```
**正确做法**：所有 `automations add/edit` 一律带 `--agent main`。

---

## R-AUTO-13：Windows 下 `--command-argv` 的 JSON 会被 PowerShell 吃引号 —— 改用 `--script`

**来源**：Eric 2026-11-17
**状态**：已生效（实战沉淀，非推断）

**症状**：`--command-argv '["C:\path\python.exe","D:\path\x.py"]'` → `must be a JSON array of strings`。
**根因**：PowerShell 传参时把 JSON 里的双引号吃掉；`--%` 停止解析也解决不了（JSON 本身需要双引号）。

**正确做法（按优先级）**：
1. **`--script <file.js>`**（首选）→ 走 code-mode 执行器，**不经 shell**，Windows 零引号问题
2. `--command <shell>` → 内部存成 `["sh","-lc",shell]`，**Windows 上慎用**
3. 若必须用 `--command-argv`，在 **Python 里用 `subprocess.list2cmdline`** 生成并传参

---

## R-AUTO-14：`automations run` 是「入队」不是「跑完」，且可能返回 already-running

**来源**：Eric 2026-11-17（承接 R-AUTO-04 的补充）
**状态**：已生效（实战沉淀，非推断）

**症状**：强制跑返回
```
{"ok": true, "ran": false, "reason": "already-running", "processInstanceId": "..."}
```
上一个强制跑**卡住未回收**（`runningAtMs` 停在 20 分钟前），新请求直接被拒。

**正确做法**：
1. 强制跑后**轮询 `lastRunAtMs` 变化 ＋ `lastStatus ∈ {ok,error,skipped}`** 才算落终态（R-AUTO-04）
2. 遇 `already-running` → **先 `automations rm` 再重建**（`rm` 会带 `activeRunCancellationRequested`），**不要干等**
3. **建临时探针务必设短间隔 ＋ 验完立刻删**：trigger 超时会 fire payload，30 秒探针 = 每 30 秒烧一次 agent turn
4. ⚠️ **改 trigger / 改 session 后回读 `configRevision` 与 `trigger.script` 正文**，确认改动真的落盘（`--session current` 会被静默忽略，回读才发现）

---

## 关联

- R-AUTO-09（缺席检测）—— **本文件 R-AUTO-10/11 是它的实现与落地：产出链与告警链分离，且告警必须有可达投递**
