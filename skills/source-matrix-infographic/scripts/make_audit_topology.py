# -*- coding: utf-8 -*-
"""make_audit_topology.py - 内部审计全盘校准 拓扑图
v1.0 · 2026-12-07
★ 复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径；不另造质检器
★ 拓扑：中心核（审计核心）→ 五层扇区（事实/记忆/知识交付物/规则技能/断言）→ 外圈五道断言闸
"""
import io
import os
import sys
import math

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_source_matrix as MSM

ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "info_audit_topology")
os.makedirs(OUT, exist_ok=True)
PAGES = {"9x16": (1080, 1920), "3x4": (1080, 1440)}
RED, GOLD, BLUE, GREEN, MUT = "#A82A26", "#B08A46", "#3A6B8A", "#2E7D5B", "#6E6555"

LAYERS = [
    ("事实层", "793 文件词频互证", "襄阳 0 次 → 退役", RED),
    ("记忆层", "HOT 层计数混杂", "现状指针 + 刷新工具", GOLD),
    ("知识交付物层", "4,809 文件", "P0×3｜孤儿 4,035", BLUE),
    ("规则技能层", "85 规则｜127 技能", "真重号 4 组 → 归档", GREEN),
    ("断言体系", "75 → 77 条", "C74–C78 五道闸", MUT),
]
GATES = ["C74", "C75", "C76", "C77", "C78"]
GATE_TXT = ["事实卡时效", "指针数字一致", "路径必须存在", "正本唯一", "无一次性脚本"]

