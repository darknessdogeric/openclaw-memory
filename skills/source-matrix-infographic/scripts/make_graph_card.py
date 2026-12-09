# -*- coding: utf-8 -*-
"""make_graph_card.py - 第七套生成器：知识图谱信息卡
复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径；不另造质检器
★ 沿用已验证的坑位纪律：
  1) 内容自然装满 1080×1920（scale=1.000），不靠缩放 → 不出现左右留白
  2) .page 用 transform-origin:50% 0（顶部居中），背景挂在 .fit（不被缩放）
  3) 中文 em 盒 ≥1.32em，行距不低于 1.34
  4) 拉丁串在 CJK 行里 em 盒更高 → 少用长英文串
"""
import io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_source_matrix as MSM
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "info_graph_card")
os.makedirs(OUT, exist_ok=True)
PAGES = {"9x16": (1080, 1920), "3x4": (1080, 1440)}
RED, GOLD, BLUE, GREEN, MUT = "#A82A26", "#B08A46", "#3A6B8A", "#2E7D5B", "#6E6555"

LAYERS = [
    ("集团层", "4,335 节点", "集团文件·规划·汇报·制度", "#A82A26"),
    ("方法层", "2,764 节点", "方法论·调研包·培训手册", "#B08A46"),
    ("行业层", "2,748 节点", "行业研判·外部资料·政策", "#3A6B8A"),
    ("单店层", "2,744 节点", "各店改造·调研·测算", "#2E7D5B"),
]
IFACE = [
    ("行业层 × 集团层", 125, 78, "#A82A26"),
    ("方法层 × 集团层", 60, 24, "#B08A46"),
    ("方法层 × 单店层", 48, 22, "#2E7D5B"),
    ("集团层 × 单店层", 27, 16, "#A82A26"),
    ("行业层 × 方法层", 66, 29, "#3A6B8A"),
    ("行业层 × 单店层", 13, 8, "#3A6B8A"),
]
HUBS = [
    ("安逸酒店集团", 536, "#A82A26"),
    ("安逸集团", 203, "#A82A26"),
    ("国堰宾馆", 172, "#2E7D5B"),
    ("产业发展部", 101, "#B08A46"),
    ("四川蒙顶山茶业", 95, "#2E7D5B"),
    ("安逸甄选", 77, "#A82A26"),
    ("四川省旅游投资集团", 75, "#6E6555"),
    ("花园宾馆", 73, "#2E7D5B"),
]
BOUNDS = [
    ("快照", "语料变了要重跑合并，94 个分图约 15 分钟"),
    ("只定位", "关系是工具抽取的可能有错，定案仍须回原文"),
    ("有边界", "只覆盖有文本的语料，图片与图纸仅清单级"),
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#EDE9E0;font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC","Source Han Sans SC",sans-serif;color:#241F1A;-webkit-font-smoothing:antialiased}
.fit{width:1080px;margin:0 auto;transform-origin:50% 0;background:linear-gradient(180deg,#FBF8F2 0%,#F4EFE6 100%)}
.page{width:1080px;padding:44px 56px 36px;background:transparent;transform-origin:50% 0}
.kicker{display:flex;justify-content:space-between;font-size:21px;color:#6E6555;letter-spacing:.05em;margin-bottom:8px}
.rule{height:3px;background:#241F1A;margin:6px 0 14px}
h1{font-size:57px;line-height:1.32;font-weight:800}
h1 .dim{color:#A82A26}
.lede{font-size:25px;line-height:1.55;color:#3B342C;margin:14px 0 18px}
.kpi{display:flex;gap:12px;margin-bottom:14px}
.kpi div{flex:1;background:#fff;border:1px solid #D8D0C2;border-left:6px solid #A82A26;padding:11px 13px;border-radius:3px}
.kpi b{display:block;font-size:36px;line-height:1.36;font-weight:800;margin-bottom:2px}
.kpi span{font-size:17px;line-height:1.36;color:#6E6555}
.sec{margin-bottom:15px}
.sec h2{font-size:27px;line-height:1.36;font-weight:800;margin-bottom:8px;padding-bottom:5px;border-bottom:2px solid #241F1A}
.sec h2 .note{font-size:17px;font-weight:400;color:#8A8074;margin-left:10px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px}
.lay{border:1px solid #D8D0C2;border-left:6px solid #999;border-radius:3px;background:#fff;padding:10px 13px;margin-bottom:8px}
.lay .t{font-size:22px;line-height:1.36;font-weight:800}
.lay .m{font-size:16px;line-height:1.42;color:#6E6555;margin-top:2px}
.iface{margin-bottom:10px}
.iface .row{display:flex;justify-content:space-between;font-size:16px;line-height:1.36;color:#3B342C;margin-bottom:3px}
.iface .row b{font-size:17px;font-weight:800}
.track{height:16px;background:#EDE7DC;border-radius:7px;position:relative;overflow:hidden}
.fill{position:absolute;left:0;top:0;height:16px;border-radius:7px}
.ghost{position:absolute;left:0;top:0;height:16px;background:repeating-linear-gradient(45deg,#CFC6B6 0 4px,#E4DDD0 4px 8px);border-radius:7px}
.hub{display:flex;align-items:center;gap:8px;margin-bottom:6px}
.hub .n{width:16px;font-size:15px;color:#8A8074;text-align:right}
.hub .b{flex:1;height:24px;background:#EDE7DC;border-radius:4px;position:relative;overflow:hidden}
.hub .f{position:absolute;left:0;top:0;height:24px;border-radius:4px}
.hub .t{position:absolute;left:7px;top:3px;font-size:16px;line-height:1.36;color:#241F1A;white-space:nowrap}
.hub .v{width:44px;font-size:16px;font-weight:800;text-align:right;color:#241F1A}
.rule2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.cmp{border:1px solid #D8D0C2;border-radius:3px;background:#fff;padding:11px 13px}
.cmp .h{font-size:20px;line-height:1.36;font-weight:800;margin-bottom:5px}
.cmp .d{font-size:17px;line-height:1.48;color:#3B342C}
.cmp .d b{color:#A82A26}
.cmp.win{border-left:6px solid #A82A26}
.cmp.lose{border-left:6px solid #6E6555}
.bound{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
.bound div{background:#F1EBE0;border-radius:3px;padding:9px 11px}
.bound .t{font-size:18px;line-height:1.36;font-weight:800;color:#241F1A;margin-bottom:2px}
.bound .d{font-size:15px;line-height:1.42;color:#6E6555}
.foot{display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #241F1A;margin-top:10px;padding-top:8px}
.flow{display:flex;align-items:stretch;gap:0;margin-bottom:4px}
.flow div{flex:1;background:#fff;border:1px solid #D8D0C2;border-left:5px solid #A82A26;padding:6px 10px;margin-right:8px;border-radius:3px}
.flow div:last-child{margin-right:0;border-left-color:#2E7D5B}
.flow .s{font-size:15px;line-height:1.36;color:#8A8074}
.flow .t{font-size:17px;line-height:1.36;font-weight:800;margin-bottom:2px}
.flow .d{font-size:13px;line-height:1.4;color:#6E6555}
.p3 h1{font-size:46px}
.p3 .lede{font-size:20px;margin:10px 0 12px}
.p3 .kpi b{font-size:28px}
.p3 .kpi span{font-size:15px}
.p3 .kpi div{padding:8px 11px}
.p3 .sec{margin-bottom:11px}
.p3 .sec h2{font-size:23px;margin-bottom:7px;padding-bottom:5px}
.p3 .lay{padding:7px 10px;margin-bottom:6px}
.p3 .lay .t{font-size:19px}
.p3 .lay .m{font-size:14px}
.p3 .iface{margin-bottom:7px}
.p3 .iface .row{font-size:15px}
.p3 .hub{margin-bottom:5px}
.p3 .hub .b,.p3 .hub .f{height:18px}
.p3 .hub .t{font-size:14px}
.p3 .hub .v{font-size:15px;width:40px}
.p3 .cmp .h{font-size:17px}
.p3 .cmp .d{font-size:14px;line-height:1.4}
.p3 .bound .t{font-size:16px}
.p3 .bound .d{font-size:13px}
.p3 .foot .b{font-size:18px}
.p3 .foot .it{font-size:12px}
.foot .b{font-size:20px;line-height:1.36;font-weight:800}
.foot .it{font-size:13px;line-height:1.5;color:#8A8074;max-width:600px;text-align:right}
"""

def build(key):
    W, H = PAGES[key]
    p3 = key == "3x4"
    hubs = HUBS[:6] if p3 else HUBS
    ifc = IFACE if not p3 else [IFACE[0], IFACE[2], IFACE[3], IFACE[4]]
    kpi = "".join([
        '<div><b>22,761</b><span>实体节点</span></div>',
        '<div><b>35,947</b><span>关系边</span></div>',
        '<div><b>1,645</b><span>社区簇</span></div>',
        '<div><b>94</b><span>语料分图</span></div>',
    ])
    lay = ""
    for name, n, desc, col in LAYERS:
        lay += ('<div class="lay" style="border-left-color:%s">'
                '<div class="t">%s</div><div class="m">%s ｜ %s</div></div>' % (col, name, n, desc))
    ifhtml = ""
    maxv = 125.0
    for name, v, v0, col in ifc:
        w = 100.0 * v / maxv
        w0 = 100.0 * v0 / maxv
        ifhtml += ('<div class="iface"><div class="row"><span>%s</span><b>%d</b></div>'
                   '<div class="track"><div class="ghost" style="width:%.1f%%"></div>'
                   '<div class="fill" style="width:%.1f%%;background:%s"></div></div></div>'
                   % (name, v, w0, w, col))
    hubhtml = ""
    for i, (nm, v, col) in enumerate(hubs, 1):
        w = 100.0 * v / 536.0
        hubhtml += ('<div class="hub"><div class="n">%d</div><div class="b">'
                    '<div class="f" style="width:%.1f%%;background:%s"></div>'
                    '<div class="t">%s</div></div><div class="v">%d</div></div>'
                    % (i, w, col, nm, v))
    cmphtml = (
        '<div class="cmp win"><div class="h">结构问题 → 走图谱</div>'
        '<div class="d">谁与谁有关、哪条是主链、哪一版是现行、跨层关系<br>'
        '<b>21 秒</b> 出 273 个带出处的节点；但关系是抽取的，只定位不定案</div></div>'
        '<div class="cmp lose"><div class="h">定位问题 → 走检索</div>'
        '<div class="d">找唯一那句话、要行号、要精确原文<br>'
        '<b>7 秒</b> 出 3 个命中文件；关键词越热越快，无需读判断</div></div>'
    )
    if p3:
        boundhtml = ('<div class="bound"><div><div class="t">快照</div><div class="d">语料变了要重跑合并</div></div>'
                     '<div><div class="t">只定位</div><div class="d">定案仍须回原文</div></div>'
                     '<div><div class="t">有边界</div><div class="d">图片图纸仅清单级</div></div></div>')
    else:
        b = "".join('<div><div class="t">%s</div><div class="d">%s</div></div>' % x for x in BOUNDS)
        boundhtml = '<div class="bound">%s</div>' % b
    lede = ("把安逸全语料建成一张可查询的知识图谱：<b>22,761 个实体、35,947 条关系、1,645 个社区</b>，"
            "覆盖产发各业务线、旗下酒店 11 家与知识库 20＋ 分区。"
            "它的价值不在检索速度，而在于<b>把「读材料再判断」压成一次查询</b>。")
    parts = []
    parts.append("<div class='page%s'>" % (" p3" if p3 else ""))
    parts.append("<div class='kicker'><span>B166ER · 知识图谱</span><span class='r'>2026-12-09 · v1.0</span></div>")
    parts.append("<div class='rule'></div>")
    parts.append("<h1>知识图谱：<br><span class='dim'>22,761 个实体连成一张网</span></h1>")
    parts.append("<p class='lede'>" + lede + "</p>")
    parts.append("<div class='kpi'>" + kpi + "</div>")
    parts.append("<div class='sec'><h2>一、四层结构与层间接口<span class='note'>归一后口径；斜纹为归一前</span></h2>")
    parts.append("<div class='two'><div>" + lay + "</div><div>" + ifhtml + "</div></div></div>")
    parts.append("<div class='sec'><h2>二、全局枢纽<span class='note'>连接度 TOP</span></h2>")
    parts.append("<div class='two'><div>" + hubhtml + "</div><div class='cmp win'>"
                 "<div class='h'>枢纽集中意味着什么</div>"
                 "<div class='d'>全集团的认知挂在<b>「安逸酒店集团」一个节点</b>上（536 条连接）；"
                 "单店里只有<b>国堰宾馆</b>形成「调研＋培训＋进集团汇报」的完整闭环，"
                 "其余酒店的连接度低一个量级。<br><br>"
                 "「行业层 × 单店层」接口只有 13 个 —— 行业研判与单店经营之间，"
                 "是整张图上最薄的一处。</div></div></div></div>")
    FLOW = ("<div class='flow'>"
            "<div><div class='s'>01</div><div class='t'>解析</div><div class='d'>956 份 docx／xlsx／pptx 直读文本</div></div>"
            "<div><div class='s'>02</div><div class='t'>去重</div><div class='d'>MinHash＋LSH，近似重复 15.5%</div></div>"
            "<div><div class='s'>03</div><div class='t'>归一</div><div class='d'>同一实体不同写法合并 1,561 个</div></div>"
            "<div><div class='s'>04</div><div class='t'>合并</div><div class='d'>94 个分图并成一张 22,761 节点</div></div>"
            "<div><div class='s'>05</div><div class='t'>查询</div><div class='d'>query／path／explain 带出处回链</div></div>"
            "</div>")
    if not p3:
        parts.append("<div class='sec'><h2>三、怎么用：先查图，再翻原文</h2>")
        parts.append("<div class='rule2'>" + cmphtml + "</div></div>")
        parts.append("<div class='sec'><h2>四、这张图是怎么建出来的</h2>" + FLOW + "</div>")
        parts.append("<div class='sec'><h2>五、边界</h2>" + boundhtml + "</div>")
    else:
        parts.append("<div class='sec'><h2>三、怎么用：先查图，再翻原文</h2>")
        parts.append("<div class='rule2'>" + cmphtml + "</div>")
        parts.append("<div class='sec' style='margin-bottom:8px'><h2>四、边界</h2>" + boundhtml + "</div>")
    parts.append("<div class='foot'><span class='b'>ERIC &amp; B166ER</span>")
    parts.append("<span class='it'>口径：2026-12-09 本机语料实测抽取，非估算｜"
                 "节点与关系为工具抽取结果，引用前须回原文核对｜"
                 "来源：安逸知识图谱 v2.2（94 个语料分图）</span></div>")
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
        hp = os.path.join(OUT, "graph_card_%s.html" % key)
        with open(hp, "w", encoding="utf-8") as f:
            f.write(build(key))
        png = os.path.join(OUT, "graph_card_%s.png" % key)
        res[key] = qa(hp, W, H, png, key)
        print("  产出:", png)
    print("\n全部通过" if all(res.values()) else "\n★ 有未通过项")
