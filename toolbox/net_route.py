# -*- coding: utf-8 -*-
"""联网与数据获取工具矩阵 · 路由器 v1.0

用法：
    python toolbox/net_route.py <目标类型>
    python toolbox/net_route.py --list
    python toolbox/net_route.py --selfcheck

目标类型见 TARGETS。输出：推荐链路（有序）＋ 首选/退路工具 ＋ 口径纪律 ＋ 本机验证状态。
"""
import json, os, shutil, subprocess, sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

TARGETS = {
    "static_html": {
        "适用": "公开网页、纯静态 HTML（政策正文、公告正文）",
        "链路": ["curl_cffi 直取（impersonate=chrome，TLS 指纹伪装）", "失败→httpx 重试", "失败→浏览器渲染后取 DOM"],
        "首选": "curl_cffi（venv: D:\\B166ER-openclaw\\tools\\magic-scraper\\venv）",
        "退路": "playwright（本机 chromium 145，venv 内 1.58 可用）",
        "纪律": "先判是否 JS 渲染：正文长度 < 2KB 或只有页脚 → 判为 JS 站，直接上浏览器",
        "已验证": "省文旅厅、省统计局、国家统计局 www 域 —— 全部 curl_cffi 直取成功",
    },
    "js_rendered": {
        "适用": "列表/正文由 JS 渲染（政府信息公开目录、公报列表）",
        "链路": ["playwright 渲染取 content()", "→ 抽取锚点与日期", "→ 落盘 HTML 存档"],
        "首选": "playwright（chromium 145，无需额外下载浏览器）",
        "退路": "magic-scraper scrape --render always",
        "纪律": "渲染后仍要留 HTML 存档（可溯源）；JS 分页要逐页翻，不许只取首页",
        "已验证": "文旅部公报目录、省级政策栏目 —— 渲染取 99 锚点成功",
    },
    "api_json": {
        "适用": "站点背后有 JSON 接口（统计库、开放平台）",
        "链路": ["discover/apis 探测接口", "→ 带浏览器 cookie 手工请求", "→ 参考接口参数拼装"],
        "首选": "magic-scraper discover + apis",
        "退路": "playwright 页面上下文 fetch（同源带 cookie）",
        "纪律": "接口被 WAF 挡时（403 UrlACL）不要反复撞；换域名/换入口，不要绕过访问控制",
        "已验证": "data.stats.gov.cn：首页 200、API 403 UrlACL（IPv6 出口），浏览器同挡 → 已放弃该入口",
    },
    "image_table": {
        "适用": "统计年鉴/公报里以图片承载的表格",
        "链路": ["目录 left.htm 用 gb18030 解码取表号", "→ 下载 html/Cxx-xx.jpg 原图", "→ 人工读图（PIL 裁切放大）两遍复核"],
        "首选": "人工读图（比装 OCR 更快更准）",
        "退路": "装 magic-scraper visual-ocr（rapidocr+onnxruntime）",
        "纪律": "读图必须两遍独立复核并把原图存档；无客房数等关键列时不得推算 RevPAR",
        "已验证": "中国统计年鉴2025 表17-3（31 地区全量），两遍复核一致",
    },
    "list_pagination": {
        "适用": "长列表要全量翻页（公报年度序列、政策清单）",
        "链路": ["先找栏目页 → 抽文章链接（要日期型特征）", "→ 逐条抓正文", "→ 缺页时用渲染兜底"],
        "首选": "curl_cffi + 自写抽取脚本",
        "退路": "playwright 渲染列表",
        "纪律": "文章链接无日期特征时不要硬猜 URL；先看栏目页真实结构（省局页脚可反查官网入口）",
        "已验证": "文旅部公报 2017-2025 序列、四川省公报 2023-2025",
    },
    "bulk_wide": {
        "适用": "几十个站点/多省批量（21 市州统计公报）",
        "链路": ["从权威入口反查官方域名（省局页脚）", "→ 批量 curl_cffi + 并发", "→ 失败分类：不可达/JS/结构异"],
        "首选": "自写批量脚本（venv + curl_cffi）",
        "退路": "magic-scraper discover 测绘后再逐站定制",
        "纪律": "必须输出**失败台账**（谁失败、为什么），而不是只报成功数；域名失效要标注需人工更新",
        "已验证": "21 市州成功 0/21 —— 失败台账已固化为可复现资产（成都市三站 412）",
    },
    "need_login": {
        "适用": "需登录态的页面（集团内部、会员页）",
        "链路": ["chrome-user MCP（复用日常 Chrome 登录态）", "→ 人工导出/截图", "→ 本地脚本解析"],
        "首选": "chrome-user MCP",
        "退路": "请对方导出文件",
        "纪律": "**禁止**把登录态 cookie 交给抓取工具的状态目录（不加密）；凭证不进任何采集件",
        "已验证": "chrome-user MCP 可用；magic-scraper 状态目录 SECURITY.md 自述不加密 → 严禁混用",
    },
    "paid_licensed": {
        "适用": "付费/授权商业数据（STR、CoStar、OTA 付费内容）",
        "链路": ["公开二次引用（发布方新闻稿、公开研报引用）", "→ 上市公司财报披露的同类指标（审计过）", "→ 采购/申请正式授权"],
        "首选": "公开可溯源替代口径",
        "退路": "正式采购（可审计、可进决策）",
        "纪律": "**不绕采付费授权数据**（付费墙即授权控制）；公开数据的反爬不属于此项；引用需标来源与置信档",
        "已验证": "政策：仅公开政务数据；付费数据的合法替代路径见上（财报口径优先）",
    },
    "local_kb": {
        "适用": "本地知识库检索与图谱定位",
        "链路": ["kb_search.py（字节级、秒级）", "→ 图谱仅用于关系型问题定位"],
        "首选": "toolbox/kb_search.py",
        "退路": "graphify query（慢，仅关系型问题）",
        "纪律": "图谱只定位不定案；结论必须回原文",
        "已验证": "2,586 文件 4.3 秒",
    },
}

