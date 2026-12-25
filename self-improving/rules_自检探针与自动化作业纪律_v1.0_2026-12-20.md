# 自检探针与自动化作业纪律 v1.0

**立规日期**　2026-12-20
**触发**　C99 抓出图谱同步作业仍是阻塞式 --sync；追查发现 12-19 记在 MEMORY.md 的"已改为 --sync-bg"从未落到磁盘，且自检探针在 CLI 慢时会读旧快照持续报假红。

---

## R-AU-01　"已修"必须有一次实时回读

写进记忆层的"已修 / 已改 / 已生效"，**必须留一次针对磁盘或服务状态的实时回读验证**。记忆层与磁盘会不一致，**不一致时以磁盘为准**。

**验证方式**：改完立刻回读目标状态（作业的实时 argv、文件的当前内容、服务返回的当前值），把回读结果一并记入记忆层，附时间戳。

**反面案例**：2026-12-19 记录"cron payload 改为 --sync-bg"，2026-12-20 实测 argv 仍是 --sync。该探针（不在常规自检路径上）当天才把假记录暴露出来。

## R-AU-02　OpenClaw CLI 只有一个入口

本机存在两个 openclaw 可执行入口：
- `C:\Users\ericz\AppData\Roaming\npm\openclaw.cmd`（全局安装版，**自检探针用这个**）
- `D:\B166ER-openclaw\tmp\agent-cli\openclaw.CMD`（临时版，**改它等于改另一个实例**）

**改自动化作业、配置等任何持久状态时，必须用与探针相同的入口**，否则改的是一个临时实例，缓存刷新后读出来仍是旧值。

**参数传参注意**：PowerShell 直接传 JSON 数组会被拆坏（报 "must be a JSON array of strings"）。**用 Python subprocess 直接传 argv 数组**，不经 shell 转义。

## R-AU-03　探针读旧快照时不得报 FAIL

`toolbox/selfcheck.py` 的 `_automations_jobs()` 在 CLI 20 秒未返回时回退到缓存快照 `.tmp/automations_list_cache.json`。**用几小时前的快照判定并报 FAIL，是假红。**

**处置原则**：
- 快照在有效期内（建议 30 分钟）→ 正常判定，FAIL 就是真问题；
- 快照过期且 CLI 不可用 → 明确标注"快照过期，已跳过"，**不报 FAIL**；
- 改完作业后必须**手动刷新一次快照**（用同一 CLI 入口、subprocess 抓 stdout 写回缓存），再复跑探针确认。

**配套**：跑自检前确认没有后台重建在跑（graphify 与 kb_graph_sync --sync-bg），否则自检耗时不可信，单条断言可吃掉整个预算（见 rules_交付前自检与断言执行纪律）。

---

*规则待人工验证。验证方式：下一次改动自动化作业后，用 npm 版 CLI 回读 argv 与探针复跑结果双向一致。*
