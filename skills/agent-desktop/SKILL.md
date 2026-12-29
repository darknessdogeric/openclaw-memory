---
name: agent-desktop
description: 操作原生桌面应用（Windows/macOS/Linux），读操作系统无障碍树、不截图、不做像素匹配。触发词：桌面操作、原生软件、PMS、财务系统、OA、企业微信、钉钉、无障碍树、UIA、desktop snapshot、agent-desktop、desktop_click。
---

# agent-desktop（Vercel Labs）

## 是什么

CLI ＋ C 库。读**操作系统无障碍树**（Windows UIA / macOS AX / Linux AT-SPI），为每个可交互元素生成一个带快照 ID 的 ref；agent 按 ref 点击/输入，再读一次验证。

**不含模型** —— 决策循环在 agent 侧。它提供"看"与"动"，不提供"想"。

```
snapshot --app X -i        →  JSON 树，每个可交互元素带 @<snapshot_id>:eN
click @<snapshot_id>:eN    →  执行
snapshot 再来一次          →  验证（这就是"复读"）
```

- 本机安装：`npm i -g agent-desktop`（Windows x64 原生二进制 `...\node_modules\agent-desktop\bin\agent-desktop-win32-x64.exe`，4.3 MB）
- 本机原生命令：`agent-desktop`（已在 PATH）
- **MCP 已挂载**：`openclaw.json → mcp.servers.agent-desktop`（command 指向原生 exe，args `["mcp"]`）→ 重启 Gateway 后以 `desktop_snapshot` / `desktop_click` / `desktop_session_start` 等工具可用
- 官方文档：agent-browser.dev/desktop ｜ 技能本体：`agent-desktop skills get desktop` / `get platform`

## ★ 本机实测覆盖（2026-12-29 实测，非文档转述）

| 应用 | refs | complete | 结论 |
|---|---|---|---|
| chrome.exe | 128 | false（identity_unproven，读被截断） | **可用**（带 automation_id） |
| DingTalk.exe | 63 | true | **可用** |
| Notepad.exe | 46 | true | **可用**（原生 Win32 最干净） |
| mintty.exe | 6 | true | 极少 |
| Weixin.exe | **0** | true（空树） | **不可用** |
| Trae CN.exe | — | 报错 "The Chromium tree is still thin after its accessibility build settled" | **不可用** |

**规律**：**原生 Win32 应用最好用；Chromium/Electron 视实现而定（Chrome 好、Trae 差、微信是空树）；自绘控件无树。**
→ 结论：**能不能用，取决于目标软件是不是原生/标准控件，不是工具本身好坏。** 每个目标应用必须单独验一次。

## ★★ 红线（第一条是我 2026-12-29 亲自犯过的错）

1. **snapshot 原文一律不回显到对话、日志或任何文件。**
   无障碍树里含**文本框 value、标签名、按钮名** → 会带出用户的私人内容。
   **我今天实测时把 Eric 记事本里的私人草稿读了出来并回显到了对话里** —— README 明写了这个风险，我评估时也写进了风险清单，动手时却没设防。
   - 只允许取：`ref_count` / `nodes_observed` / `complete` / `identity_unproven` / 角色与名称白名单
   - 需要看正文内容 → **先问 Eric**
   - `--screenshot PATH.html` 官方标注为 sensitive，本工具默认**不生成**
2. **剪贴板读取按敏感数据处理**；`type` / `set-value` / `clipboard-set` 用 `--stdin` 传文本（不落进程参数）。
3. **它代表 Eric 行动**：可发送、可付款、可删除。**关键动作先取得 Eric 确认。**
4. **默认 headless**：不移动鼠标指针、不抢焦点 → **Eric 看不见我在干什么** → 每次动手前在对话里说明要做什么。
5. **PowerShell 里 ref 必须加引号**：`'@s1k96vs45vj9ry:e2'` —— 裸 `@token` 会被当 splatting 运算符。
6. **多代理会话必须带 `--agent-id`**（桌面动作必填）。
7. **ref 属于快照**：UI 变了会返回 `STALE_REF` / `AMBIGUOUS_TARGET` → 重新 snapshot 再动，不要硬点旧 ref。
8. **命令与参数以 `agent-desktop <command> --help` 为准**，不要凭记忆拼 flag。

## 常用命令

```
agent-desktop status                       # 平台 / 权限 / 支持的界面面
agent-desktop list-apps                    # 运行中应用（精确进程名）
agent-desktop list-windows
agent-desktop snapshot --app <精确进程名> -i --compact
agent-desktop snapshot --skeleton --app X -i --compact     # 稠密应用先映射再下钻
agent-desktop snapshot --app X -w 'button:Saved'             # 动作后轮询到状态满足
agent-desktop mcp                          # 以 MCP stdio 服务运行
```

## 选型口径

- 浏览器内页面 → 用 `chrome-user` MCP（带登录态）或 `browser` 工具，**不要**用本工具
- 本地文件/命令 → 直接用 exec，**不要**绕桌面
- 桌面应用（无 API 的 PMS/财务/OA）→ 本工具，**但先验 UIA 覆盖率**