P0 = [
    ("十五五规划综合意见 v4.0", "现行版自身带 784 处 U+FFFD", "不可对外使用 · 须回源重取"),
    ("酒店智能网关 v11.0", "只有 md，docx 停在 v10.0", "对外会静默交付旧版"),
    ("文档路径引用", "1,131 处中 527 处失效（46.6%）", "本轮已修 95 处 + 61 条豁免"),
]
ERR_MINE = [
    "修路径时用 errors=replace 读写 → 把坏字节变成 U+FFFD，损伤 2 个文件",
    "用 git checkout 恢复 → 恢复的是 HEAD 上带损伤的版本，反盖了工作区干净版",
    "测失效率时自己的清洗函数切掉盘符冒号、正则把正文字母当路径 → 报出夸大数字",
    "C75 取样区间写成「指针之前的正文」→ 数字取错",
    "插入断言时 check() 传 4 个参数 → 模块级 TypeError，selfcheck 整体不出结果",
    "B 路审计子代理跑满 2 小时超时失败、零产出 → 规则技能层改由主会话补做",
]
DECIDE = [
    "十五五 v4.0 编码损坏 784 处：原件在哪、谁去取、取回前是否禁止对外引用",
    "酒店智能网关 v11.0 的 docx：我按 md 生成，还是走正式排版流程",
    "索引补写范围：先补体量前 5 名（安逸茶山 1,001 MB 等），还是全量 439 个目录",
    "跨目录重复 108 组：逐组定正本（我出对照表您点头），还是按规则自动定",
    "命名整改：历史 2,300 个文件批量改名，还是只对新增文件强制",
    "rules.md 重编号 4 组真重号（R047/R254/R255/R278）：涉及 85+ 编号同步，建议点头再动",
    "rules/ 目录 65 个孤儿文件：保留还是收敛进正文",
    "纠错记录 94 KB：是否按规矩收到最近 50 条、旧行进 archive",
]

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#EDE9E0;font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC","Source Han Sans SC",sans-serif;color:#241F1A;-webkit-font-smoothing:antialiased}
.fit{width:1080px;margin:0 auto;transform-origin:top left}
.page{width:1080px;padding:40px 56px 34px;background:linear-gradient(180deg,#FBF8F2 0%,#F4EFE6 100%);transform-origin:top left}
.kicker{display:flex;justify-content:space-between;font-size:22px;color:#6E6555;letter-spacing:.06em;margin-bottom:10px}
.rule{height:3px;background:#241F1A;margin:10px 0 22px}
h1{font-size:50px;line-height:1.34;font-weight:800;letter-spacing:.01em}
h1 .dim{color:#A82A26}
.lede{font-size:22px;line-height:1.5;color:#3B342C;margin:14px 0 16px}
.kpi{display:flex;gap:12px;margin-bottom:16px}
.kpi div{flex:1;background:#fff;border:1px solid #D8D0C2;border-left:6px solid #A82A26;padding:11px 14px;border-radius:3px}
.kpi b{display:block;font-size:33px;line-height:1.36;margin-bottom:3px;font-weight:800;color:#241F1A}
.kpi span{font-size:17px;line-height:1.36;color:#6E6555}
.sec{margin-bottom:14px}
.sec h2{font-size:25px;line-height:1.36;font-weight:800;color:#241F1A;margin-bottom:10px;padding-bottom:6px;border-bottom:2px solid #241F1A}
.sec h2 .note{font-size:18px;font-weight:400;color:#8A8074;margin-left:12px}
.topo{position:relative;width:968px;height:500px;margin:0 auto 8px;background:#FDFBF7;border:1px solid #D8D0C2;border-radius:4px}
.hub{position:absolute;width:180px;height:180px;left:394px;top:170px;border-radius:50%;background:#241F1A;color:#FBF8F2;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
.hub b{font-size:28px;line-height:1.36;font-weight:800}
.hub span{font-size:15px;color:#C9BFAC;margin-top:8px;line-height:1.42}
.sat{position:absolute;width:224px;height:92px;border-radius:4px;background:#fff;border:1px solid #D8D0C2;border-top:5px solid #888;padding:9px 12px}
.sat b{font-size:21px;display:block;line-height:1.36;margin-bottom:3px;color:#241F1A;font-weight:800}
.sat .m{font-size:16px;color:#6E6555;line-height:1.4;margin-bottom:2px}
.sat .f{font-size:16px;color:#241F1A;line-height:1.4}
.gate{position:absolute;width:96px;height:52px;border-radius:28px;background:#241F1A;color:#FBF8F2;display:flex;flex-direction:column;align-items:center;justify-content:center}
.gate b{font-size:18px;line-height:1.36;font-weight:800;letter-spacing:.02em}
.gate span{font-size:12px;color:#C9BFAC;line-height:1.36}
.conn{position:absolute;height:2px;background:#B9AF9D;transform-origin:0 50%}
.conn.g{background:#A82A26;height:2px;opacity:.75}
.cbl{position:absolute;font-size:15px;color:#8A8074;white-space:nowrap;transform:translate(-50%,-50%)}
.rows{display:flex;flex-direction:column;gap:8px}
.row{display:flex;align-items:stretch;border:1px solid #D8D0C2;border-radius:3px;overflow:hidden;background:#fff}
.row .c1{width:142px;background:#F1EBE0;padding:9px 11px;font-size:19px;line-height:1.36;font-weight:800;color:#241F1A;display:flex;align-items:center}
.row .c2{width:176px;padding:9px 11px;font-size:16px;color:#3B342C;border-left:1px solid #E4DCCC;display:flex;align-items:center}
.row .c3{flex:1;padding:9px 11px;font-size:16px;color:#A82A26;border-left:1px solid #E4DCCC;display:flex;align-items:center}
.row .c4{flex:1.05;padding:9px 11px;font-size:16px;color:#2E7D5B;border-left:1px solid #E4DCCC;display:flex;align-items:center}
.p0{border-left:6px solid #A82A26}
.p0 .t{font-size:19px;line-height:1.36;font-weight:800;color:#241F1A}
.p0 .d{font-size:16px;color:#6E6555;margin-top:2px;line-height:1.38}
.p0 .a{font-size:15px;color:#A82A26;margin-top:3px}
ul.gap{list-style:none}
ul.gap li{font-size:19px;line-height:1.52;color:#3B342C;padding:7px 0 7px 20px;border-bottom:1px dashed #E4DCCC;position:relative}
ul.gap li:before{content:'';position:absolute;left:2px;top:15px;width:7px;height:7px;background:#A82A26;border-radius:50%}
ul.gap.mine li:before{background:#6E6555}
.foot{display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #241F1A;margin-top:18px;padding-top:12px}
.foot .b{font-size:21px;line-height:1.6;font-weight:800;color:#241F1A}
.foot .it{font-size:14px;color:#8A8074;line-height:1.62;max-width:640px;text-align:right}
"""


def topo_svg(hh=520, small=False):
    """纯 HTML/CSS 拓扑：中心核 + 5 扇区 + 外圈 5 闸门（与扇区错位半步）"""
    W, H = 968, hh
    HUB = 150 if small else 180
    SATW = 196 if small else 224
    SATH = 80 if small else 92
    SATF = 116 if small else 112
    cx, cy = W / 2, H / 2
    n = len(LAYERS)
    step = 2 * math.pi / n
    srx, sry = 336, (166 if hh > 440 else 150)
    grx, gry = 408, (216 if hh > 440 else 182)
    out = []
    sat_pos, gate_pos = [], []
    for i2 in range(n):
        a = -math.pi / 2 + i2 * step
        sat_pos.append((cx + srx * math.cos(a), cy + sry * math.sin(a)))
        ag = a + step / 2
        gate_pos.append((cx + grx * math.cos(ag), cy + gry * math.sin(ag)))
    def conn(x1, y1, x2, y2, cls):
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        ux, uy = dx / L, dy / L
        L2 = L - (HUB * 0.55) - 46
        ang = math.degrees(math.atan2(uy, ux))
        return ('<div class="%s" style="left:%.1fpx;top:%.1fpx;width:%.1fpx;transform:rotate(%.2fdeg)"></div>'
                % (cls, x1 + ux * (HUB * 0.53), y1 + uy * (HUB * 0.53), L2, ang))
    for i2, (x, y) in enumerate(sat_pos):
        out.append(conn(cx, cy, x, y, "conn"))
        gx, gy = gate_pos[i2]
        out.append(conn(x, y, gx, gy, "conn g"))
    for i2, (x, y) in enumerate(gate_pos):
        out.append('<div class="gate" style="left:%.1fpx;top:%.1fpx"><b>%s</b><span>%s</span></div>'
                   % (x - 48, y - 26, GATES[i2], GATE_TXT[i2]))
    for i2, (x, y) in enumerate(sat_pos):
        nm, met, fnd, col = LAYERS[i2]
        out.append('<div class="sat" style="left:%.1fpx;top:%.1fpx;border-top-color:%s">'
                   '<b>%s</b><div class="m">%s</div><div class="f">%s</div></div>'
                   % (x - SATF, y - SATH / 2, col, nm, met, fnd))
    hub = ('<div class="hub" style="width:%dpx;height:%dpx;left:%.0fpx;top:%.0fpx">'
           '<b>内部审计<br>全盘校准</b>'
           '<span>2026-12-07<br>4,809 文件 · 12.45 GiB<br>77 条断言</span></div>'
           % (HUB, HUB, cx - HUB / 2, cy - HUB / 2))
    return ('<div class="topo">' + hub + "".join(out) + "</div>")


def build(key):
    W, H = PAGES[key]
    p3 = key == "3x4"
    kpi = "".join([
        '<div><b>4,809</b><span>受审文件</span></div>',
        '<div><b>12.45 GiB</b><span>产发＋KB 总体量</span></div>',
        '<div><b>527</b><span>失效路径引用（46.6%）</span></div>',
        '<div><b>77/77</b><span>自检全绿（C74–C78 新增）</span></div>',
    ])
    rows = "".join(
        '<div class="row"><div class="c1">%s</div><div class="c2">%s</div><div class="c3">%s</div><div class="c4">%s</div></div>' % r
        for r in [
            ("事实层", "793 文件词频互证", "襄阳 0 次 → 字段退役", "个人基线事实卡（含凭据/as-of）"),
            ("记忆层", "HOT 层多期计数混杂", "旧数字留在正文会误导", "顶部现状指针 + 刷新工具"),
            ("知识交付物层", "4,809 文件 / 12.45 GiB", "P0×3｜孤儿 4,035｜重复 136 组", "索引与路径修复已成清单"),
            ("规则技能层", "85 规则 / 127 技能", "真重号 4 组｜孤儿 65｜一次性脚本 7", "归档（移动不是删除）＋受保护集合"),
            ("断言体系", "75 → 77 条", "旧断言只测「在不在」不测「对不对」", "C74–C78 五道闸"),
        ])
    p0 = "".join('<div class="card p0"><div class="t">%s</div><div class="d">%s</div><div class="a">→ %s</div></div>' % x for x in P0)
    errs = "".join("<li>%s</li>" % e for e in ERR_MINE)
    DECIDE_SHORT = [
        "十五五 v4.0 编码损坏 784 处：原件在哪、谁去取",
        "酒店智能网关 v11.0 的 docx：md 生成还是正式排版",
        "索引补写：先补体量前 5 名，还是全量 439 目录",
        "跨目录重复 108 组：逐组定正本还是按规则自动定",
        "命名整改：历史 2,300 个改名，还是只管新增",
        "rules.md 重编号 4 组真重号：建议点头再动",
        "rules/ 目录 65 个孤儿文件：保留还是收敛",
        "corrections.md 94 KB：是否收到最近 50 条",
    ]
    DECIDE_3X4 = DECIDE_SHORT[:6]
    use = DECIDE_3X4 if p3 else DECIDE
    decs = "".join("<li>%s</li>" % d for d in use)

    n_rows = "二" if not p3 else ""
    n_p0 = "二" if not p3 else "二"
    n_err = "三" if not p3 else ""
    n_dec = "四" if not p3 else "三"

    parts = []
    parts.append("<div class='page'>")
    parts.append("<div class='kicker'><span>B166ER · 内部审计</span><span class='r'>2026-12-07 · v1.0</span></div>")
    parts.append("<div class='rule'></div>")
    parts.append("<h1>全面梳理，全盘校准：<br><span class='dim'>五层拓扑与五道闸门</span></h1>")
    lede = ("这次不是把一份报告写完，而是把<b>自己整个内部系统</b>审一遍：事实层、记忆层、知识与交付物层、规则与技能层、断言体系。"
            "审计结论不是感想 —— <b>每条发现要么当场修，要么变成一条会失败的断言</b>。")
    if p3:
        lede = "把<b>自己整个内部系统</b>审一遍：五层 ＋ 五道闸门。<b>每条发现要么当场修，要么变成一条会失败的断言</b>。"
    parts.append("<p class='lede'>" + lede + "</p>")
    parts.append("<div class='kpi'>" + kpi + "</div>")
    parts.append("<div class='sec' style='margin-bottom:12px'><h2>一、拓扑：中心核 → 五层扇区 → 外圈五道闸<span class='note'>红线＝新增断言</span></h2>")
    parts.append(topo_svg(500 if not p3 else 400, small=p3))
    parts.append("</div>")
    if False:
        parts.append("<div class='sec'><h2>二、五层明细</h2><div class='rows'>" + rows + "</div></div>")
    parts.append("<div class='sec'><h2>" + n_p0 + "、P0 三条（对外可用性，须先处置）</h2><div class='rows'>" + p0 + "</div></div>")
    if not p3:
        parts.append("<div class='sec'><h2>" + n_err + "、我在这一轮自己犯的六个错</h2><div class='card plain'><ul class='gap mine'>" + errs + "</ul></div></div>")
    dec_title = "待裁决八项" if not p3 else "待裁决六项（3:4 版择要）"
    parts.append("<div class='sec'><h2>" + n_dec + "、" + dec_title + "</h2><div class='card plain'><ul class='gap'>" + decs + "</ul></div></div>")
    parts.append("<div class='foot'><span class='b'>ERIC &amp; B166ER</span>")
    parts.append("<span class='it'>源：方法论目录《内部审计总报告 v1.0》《内部审计 A：知识库与交付物》"
                 "｜自检断言 C74–C78｜口径：全部为实测统计，取数日 2026-12-07</span></div>")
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
    scale_ok = pr["scale"] >= 0.80
    content_ok = pr["nText"] >= 70
    size_ok = True
    try:
        from PIL import Image
        with Image.open(out_png) as im:
            size_ok = (im.width == W * 2 and im.height == H * 2)
    except Exception:
        pass
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0 and scale_ok and content_ok and size_ok)
    print(f"=== QA {tag} ===")
    print(f"  缩放: 自然高 {pr['natural']} -> 目标 {pr['target']} | scale={pr['scale']:.3f} {'' if scale_ok else '★过小'}")
    print(f"  L1: 溢出 h={pr['ovH']} v={pr['ovV']} | 越界 {pr['wideN']} | 裁切 {pr['clipN']} | 横溢 {pr['owN']}")
    print(f"  L2: 文本 {pr['nText']} | ★重叠 {pr['ovN']} | ★越出 {pr['outN']} | 死白 {pr['maxGap']}px")
    for o in pr["ov"][:4]:
        print("      重叠:", o)
    print(f"  闸门: 内容 {'OK' if content_ok else '★空'} | 尺寸 2x {W * 2}x{H * 2} {'OK' if size_ok else '★'}")
    print(f"  -> {'✅ 硬质检通过' if hard else '★ 未通过'}")
    return hard


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    res = {}
    for key in ["9x16", "3x4"]:
        if only and key != only:
            continue
        W, H = PAGES[key]
        html = build(key)
        hp = os.path.join(OUT, f"audit_topology_{key}.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(html)
        png = os.path.join(OUT, f"audit_topology_{key}.png")
        res[key] = qa(hp, W, H, png, key)
        print("  产出:", png)
    print("\n全部通过" if all(res.values()) else "\n★ 有未通过项")
