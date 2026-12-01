# -*- coding: utf-8 -*-
"""make_light_poster.py —— 哲思金句海报：你要站在光里
主视觉：一束垂直锥形光柱中的逆光人形剪影；三句命题用光学语义排版
（站在光里=亮色实体 / 光站在那里=半透明退后 / 光着站在那里=空心描边）。
复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径，不另造质检器。
★ 纪律：CSS 里的数值一律走 CSS 变量 + 字符串替换，禁用 % 格式化（CSS 含 left:50% 会炸）。
"""
import io, os, sys, json

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
SK = r"D:\B166ER-openclaw\workspace\skills\source-matrix-infographic\scripts"
sys.path.insert(0, SK)
import make_source_matrix as MSM

ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "poster_light")
os.makedirs(OUT, exist_ok=True)

W = 1080
PAGES = {"3x4": 1440, "9x16": 1920}

CSS = """
:root{
 --bg0:#05070B; --bg1:#111621; --bg2:#06080D;
 --paper:#FFF6E8; --dim:rgba(198,205,216,.55);
 --stageh:680px; --figw:218px; --figh:480px; --figml:-109px;
 --l1:78px; --l2:60px; --l3:50px;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%}
body{background:var(--bg0);color:var(--paper);
 font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;
 -webkit-font-smoothing:antialiased;}
.fit{width:1080px;position:relative;overflow:hidden;background:var(--bg0)}
.page{width:1080px;height:100%;position:absolute;left:0;top:0;transform-origin:top left;
 display:flex;flex-direction:column;
 background:
  radial-gradient(115% 55% at 50% -6%, rgba(255,206,140,.20) 0%, rgba(255,190,120,.06) 34%, transparent 66%),
  radial-gradient(95% 45% at 18% 104%, rgba(78,108,160,.13) 0%, transparent 62%),
  linear-gradient(180deg, var(--bg1) 0%, var(--bg0) 52%, var(--bg2) 100%);}

.stage{position:relative;flex:0 0 var(--stageh);height:var(--stageh);overflow:hidden}
.stage:after{content:"";position:absolute;inset:0;
 background:linear-gradient(180deg, transparent 62%, rgba(5,7,11,.30) 88%, rgba(5,7,11,.62) 100%);}
.beam{position:absolute;top:-6%;left:50%;width:320px;margin-left:-160px;height:100%;
 background:linear-gradient(180deg,
   rgba(255,240,210,.80) 0%, rgba(255,216,152,.40) 30%,
   rgba(255,192,124,.13) 62%, rgba(255,178,108,.04) 84%, transparent 100%);
 filter:blur(24px);clip-path:polygon(40% 0%,60% 0%,90% 100%,10% 100%);}
.beam2{position:absolute;top:-6%;left:50%;width:520px;margin-left:-260px;height:100%;
 background:linear-gradient(180deg,
   rgba(255,226,180,.28) 0%, rgba(255,200,140,.12) 40%, transparent 84%);
 filter:blur(46px);clip-path:polygon(34% 0%,66% 0%,100% 100%,0% 100%);}
.halo{position:absolute;top:-40px;left:50%;width:260px;height:260px;margin-left:-130px;
 background:radial-gradient(circle, rgba(255,240,214,.62) 0%, rgba(255,206,140,.17) 36%, transparent 68%);
 filter:blur(7px);}
.pool{position:absolute;left:50%;bottom:8.5%;width:400px;height:56px;margin-left:-200px;
 background:radial-gradient(ellipse at center, rgba(255,216,162,.32) 0%, rgba(255,190,120,.09) 46%, transparent 72%);
 filter:blur(5px);}
.shadow{position:absolute;left:50%;bottom:7.4%;width:200px;height:22px;margin-left:-100px;
 background:radial-gradient(ellipse at center, rgba(0,0,0,.55) 0%, transparent 70%);filter:blur(3px);}
.figure{position:absolute;left:50%;bottom:8%;width:var(--figw);height:var(--figh);margin-left:var(--figml);
 filter:drop-shadow(0 0 6px rgba(255,226,182,.50)) drop-shadow(0 0 30px rgba(255,196,120,.16));}
.figure svg{width:100%;height:100%;display:block}
.figure .f{fill:#03050A}
.figure .rim{fill:none;stroke:rgba(255,228,186,.52);stroke-width:1.3}
.dust{position:absolute;border-radius:50%;background:rgba(255,238,208,.85);}

.copy{flex:1 1 auto;padding:30px 78px 0;display:flex;flex-direction:column;justify-content:center}
.kicker{display:flex;justify-content:space-between;align-items:center;
 font-size:15px;letter-spacing:.34em;color:rgba(255,218,168,.84);font-weight:600}
.kicker .mark{letter-spacing:.16em;color:rgba(255,255,255,.40);font-size:13px}
.rule{height:1px;background:linear-gradient(90deg, rgba(255,208,142,.58), rgba(255,208,142,0));margin:16px 0 0}
.l1{margin-top:34px;font-family:"Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong","SimSun",serif;
 font-size:var(--l1);line-height:1.14;font-weight:700;letter-spacing:.04em;color:#FFF8EC;
 text-shadow:0 0 28px rgba(255,208,142,.45), 0 2px 0 rgba(0,0,0,.35);}
.l2{margin-top:18px;font-family:"Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong","SimSun",serif;
 font-size:var(--l2);line-height:1.2;font-weight:600;letter-spacing:.04em;color:var(--dim);}
.l3{margin-top:14px;font-family:"Source Han Serif SC","Noto Serif CJK SC","Songti SC","STSong","SimSun",serif;
 font-size:var(--l3);line-height:1.26;font-weight:600;letter-spacing:.05em;color:transparent;
 -webkit-text-stroke:1.6px rgba(255,226,190,.48);}
.l3 em{font-style:normal;-webkit-text-stroke:2px rgba(255,214,160,.80)}
.aside{margin-top:26px;padding-left:20px;border-left:2px solid rgba(255,214,160,.30);
 font-size:21px;line-height:1.75;color:rgba(255,255,255,.47);letter-spacing:.05em;max-width:760px}
.foot{flex:0 0 auto;padding:24px 78px 34px;display:flex;justify-content:space-between;align-items:flex-end;
 border-top:1px solid rgba(255,214,160,.14);}
.foot .sig{font-size:16px;letter-spacing:.06em;color:rgba(255,255,255,.44)}
.foot .dt{font-size:14px;letter-spacing:.2em;color:rgba(255,255,255,.28)}
"""

