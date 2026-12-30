# -*- coding: utf-8 -*-
"""年度海报 · 三母题生成器（涟漪／星尘／经纬）
确定性随机（固定 seed）→ 可复现、可改参。输出三份 HTML 矢量源。
"""
import io, math, os, random

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
PAPER = "#f6f4ef"
INK = "#16191e"
ORANGE = "#c8621c"
GOLD = "#9a7420"

CSS = """
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%s; overflow:hidden;
         font-family:"PingFang SC","Microsoft YaHei","Source Han Sans SC","Noto Sans CJK SC",sans-serif; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%s; }
  .big { left:58px; bottom:206px; font-size:104px; font-weight:800; letter-spacing:9px; line-height:1; }
  .big span { color:%s; }
  .sub { left:62px; bottom:150px; font-size:22px; font-weight:600; color:#4b5057; letter-spacing:1px; }
  .quote { left:62px; bottom:86px; font-size:19px; font-weight:600; color:#8a8f96; letter-spacing:.5px; }
  .sign { right:58px; bottom:88px; font-size:15px; font-weight:800; color:#a9a49a; letter-spacing:1px; text-align:right; line-height:1.6; }
  .mark { left:62px; top:104px; font-size:17px; font-weight:800; color:%s; letter-spacing:8px; }
""" % (PAPER, INK, ORANGE, ORANGE)

DEFS = """
  <defs>
    <radialGradient id="glow" cx="50%%" cy="62%%" r="64%%">
      <stop offset="0%%" stop-color="#fffdf6"/><stop offset="55%%" stop-color="#f9f5ec"/><stop offset="100%%" stop-color="#f0ebe0"/>
    </radialGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%%" stop-color="%s" stop-opacity=".78"/><stop offset="26%%" stop-color="%s" stop-opacity="0"/>
    </linearGradient>
  </defs>
""" % (PAPER, PAPER)

FOOT = """
  <div class="t mark">%s</div>
  <div class="t big">二〇<span>二六</span></div>
  <div class="t sub">%s</div>
  <div class="t quote">那些疯长的月份，后来都变成了骨架上的年轮</div>
  <div class="t sign">ERIC &amp; B166ER<br>2026.12.31</div>
"""


def page(body, mark, sub):
    return """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>%s</style></head>
<body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
%s  <rect width="1080" height="1920" fill="url(#glow)"/>
%s  <rect x="0" y="0" width="1080" height="420" fill="url(#fade)"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
%s</body></html>
""" % (CSS, DEFS, body, FOOT % (mark, sub))


# ── 其一 · 涟漪 ────────────────────────────────────────────────
def ripple():
    random.seed(20261231)
    cx, cy = 540, 1196
    out = ['  <g fill="none" stroke-linecap="round">']
    r = 96.0
    idx = 0
    while r < 780:
        amp = 3 + (r / 780.0) ** 2 * 46 * random.uniform(.75, 1.25)
        ph = random.uniform(0, 6.28)
        w = 1.1 + random.uniform(0, .8)
        if idx in (6, 7, 8):
            col, w, op = ORANGE, 2.8 + random.uniform(0, 1.2), random.uniform(.68, .92)
        elif idx % 5 == 2:
            col, op = GOLD, random.uniform(.16, .3)
        else:
            col, op = INK, random.uniform(.09, .26)
        pts = []
        N = 220
        for k in range(N + 1):
            a = 2 * math.pi * k / N
            rad = r + amp * math.sin(3 * a + ph) + amp * .32 * math.sin(7 * a + ph * 1.7)
            pts.append("%.1f,%.1f" % (cx + rad * math.cos(a), cy + rad * math.sin(a)))
        out.append('  <path d="M %s" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>' % (" L ".join(pts), col, w, op))
        r += random.uniform(22, 42)
        idx += 1
    # 最外一圈：回到平静
    out.append('  <circle cx="%d" cy="%d" r="806" stroke="%s" stroke-width="2.4" opacity=".85"/>' % (cx, cy, INK))
    out.append('</g>')
    # 中心那一滴
    out.append('  <circle cx="%d" cy="%d" r="7" fill="%s" opacity=".85"/>' % (cx, cy, INK))
    return "\n".join(out)