CHECKS = [
    ("magic-scraper CLI", r"D:\B166ER-openclaw\tools\magic-scraper\venv\Scripts\magic-scraper.exe"),
    ("curl_cffi（venv）", r"D:\B166ER-openclaw\tools\magic-scraper\venv\Scripts\python.exe"),
    ("playwright（系统）", r"C:\Users\ericz\AppData\Local\Programs\Python\Python314\python.exe"),
    ("kb_search.py", r"D:\B166ER-openclaw\workspace\toolbox\kb_search.py"),
    ("Chrome（登录态）", r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]


def selfcheck():
    print("=== 本机工具可用性 ===")
    for name, p in CHECKS:
        ok = os.path.exists(p)
        print("  %-18s %s  %s" % (name, "OK " if ok else "MISS", p))
    pw = None
    try:
        r = subprocess.run([CHECKS[1][1], "-c",
                            "from playwright.sync_api import sync_playwright;"
                            "p=sync_playwright().start();b=p.chromium.launch();print(b.version);b.close();p.stop()"],
                           capture_output=True, timeout=120)
        pw = r.stdout.decode("utf-8", "replace").strip().splitlines()[-1] if r.returncode == 0 else None
    except Exception:
        pass
    print("  %-18s %s" % ("venv chromium", pw or "不可用"))


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("--list", "-l"):
        print("目标类型：")
        for k, v in TARGETS.items():
            print("  %-16s %s" % (k, v["适用"]))
        print("\n用法：python toolbox/net_route.py <目标类型> | --selfcheck")
    elif args[0] == "--selfcheck":
        selfcheck()
    else:
        t = TARGETS.get(args[0])
        if not t:
            print("未知目标类型：%s（用 --list 查看）" % args[0]); sys.exit(1)
        print("=== %s ===" % args[0])
        print("适用：", t["适用"])
        print("链路：")
        for i, s in enumerate(t["链路"], 1):
            print("   %d) %s" % (i, s))
        print("首选：", t["首选"])
        print("退路：", t["退路"])
        print("纪律：", t["纪律"])
        print("已验证：", t["已验证"])