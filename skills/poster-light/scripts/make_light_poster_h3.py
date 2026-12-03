# -*- coding: utf-8 -*-
import io, os, sys, json, argparse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\skills\source-matrix-infographic\scripts")
import make_light_poster as MLP
import make_source_matrix as MSM

ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "poster_light")
os.makedirs(OUT, exist_ok=True)
W = 1080

# H3 底图（MiniMax-H3-Image 生成，人物居中、光柱垂直）
BG = {
    "3x4": r"D:\B166ER-openclaw\media\tool-image-generation\light_3x4_2k_h3---9608578d-c790-4633-9d5e-f1eb4c7ffd25.jpg",
    "9x16": r"D:\B166ER-openclaw\media\tool-image-generation\light_9x16_2k_h3---PLACEHOLDER.jpg",
}
H = {"3x4": 1440, "9x16": 1920}
PRESET = {
    "3x4": {"l1": 76, "l2": 58, "l3": 48, "aside": 20, "pad": 62, "bot": 0},
    "9x16": {"l1": 72, "l2": 54, "l3": 45, "aside": 19, "pad": 60, "bot": 0},
}

OVERRIDE = """
.page{background-image:none;}
.h3bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center top;z-index:0;}
.scrim{position:absolute;left:0;right:0;bottom:0;height:54%;z-index:1;
 background:linear-gradient(180deg, rgba(5,7,11,0) 0%, rgba(5,7,11,.58) 34%, rgba(5,7,11,.93) 66%, rgba(5,7,11,.985) 100%);}
.copy{position:absolute;left:0;right:0;bottom:0;z-index:2;padding:0 var(--pad) var(--footpad);
 display:block;}
.kicker{padding-top:var(--bandtop);}
.l1{margin-top:26px;}
.aside{margin-top:22px;}
.foot{position:absolute;left:0;right:0;bottom:0;z-index:3;padding:20px var(--pad) 26px;}
"""


def find_bg(key):
    if os.path.exists(BG.get(key, "")):
        return BG[key]
    d = r"D:\B166ER-openclaw\media\tool-image-generation"
    pref = "light_%s_2k_h3" % key
    if os.path.isdir(d):
        for f in sorted(os.listdir(d)):
            if f.startswith(pref):
                return os.path.join(d, f)
    return None


def build(key):
    bg = find_bg(key)
    if not bg:
        raise SystemExit("缺底图: " + key)
    p = PRESET[key]
    css = MLP.CSS + OVERRIDE
    css = css.replace("--l1:78px;", "--l1:" + str(p["l1"]) + "px;")
    css = css.replace("--l2:60px;", "--l2:" + str(p["l2"]) + "px;")
    css = css.replace("--l3:50px;", "--l3:" + str(p["l3"]) + "px;")
    css = css.replace("--pad:78px;", "--pad:" + str(p["pad"]) + "px;")
    css = ":root{" + "--pad:" + str(p["pad"]) + "px;--footpad:78px;--bandtop:26px;}" + css
    url = "file:///" + bg.replace("\\", "/")
    h = []
    h.append("<!DOCTYPE html><html><head><meta charset='utf-8'><style>" + css + "</style></head><body>")
    h.append("<div class='fit' data-h='" + str(H[key]) + "'><div class='page'>")
    h.append("<img class='h3bg' src='" + url + "'>")
    h.append("<div class='scrim'></div>")
    h.append("<div class='copy'>")
    h.append("<div class='kicker'><span>ERIC &amp; B166ER</span><span class='mark'>认知笔记 · NO.02</span></div>")
    h.append("<div class='rule'></div>")
    h.append("<div class='l1'>你要站在光里</div>")
    h.append("<div class='l2'>而不是光站在那里</div>")
    h.append("<div class='l3'>更不能<em>光着</em>站在那里</div>")
    h.append("<div class='aside'>光可以照在你身上，但它不为你停留。<br>你要做的不是等光来，而是走进去，并让自己有被照亮的东西。</div>")
    h.append("</div>")
    h.append("<div class='foot'><span class='sig'>—— 写给每一个还在等光的人</span><span class='dt'>2026.12.04</span></div>")
    h.append("</div></div>")
    h.append(MSM.FITJS)
    h.append("</body></html>")
    return "\n".join(h), bg


def qa(html_path, Wd, Hd, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": Wd, "height": Hd}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"))
        pg.wait_for_timeout(900)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": Wd, "height": Hd})
        b.close()
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0)
    print("  缩放 %d -> %d | scale=%.3f" % (pr["natural"], pr["target"], pr["scale"]))
    print("  L1 溢出 h=%d v=%d | 越界 %d | 裁切 %d | 横溢 %d" % (pr["ovH"], pr["ovV"], pr["wideN"], pr["clipN"], pr["owN"]))
    print("  L2 元素级: 文本 %d | 重叠 %d | 越出 %d" % (pr["nText"], pr["ovN"], pr["outN"]))
    for o in pr["ov"][:5]:
        print("    重叠: " + o)
    for o in pr["out"][:5]:
        print("    越出: " + o)
    print("  -> " + ("硬质检通过（L3 视觉核验待人工）" if hard else "硬质检未过"))
    return hard


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="3x4,9x16")
    a = ap.parse_args()
    ok = {}
    for key in a.keys.split(","):
        key = key.strip()
        if not key:
            continue
        bg = find_bg(key)
        if not bg:
            print("=== 跳过 " + key + "（缺底图）===")
            continue
        html, bgp = build(key)
        hp = os.path.join(OUT, "light_h3_%s.html" % key)
        open(hp, "w", encoding="utf-8").write(html)
        png = os.path.join(OUT, "light_h3_%s.png" % key)
        print("=== QA H3 " + key + " ===")
        print("  底图: " + bgp)
        ok[key] = qa(hp, W, H[key], png, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(png)))
    print("汇总: " + json.dumps(ok))