# ── 其二 · 星尘 ────────────────────────────────────────────────
def stardust():
    random.seed(20261228)
    out = []
    # 一条从左下到右上的轨迹
    def curve(t):
        x = 40 + t * 1000
        y = 1560 - 980 * (t ** 0.86) + 120 * math.sin(t * math.pi * 1.15)
        return x, y
    dens = []
    for t in [i / 40.0 for i in range(41)]:
        d = math.exp(-((t - 0.62) ** 2) / 0.028) * 1.0 + 0.22
        dens.append((t, d))
    # 轨道线
    path = []
    for k in range(121):
        t = k / 120.0
        x, y = curve(t)
        path.append("%.1f,%.1f" % (x, y))
    out.append('  <polyline points="%s" fill="none" stroke="%s" stroke-width="1.3" opacity=".22"/>' % (" ".join(path), INK))
    # 星尘
    for t, d in dens:
        for _ in range(int(6 + d * 60)):
            tt = min(1.0, max(0.0, t + random.gauss(0, 0.012 * (0.5 + d))))
            x, y = curve(tt)
            x += random.gauss(0, 8 + 26 * d)
            y += random.gauss(0, 8 + 26 * d)
            if not (10 < x < 1070 and 10 < y < 1900):
                continue
            r = random.uniform(.8, 2.4)
            if d > .8:
                col, op = ORANGE, random.uniform(.35, .8)
            else:
                col, op = INK, random.uniform(.12, .42)
            out.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>' % (x, y, r, col, op))
    # 一弯月（清冷的一年）
    out.append('  <path d="M 862 372 A 104 104 0 0 1 762 316" fill="none" stroke="%s" stroke-width="2" opacity=".5"/>' % INK)
    out.append('  <circle cx="838" cy="330" r="104" fill="%s" opacity=".06"/>' % INK)
    return "\n".join(out)


# ── 其三 · 经纬 ────────────────────────────────────────────────
def weave():
    random.seed(20261227)
    out = ['  <g stroke-linecap="round">']
    # 纬线＝时间（横向）
    y = 210
    idx = 0
    while y < 1760:
        if idx in (6, 7, 8):
            col, w, op = ORANGE, 2.6, random.uniform(.5, .78)
        elif idx % 6 == 3:
            col, w, op = GOLD, 1.3, random.uniform(.2, .34)
        else:
            col, w, op = INK, random.uniform(.9, 1.7), random.uniform(.1, .3)
        out.append('  <line x1="60" y1="%.0f" x2="1020" y2="%.0f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>' % (y, y, col, w, op))
        y += 26 if idx in (6, 7, 8) else random.uniform(44, 74)
        idx += 1
    out.append('</g>')
    # 经线＝事件（纵向）
    out.append('  <g stroke-linecap="round">')
    xs = [140, 232, 318, 402, 486, 566, 648, 728, 810, 892, 966]
    for i, x in enumerate(xs):
        col = GOLD if i % 4 == 1 else INK
        op = random.uniform(.07, .2)
        y0 = random.uniform(180, 320)
        y1 = random.uniform(1400, 1760)
        out.append('  <line x1="%d" y1="%.0f" x2="%d" y2="%.0f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>' % (x, y0, x, y1, col, random.uniform(.9, 1.6), op))
    out.append('</g>')
    # 结：交点上的小方
    for _ in range(46):
        x = random.choice(xs) + random.choice([-1, 1]) * random.uniform(0, 14)
        y = random.uniform(280, 1700)
        s = random.uniform(2.5, 6.5)
        col = ORANGE if random.random() < .22 else INK
        out.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="%.2f"/>' % (x, y, s, s, col, random.uniform(.3, .75)))
    # 收口：最下一条粗线
    out.append('  <line x1="60" y1="1786" x2="1020" y2="1786" stroke="%s" stroke-width="3" opacity=".8"/>' % INK)
    return "\n".join(out)


jobs = [("2026-12-31_年轮海报_其二_涟漪_9x16.html", ripple(), "涟　漪", "一圈水纹，一年"),
        ("2026-12-31_年轮海报_其三_星尘_9x16.html", stardust(), "星　尘", "尘埃聚成轨迹"),
        ("2026-12-31_年轮海报_其四_经纬_9x16.html", weave(), "经　纬", "横是时间，纵是事件")]

for name, body, mark, sub in jobs:
    p = os.path.join(DST, name)
    io.open(p, "w", encoding="utf-8").write(page(body, mark, sub))
    print("WROTE", name, os.path.getsize(p), "bytes")
print("done")