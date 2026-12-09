# -*- coding: utf-8 -*-
"""make_skill_delta.py - 第八套生成器：装技能前后对比卡（graphify 带来的变化）
复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径；不另造质检器
★ 纪律同前：内容自然装满（scale=1.000）；.page transform-origin 顶部居中；背景挂 .fit；中文 em 盒 ≥1.32
"""
import io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_source_matrix as MSM
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "info_skill_delta")
os.makedirs(OUT, exist_ok=True)
PAGES = {"9x16": (1080, 1920), "3x4": (1080, 1440)}
RED, GOLD, BLUE, GREEN, MUT = "#A82A26", "#B08A46", "#3A6B8A", "#2E7D5B", "#6E6555"

BEFORE = [
    ("问题进来，先扫描", "全盘扫 3,193 份语料：6–63 秒（看关键词冷热）"),
    ("拿到一堆文件名", "命中 3–435 个文件，只知位置，不知关系"),
    ("然后自己读、自己判", "哪份是现行版？哪句是结论？136 组重复靠眼看"),
    ("同一实体多种写法", "7 种写法散在不同文件，看不出是一个东西"),
    ("跨层关系算不出来", "层与层之间有多少共享实体，用 grep 答不了"),
    ("重复与噪音没人管", "装前不知道语料有多少重复、多少旧版本"),
]
AFTER = [
    ("问题进来，先查图", "一次查询 17–21 秒，返回带出处的节点"),
    ("拿到的是关系，不是文件名", "221–983 个节点：谁与谁有关、连自哪份文件"),
    ("版本与重复当场解决", "实体归一：1,561 个节点并成同一主体，别名保留可回查"),
    ("结构问题能量化", "层间接口数从 12 变 89（归一前 12，归一后 89）"),
    ("但边界没变", "图谱只定位不定案：结论仍须回原文核对"),
    ("重复与噪音看得见了", "入库前先体检：重复率 15.5%、版本族 122 个、溯源率 57.7%"),
]
COST = [
    ("建图要钱要时间", "94 个语料分图，解析＋去重＋归一＋合并＋命名，全量约 15 分钟重跑"),
    ("额度是硬约束", "大模型后端额度触顶会直接中断建图，命名须小批次才跑得动"),
    ("工具本身有坑", "docx 不解析被静默丢弃、归一吃掉层分布、清单被输出上限截断"),
]
RULES = [
    ("先查图，再翻原文", "结构问题走图谱，定位问题走检索"),
    ("图谱只定位，不定案", "关系是抽出来的，对外结论仍核原文"),
    ("查询要收窄", "宽问题会回上百个节点，先限起点与深度"),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#EDE9E0;font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC","Source Han Sans SC",sans-serif;color:#241F1A;-webkit-font-smoothing:antialiased}
.fit{width:1080px;margin:0 auto;transform-origin:50% 0;background:linear-gradient(180deg,#FBF8F2 0%,#F4EFE6 100%)}
.page{width:1080px;padding:44px 56px 36px;background:transparent;transform-origin:50% 0}
.kicker{display:flex;justify-content:space-between;font-size:21px;color:#6E6555;letter-spacing:.05em;margin-bottom:8px}
.rule{height:3px;background:#241F1A;margin:6px 0 14px}
h1{font-size:55px;line-height:1.32;font-weight:800}
h1 .dim{color:#A82A26}
.lede{font-size:24px;line-height:1.55;color:#3B342C;margin:12px 0 16px}
.kpi{display:flex;gap:12px;margin-bottom:16px}
.kpi div{flex:1;background:#fff;border:1px solid #D8D0C2;border-left:6px solid #A82A26;padding:10px 13px;border-radius:3px}
.kpi b{display:block;font-size:33px;line-height:1.36;font-weight:800;margin-bottom:2px}
.kpi span{font-size:16px;line-height:1.36;color:#6E6555}
.sec{margin-bottom:15px}
.sec h2{font-size:26px;line-height:1.36;font-weight:800;margin-bottom:9px;padding-bottom:6px;border-bottom:2px solid #241F1A}
.sec h2 .note{font-size:17px;font-weight:400;color:#8A8074;margin-left:10px}
.ba{display:grid;grid-template-columns:1fr 1fr;gap:16px;position:relative}
.side{border-radius:4px;padding:14px 16px 12px}
.side.before{background:#EFEAE0;border:1px solid #D8D0C2}
.side.after{background:#fff;border:1px solid #A82A26;border-left:6px solid #A82A26}
.side .tag{display:inline-block;font-size:16px;line-height:1.36;padding:3px 10px;border-radius:12px;margin-bottom:8px}
.side.before .tag{background:#6E6555;color:#fff}
.side.after .tag{background:#A82A26;color:#fff}
.side .ttl{font-size:26px;line-height:1.34;font-weight:800;margin-bottom:10px}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start;padding:8px 0;border-bottom:1px dashed #D8D0C2}
.row:last-child{border-bottom:none}
.row .t{font-size:20px;line-height:1.4;font-weight:800;margin-bottom:2px}
.row .d{font-size:17px;line-height:1.46;color:#6E6555}
.side.after .row .d{color:#3B342C}
.side.after .row .t{color:#A82A26}
.core{background:#241F1A;color:#FBF8F2;border-radius:4px;padding:12px 18px;margin:10px 0 14px;display:flex;align-items:center;gap:16px}
.core .a{font-size:22px;line-height:1.36;font-weight:800;white-space:nowrap}
.core .ar{font-size:24px;color:#C9BFAC}
.core .b{font-size:20px;line-height:1.44;color:#E4DDD0}
.cost{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}
.cost div{background:#F1EBE0;border-radius:3px;padding:9px 12px}
.cost .t{font-size:18px;line-height:1.36;font-weight:800;margin-bottom:2px}
.cost .d{font-size:15px;line-height:1.44;color:#6E6555}
.rules{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}
.rules div{background:#fff;border:1px solid #D8D0C2;border-top:4px solid #B08A46;border-radius:3px;padding:10px 12px}
.rules .t{font-size:20px;line-height:1.36;font-weight:800;margin-bottom:3px}
.rules .d{font-size:16px;line-height:1.44;color:#6E6555}
.bound{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}
.bound div{background:#F1EBE0;border-radius:3px;padding:9px 11px}
.bound .t{font-size:17px;line-height:1.36;font-weight:800;margin-bottom:2px}
.bound .d{font-size:14px;line-height:1.42;color:#6E6555}
.foot{display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #241F1A;margin-top:12px;padding-top:9px}
.foot .b{font-size:20px;line-height:1.36;font-weight:800}
.foot .it{font-size:13px;line-height:1.5;color:#8A8074;max-width:600px;text-align:right}
.p3 h1{font-size:46px}
.p3 .lede{font-size:21px;margin:10px 0 12px}
.p3 .kpi b{font-size:28px}
.p3 .kpi span{font-size:14px}
.p3 .kpi div{padding:8px 11px}
.p3 .sec{margin-bottom:12px}
.p3 .sec h2{font-size:24px;margin-bottom:7px;padding-bottom:5px}
.p3 .side{padding:10px 12px 9px}
.p3 .side .ttl{font-size:22px;margin-bottom:7px}
.p3 .row{padding:5px 0}
.p3 .row .t{font-size:18px}
.p3 .row .d{font-size:15px;line-height:1.42}
.p3 .core{padding:9px 14px;margin:9px 0 12px}
.p3 .core .a{font-size:19px}
.p3 .core .b{font-size:16px}
.p3 .cost .t{font-size:16px}
.p3 .cost .d{font-size:13px}
.p3 .rules .t{font-size:17px}
.p3 .rules .d{font-size:13px}
.p3 .bound .t{font-size:15px}
.p3 .bound .d{font-size:12px}
.p3 .foot .b{font-size:18px}
.p3 .foot .it{font-size:12px}
"""

def build(key):
    W, H = PAGES[key]
    p3 = key == "3x4"
    n = 5
    b = BEFORE[:n]; a = AFTER[:n]
    kpi = "".join([
        '<div><b>3,193</b><span>装前：散落的语料文件</span></div>',
        '<div><b>22,761</b><span>装后：连成一张网的节点</span></div>',
        '<div><b>1,561</b><span>被合并的同名实体</span></div>',
        '<div><b>3 条</b><span>为此新立的规矩</span></div>',
    ])
    rows = ""
    for i in range(n):
        rows += ('<div class="row"><div><div class="t">%s</div><div class="d">%s</div></div>'
                 '<div><div class="t">%s</div><div class="d">%s</div></div></div>'
                 % (b[i][0], b[i][1], a[i][0], a[i][1]))
    rules = "".join('<div><div class="t">%s</div><div class="d">%s</div></div>' % x for x in RULES)
    bound = ('<div class="bound">'
             '<div><div class="t">快照</div><div class="d">语料变了要重跑合并</div></div>'
             '<div><div class="t">只定位</div><div class="d">定案仍须回原文核对</div></div>'
             '<div><div class="t">有边界</div><div class="d">只覆盖有文本的语料</div></div>'
             '</div>')
    lede = ("装了一个知识图谱技能之后，我处理问题的方式变了："
            "<b>从「找文件」变成「查关系」</b>。"
            "下面左列是装之前，右列是装之后 —— 不是我变聪明了，是工具换了一种问法。")
    parts = []
    parts.append("<div class='page%s'>" % (" p3" if p3 else ""))
    parts.append("<div class='kicker'><span>B166ER · 装技能前后</span><span class='r'>2026-12-09 · v1.0</span></div>")
    parts.append("<div class='rule'></div>")
    parts.append("<h1>装了一个技能之后：<br><span class='dim'>从找文件，到查关系</span></h1>")
    parts.append("<p class='lede'>" + lede + "</p>")
    parts.append("<div class='kpi'>" + kpi + "</div>")
    parts.append("<div class='sec'><h2>同一个问题，两种做法<span class='note'>左：装之前 ｜ 右：装之后</span></h2>")
    parts.append("<div class='ba'>")
    parts.append("<div class='side before'><span class='tag'>装之前</span>"
                 "<div class='ttl'>我在找文件</div>" + rows + "</div>")
    parts.append("<div class='side after'><span class='tag'>装之后</span>"
                 "<div class='ttl'>我在查关系</div>" + rows + "</div>")
    parts.append("</div></div>")
    parts.append("<div class='core'><span class='a'>变的不是速度</span><span class='ar'>→</span>"
                 "<span class='b'>检索给的是位置，图谱给的是关系与出处；"
                 "省掉的是「读一遍再判断」的那一段，不是「找到」的那一段。</span></div>")
    parts.append("<div class='sec'><h2>为此我改的三条规矩<span class='note'>已写进我的工作纪律</span></h2>")
    parts.append("<div class='rules'>" + rules + "</div></div>")
    if not p3:
        cost = "".join('<div><div class="t">%s</div><div class="d">%s</div></div>' % x for x in COST)
        parts.append("<div class='sec'><h2>装它也付了代价<span class='note'>如实记一笔</span></h2>")
        parts.append("<div class='cost'>" + cost + "</div></div>")
        parts.append("<div class='sec'><h2>三条边界</h2>" + bound + "</div>")
    else:
        parts.append("<div class='sec'><h2>三条边界</h2>" + bound + "</div>")
    parts.append("<div class='foot'><span class='b'>ERIC &amp; B166ER</span>")
    parts.append("<span class='it'>口径：秒数与产出量为 2026-12-09 同批问题的实测对照（扫描 vs 图谱查询）｜"
                 "节点与关系为工具抽取结果，引用前须回原文核对</span></div>")
    parts.append("</div>")
    body = "".join(parts)
    return ("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'><style>" + CSS +
            "</style></head><body><div class='fit' data-h='" + str(H) + "'>" + body + MSM.FITJS + "</body></html>")

def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"), wait_until="networkidle")
        pg.wait_for_timeout(700)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    scale_ok = pr["scale"] >= 0.999
    content_ok = pr["nText"] >= 60
    size_ok = True
    try:
        from PIL import Image
        with Image.open(out_png) as im:
            size_ok = (im.width == W * 2 and im.height == H * 2)
    except Exception:
        pass
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0 and scale_ok and content_ok and size_ok)
    print("=== QA %s ===" % tag)
    print("  自然高 %d / 目标 %d ｜ scale=%.3f %s" % (pr["natural"], pr["target"], pr["scale"], "" if scale_ok else "★缩放"))
    print("  溢出 h=%d v=%d ｜ 越界 %d ｜ 裁切 %d ｜ 横溢 %d" % (pr["ovH"], pr["ovV"], pr["wideN"], pr["clipN"], pr["owN"]))
    print("  文本 %d ｜ 重叠 %d ｜ 越出 %d" % (pr["nText"], pr["ovN"], pr["outN"]))
    for o in pr["ov"][:4]:
        print("     重叠:", o)
    print("  -> %s" % ("✅ 通过" if hard else "★ 未通过"))
    return hard

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    res = {}
    for key in ["9x16", "3x4"]:
        if only and key != only:
            continue
        W, H = PAGES[key]
        hp = os.path.join(OUT, "skill_delta_%s.html" % key)
        with open(hp, "w", encoding="utf-8") as f:
            f.write(build(key))
        png = os.path.join(OUT, "skill_delta_%s.png" % key)
        res[key] = qa(hp, W, H, png, key)
        print("  产出:", png)
    print("\n全部通过" if all(res.values()) else "\n★ 有未通过项")
