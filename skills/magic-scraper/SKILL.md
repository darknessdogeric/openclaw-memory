# magic-scraper · 结构化网页采集（技能）

> 触发场景：需要**结构化、可续跑、带字段校验**地把公开网页/API 抓成 JSONL/CSV 时用。
> 不适用：一次性读一两页网页（用 web_fetch 更省）；需要登录态的页面（用 chrome-user MCP，**不要**把凭证交给本工具）。

## 它补的是什么

我的既有工具解决「找到」与「读一页」；magic-scraper 解决「**成体系地采一批**」：
分页、字段级校验（`--required`）、总数核对（`--expected-total`）、断点续跑、覆盖率统计、
API 发现（OpenAPI/GraphQL/SOCRATA/Tableau）、可选浏览器渲染与 OCR、本地 stdio MCP。

## 安装位置与调用

```
CLI      D:\B166ER-openclaw\tools\magic-scraper\venv\Scripts\magic-scraper.exe
状态目录 %LOCALAPPDATA%\magic-scraper（可用 MAGIC_SCRAPER_DATA_DIR 覆盖）
手册     D:\B166ER-openclaw\tools\magic-scraper\RUNBOOK.md
体检     python toolbox/magic_scraper_check.py
```

## 复用命令模板

```powershell
$e = "D:\B166ER-openclaw\tools\magic-scraper\venv\Scripts\magic-scraper.exe"

# 列表抓取：选择器 + 分页 + 必填字段 + 总数核对
& $e scrape "https://站点/list" --render off --max-pages 5 `
  --row ".item" --field "title=.t" --field "url=.a" `
  --next-selector "li.next a" --required "title" --expected-total 200 `
  --out "D:\产业发展部\项目\XX\采集\run1"

# 站点地图 / API 发现
& $e discover "https://站点" --out "D:\out\map"
& $e apis "https://站点" --out "D:\out\apis"

# 离线读回
& $e read <run_id> --section records --limit 50
```

## 输出格式

- 控制台：一段 JSON（run_id / status / pages / populated / quality / coverage / sections / preview）
- 落盘：`--out` 下按 `站点_时间_哈希\` 建目录，含 `*.json`（全量记录）与 `*.csv`（表格）
- 状态目录另存 `records.jsonl` / `pages.jsonl` / `links.jsonl` / `text.jsonl` / `field_stats.jsonl` / `index.json`（含每节 sha256 与行数 receipt）

## 退出码（实测）

| rc | 含义 |
|---|---|
| 0 | 完全成功（站点抓尽） |
| 2 | 抓取成功但部分完成（`stop=page_limit` 或有 warnings） |
| 3 | 硬错误 |

## 实战补充（2026-12-26 · 文旅部公报采集验证）

1. **`scrape` 没有 `--allow-private`**（只有 `discover` / `apis` 有）→ 不能对 `127.0.0.1` 本地镜像抓取（会报 `status: failed`）。需要用本地已渲染 HTML 时，走「浏览器渲染存文件 → 本地脚本抽取」。
2. **JS 渲染的政府站**：`discover` 对它有效（文旅部实测 306 节点／521 边／645KB，产物含 `site-graph.json`／`api-catalog.json`／`site-map.html`）；但 `apis` 对该站无效（`api_operations=0`，列表是静态页）。
3. **数字被 HTML 拆行**：政府公文常见「2023年末」/「8253」/「家星级饭店」分三段 → 抽取前先做**去标签＋空白归一化**再匹配，否则正则全漏。
4. **URL 基准目录要核实**：同一条列表里的相对链接基准可能带多层目录（`/zfxxgkml/503/506/` → 拼成 `/zfxxgkml/tjxx/...`），拼错即 404；可用 `discover` 产物反查真实路径。
5. **发布年 ≠ 数据年**：公报按「数据年」命名但发布滞后（2020 年数据由 2021-07 发布）；数据年份必须从正文取（如「2023年末，全国共有…家」）。

## 浏览器层可用（2026-12-26 实测）

venv 内 playwright **1.58** + 复用本机已有 Chromium（145.0.7632.6）即可跑 `--render always`，**无需额外下载浏览器**（上游钉 1.61，实测 1.58 也能跑通其浏览器路径）。对 JS 渲染的政府站用 `--render always`；纯 HTTP 只能拿到页脚。

## 已知限制（血泪）

1. **Windows 必须打补丁**，否则每次 scrape 都 rc=3：`Cannot run scraper: Result file changed during read`。
   根因是上游 `_version()` 把 `os.fstat()` 与 `os.stat()` 的 `st_ctime_ns`（Windows 上是创建时间，两者在同一文件上会差几毫秒）直接比对，误判「文件被改」。
   修复脚本（幂等）：`python D:\B166ER-openclaw\tools\magic-scraper\apply_windows_fix.py`。
   **重装/升级后必须重跑**，否则补丁被覆盖。
2. **`--required` 写字段名，不写 `name=selector`**。README 示例 `--required author=.author` 会被判成「字段 `author=.author` 全缺失」；正确写法 `--required author`。
3. **状态目录含 cookie/会话/凭证且不加密**（SECURITY.md 自述）→ 严禁放集团登录态。
4. 中文站可直接抓：实测国家统计局首页抓回 138,536 bytes，中文标题正确解码，CSV/JSON 正常导出。
5. 依赖栈含 TLS/JA3 指纹伪装、浏览器指纹、CF 挑战绕过、Turnstile —— **默认不用**，只对公开允许抓取的目标使用。

## 合规红线

只对公开且允许抓取的目标用（政府/统计公开数据、上市公司公告、行业公开榜单）；
**不碰 STR / CoStar / OTA 付费内容，不绕反爬**。