FIG = """<svg viewBox="0 0 200 440" xmlns="http://www.w3.org/2000/svg">
<ellipse cx="100" cy="40" rx="18" ry="22" class="f"/>
<path class="f" d="M100 64
 C82 66 69 74 63 93
 C57 113 55 141 56 170
 C57 202 59 233 62 262
 C65 300 69 340 71 378
 C72 400 73 416 73 430
 L95 430
 C95 400 95 378 96 348
 C97 318 99 288 100 262
 C101 288 103 318 104 348
 C105 378 105 400 105 430
 L127 430
 C127 416 128 400 129 378
 C131 340 135 300 138 262
 C141 233 143 202 144 170
 C145 141 143 113 137 93
 C131 74 118 66 100 64 Z"/>
<path class="rim" d="M82 40 a18 22 0 0 1 36 0"/>
<path class="rim" d="M100 64 C118 66 131 74 137 93 C143 113 145 141 144 170"/>
<path class="rim" d="M100 64 C82 66 69 74 63 93 C57 113 55 141 56 170"/>
<path class="rim" d="M62 262 C65 300 69 340 71 378 C72 400 73 416 73 430"/>
<path class="rim" d="M138 262 C135 300 131 340 129 378 C128 400 127 416 127 430"/>
</svg>"""

DUST = [
 (52, 14, 3, .55), (47, 26, 2, .40), (55, 34, 2, .34), (50, 44, 3, .30),
 (48, 20, 2, .30), (53, 40, 2, .26), (45, 34, 2, .22), (54, 18, 2, .38),
 (49, 52, 3, .22), (43, 44, 2, .18), (56, 28, 2, .24), (46, 12, 2, .30),
]

PRESET = {
    "3x4": {"stage": 680, "figh": 480, "l1": 78, "l2": 60, "l3": 50},
    "9x16": {"stage": 900, "figh": 566, "l1": 74, "l2": 56, "l3": 46},
}


def build(key):
    H = PAGES[key]
    p = PRESET[key]
    fw = int(218 * p["figh"] / 480)
    css = CSS
    css = css.replace("--stageh:680px;", "--stageh:" + str(p["stage"]) + "px;")
    css = css.replace("--figw:218px;", "--figw:" + str(fw) + "px;")
    css = css.replace("--figh:480px;", "--figh:" + str(p["figh"]) + "px;")
    css = css.replace("--figml:-109px;", "--figml:-" + str(fw // 2) + "px;")
    css = css.replace("--l1:78px;", "--l1:" + str(p["l1"]) + "px;")
    css = css.replace("--l2:60px;", "--l2:" + str(p["l2"]) + "px;")
    css = css.replace("--l3:50px;", "--l3:" + str(p["l3"]) + "px;")
    h = []
    h.append("<!DOCTYPE html><html><head><meta charset='utf-8'><style>" + css + "</style></head><body>")
    h.append("<div class='fit' data-h='" + str(H) + "'><div class='page'>")
    h.append("<div class='stage'>")
    h.append("<div class='beam2'></div><div class='beam'></div><div class='halo'></div>")
    for dx, dy, sz, op in DUST:
        h.append("<div class='dust' style='left:calc(50% + " + str(dx) + "px);top:" + str(dy) + "%;width:"
                 + str(sz) + "px;height:" + str(sz) + "px;opacity:" + str(op) + "'></div>")
    h.append("<div class='pool'></div><div class='shadow'></div>")
    h.append("<div class='figure'>" + FIG + "</div>")
    h.append("</div>")
    h.append("<div class='copy'>")
    h.append("<div class='kicker'><span>ERIC &amp; B166ER</span><span class='mark'>认知笔记 · NO.02</span></div>")
    h.append("<div class='rule'></div>")
    h.append("<div class='l1'>你要站在光里</div>")
    h.append("<div class='l2'>而不是光站在那里</div>")
    h.append("<div class='l3'>更不能<em>光着</em>站在那里</div>")
    h.append("<div class='aside'>光可以照在你身上，但它不为你停留。<br>你要做的不是等光来，而是走进去，并让自己有被照亮的东西。</div>")
    h.append("</div>")
    h.append("<div class='foot'><span class='sig'>—— 写给每一个还在等光的人</span><span class='dt'>2026.12.02</span></div>")
    h.append("</div></div>")
    h.append(MSM.FITJS)
    h.append("</body></html>")
    return "\n".join(h)


def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"))
        pg.wait_for_timeout(700)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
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
    print("  -> " + ("✅ 硬质检通过（L3 视觉核验待人工）" if hard else "❌ 硬质检未过"))
    return hard


if __name__ == "__main__":
    ok = {}
    for key in ["3x4", "9x16"]:
        hp = os.path.join(OUT, "light_%s.html" % key)
        open(hp, "w", encoding="utf-8").write(build(key))
        png = os.path.join(OUT, "light_%s.png" % key)
        print("=== QA " + key + " ===")
        ok[key] = qa(hp, W, PAGES[key], png, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(png)))
    print("汇总: " + json.dumps(ok))
