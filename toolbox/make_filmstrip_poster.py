# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 蒙太奇海报（镜头碎片拼贴）

十二个镜头以**不同景别、不同尺寸、不同倾角**沿对角线散落，互相叠压遮挡 —— 剪辑感，不是卡片墙。
前九个已曝光（2026），后三个是空白片（2027，还没发生）。
无数字、无表格、无统一边框。确定性随机（seed 固定）→ 可复现。
"""
import io
import math
import os
import random
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2026-12-31_胶片蒙太奇_再见2026与你好2027_9x16.html")
rng = random.Random(20270101)

PAPER, INK, ORANGE, GREY, GOLD = "#f6f4ef", "#16191e", "#c8621c", "#7b818a", "#9a7420"
FRAME_BG = "#fbf9f4"

NFRAME = 12


def m_rings(cx, cy):
    o = []
    for i in range(7):
        r = 16 + i * 15
        o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="%s" stroke-width="1.5" opacity=".%.0f"/>'
                 % (cx, cy, r, ORANGE if i == 3 else INK, 70 - i * 6))
    return "\n".join(o)


def m_ripple(cx, cy):
    o = []
    for i in range(8):
        r = 12 + i * 16
        pts = []
        for k in range(25):
            a = 2 * math.pi * k / 24
            rr = r * (1 + 0.13 * math.sin(a * 3 + i * 0.6))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.92))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        o.append('  <path d="%s" fill="none" stroke="%s" stroke-width="1.5" opacity=".%.0f"/>'
                 % (d, INK, 72 - i * 7))
    return "\n".join(o)


def m_dust(cx, cy):
    o = []
    for k in range(230):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 52
        x, y = cx + math.cos(a) * rr * 1.25, cy + math.sin(a) * rr * 0.9
        o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".%.0f"/>'
                 % (x, y, rng.uniform(0.8, 2.4), ORANGE if k % 9 == 0 else INK, rng.uniform(0.2, 0.8)))
    return "\n".join(o)


def m_grid(cx, cy):
    o = []
    for k in range(9):
        y = cy - 88 + k * 22
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.1" opacity=".%.0f"/>'
                 % (cx - 92, y, cx + 92, y, INK, 62 if k % 3 else 40))
    for k in range(6):
        x = cx - 88 + k * 35
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.1" opacity=".%.0f"/>'
                 % (x, cy - 92, x, cy + 92, INK, 58 if k % 3 else 36))
    return "\n".join(o)


def m_lamp(cx, cy):
    o = ['  <circle cx="%.1f" cy="%.1f" r="76" fill="%s" opacity=".16"/>' % (cx, cy, ORANGE),
         '  <circle cx="%.1f" cy="%.1f" r="38" fill="%s" opacity=".34"/>' % (cx, cy, ORANGE),
         '  <circle cx="%.1f" cy="%.1f" r="9" fill="%s" opacity=".92"/>' % (cx, cy, GOLD)]
    for k in range(34):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 26
        o.append('  <circle cx="%.1f" cy="%.1f" r="1.3" fill="%s" opacity="%.2f"/>'
                 % (cx + math.cos(a) * rr * 1.3, cy + math.sin(a) * rr, GOLD, rng.uniform(0.2, 0.7)))
    return "\n".join(o)


def m_sail(cx, cy):
    o = ['  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.4" opacity=".86"/>'
         % (cx - 56, cy - 92, cx - 56, cy + 96, INK)]
    sail = []
    for k in range(19):
        t = k / 18.0
        sail.append((cx - 46 + 140 * t, cy - 78 + 56 * (t ** 1.6)))
    for k in range(18, -1, -1):
        t = k / 18.0
        sail.append((cx - 46 + 140 * t, cy - 78 + 96 * (t ** 0.6)))
    d = "M %.1f %.1f " % sail[0] + " ".join("L %.1f %.1f" % q for q in sail[1:]) + " Z"
    o.append('  <path d="%s" fill="%s" opacity=".15"/>' % (d, INK))
    o.append('  <path d="%s" fill="none" stroke="%s" stroke-width="1.8" opacity=".74"/>' % (d, INK))
    return "\n".join(o)


def m_hearth(cx, cy):
    o = []
    for k in range(7):
        a = -math.pi / 2 + k * math.pi / 6
        x, y = cx + math.cos(a) * 96, cy + math.sin(a) * 96
        o.append('  <circle cx="%.1f" cy="%.1f" r="15" fill="none" stroke="%s" stroke-width="1.7" opacity=".58"/>' % (x, y, INK))
    o.append('  <circle cx="%.1f" cy="%.1f" r="48" fill="%s" opacity=".24"/>' % (cx, cy, ORANGE))
    o.append('  <circle cx="%.1f" cy="%.1f" r="17" fill="%s" opacity=".80"/>' % (cx, cy, ORANGE))
    for k in range(60):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 26
        o.append('  <circle cx="%.1f" cy="%.1f" r="1.4" fill="%s" opacity="%.2f"/>'
                 % (cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8, GOLD, rng.uniform(0.2, 0.8)))
    return "\n".join(o)


def m_river(cx, cy):
    o = []
    for k in range(9):
        pts = []
        y0 = cy - 74 + k * 19
        for j in range(21):
            t = j / 20.0
            pts.append((cx - 104 + t * 208, y0 + 6 * math.sin(t * 4.6 * math.pi + k)))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        o.append('  <path d="%s" fill="none" stroke="%s" stroke-width="1.4" opacity=".%.0f"/>'
                 % (d, GREY if k % 3 else INK, 58 - k * 4))
    for rx, ry, rr in ((cx - 48, cy + 22, 15), (cx + 26, cy - 12, 19), (cx + 76, cy + 46, 11)):
        o.append('  <ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s" opacity=".82"/>'
                 % (rx, ry, rr, rr * 0.72, INK))
    return "\n".join(o)


def m_paper(cx, cy):
    """纸的纤维：2026 的最后一种质感"""
    o = []
    for k in range(16):
        x = cx - 100 + k * 13
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity="%.2f"/>'
                 % (x, cy - 96, x + rng.uniform(-10, 10), cy + 96, GREY, rng.uniform(0.16, 0.5)))
    o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".74"/>'
             % (cx + 22, cy - 100, cx + 22, cy + 100, ORANGE))
    return "\n".join(o)


SHOTS = [m_rings, m_ripple, m_dust, m_grid, m_lamp, m_sail, m_hearth, m_river, m_paper]


svg = []

# ---- 镜头碎片：景别不一、尺寸不一、倾角不一、互相叠压（剪辑感）
# 打散到全画面：中心密、边缘疏；部分出界（跳切感）；部分不画框（破卡片墙）
SHOTS_LAYOUT = [
    # (x, y, w, h, rot, shot_index, mode)  mode: n 常规 ｜ d 负片(暗底反白) ｜ b 破框(溢出) ｜ e 空片
    (26, 262, 300, 158, -3.2, 0, "n"),        # 左缘，几乎贴边
    (352, 292, 196, 118, 2.4, 1, "d"),        # 负片：暗底反白
    (578, 258, 250, 134, -2.0, 2, "n"),
    (846, 292, 262, 152, 3.4, 3, "b"),        # 右缘出界 ＋ 破框
    (84, 442, 178, 214, -4.2, 4, "n"),         # 竖幅特写
    (268, 424, 356, 226, 1.6, 5, "d"),        # 超大景 ＋ 负片（画面重心）
    (648, 440, 192, 130, -1.2, 6, "n"),
    (812, 458, 262, 130, 2.6, 7, "e"),
    (132, 690, 302, 150, 2.0, 8, "b"),         # 破框
    (452, 664, 210, 122, -2.4, 2, "n"),        # 重复景别（跳切）
    (686, 656, 244, 140, 1.4, 4, "n"),
    (36, 876, 248, 138, 1.8, 1, "n"),
    (330, 848, 116, 82, -1.2, 6, "d"),         # 极小景 ＋ 负片
    (486, 866, 268, 146, 2.4, 0, "b"),
    (778, 852, 104, 74, -1.0, 3, "d"),        # 极小景
    # ↓ 空镜头：2027 还没曝光
    (140, 1078, 252, 140, -2.4, -1, "e"),
    (470, 1050, 214, 124, 1.8, -1, "e"),
    (742, 1092, 302, 150, -1.2, -1, "e"),
    (258, 1288, 234, 134, 2.2, -1, "e"),
    (556, 1296, 240, 138, -2.0, -1, "e"),
    # ↓ 2026 的余片，撑住画面下缘
    (86, 1378, 238, 136, -1.6, 5, "n"),
    (348, 1432, 268, 142, 2.8, 7, "d"),
    (660, 1400, 214, 128, -1.4, 6, "b"),
]

# 不画完整框的碎片（破「卡片墙」）：只留内容 ＋ 一条边
NOFRAME = {3, 8, 12, 13, 16, 22}

for i, (fx, fy, fw, fh, rot, si, mode) in enumerate(SHOTS_LAYOUT):
    fx += rng.uniform(-14, 14)
    fy += rng.uniform(-12, 12)
    rot += rng.uniform(-1.4, 1.4)
    exposed = mode != "e"
    dark = mode == "d"
    svg.append('  <g transform="rotate(%.2f %.1f %.1f)">' % (rot, fx + fw / 2, fy + fh / 2))
    # 片底 ＋ 细边（部分碎片不画框 → 不像卡片墙）
    bg = INK if dark else (FRAME_BG if exposed else PAPER)
    if i in NOFRAME:
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity=".%.0f"/>'
                   % (fx, fy, fw, fh, bg, 96 if dark else 55))
        svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.3" opacity=".58"/>'
                   % (fx, fy, fx, fy + fh, INK if exposed and not dark else GREY))
    else:
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="1.3" opacity=".95"/>'
                   % (fx, fy, fw, fh, bg, GREY if dark else (INK if exposed else GREY)))
    if exposed:
        # 景别：全景 / 中景 / 特写（母题缩放不同）
        scale = min(fw, fh) / 190.0 * rng.uniform(0.82, 1.06)
        if mode == "b":
            scale *= 1.55                       # 破框：内容冲出片框
        cxx = fx + fw / 2 + rng.uniform(-10, 10)
        cyy = fy + fh / 2 + rng.uniform(-8, 8)
        motif = SHOTS[si](cxx, cyy)
        if dark:
            # 负片：暗底 ＋ 母题作遮罩反白
            mid = "mk%d" % i
            svg.append('  <defs><mask id="%s"><g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">%s</g></mask></defs>'
                       % (mid, cxx, cyy, scale, -cxx, -cyy, motif))
            svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#f6f4ef" mask="url(#%s)" opacity=".88"/>'
                       % (fx, fy, fw, fh, mid))
            svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity=".16"/>'
                       % (fx, fy, fw, fh, ORANGE))
        else:
            svg.append('  <g transform="translate(%.1f %.1f) scale(%.3f) translate(%.1f %.1f)">%s</g>'
                       % (cxx, cyy, scale, -cxx, -cyy, motif))
            # 曝光不匀（暗角）＋ 偶发偏色
            svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="url(#exp)" opacity="%.2f"/>'
                       % (fx, fy, fw, fh, 0.50 + rng.uniform(-0.18, 0.30)))
            if rng.random() < 0.55:
                svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="%.2f"/>'
                           % (fx, fy, fw, fh, ORANGE, rng.uniform(0.04, 0.11)))
    else:
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="none" stroke="%s" stroke-width="1" stroke-dasharray="6 6" opacity=".38"/>'
                   % (fx + 14, fy + 14, fw - 28, fh - 28, GREY))
        svg.append('  <circle cx="%.1f" cy="%.1f" r="4.6" fill="%s" opacity=".88"/>'
                   % (fx + fw / 2 + rng.uniform(-34, 34), fy + fh / 2 + rng.uniform(-32, 32), ORANGE))
    svg.append('  </g>')

# ---- 齿孔条：作为胶片暗示的点缀，不再是整条边框
for k in range(4):
    hx = rng.choice([rng.uniform(90, 190), rng.uniform(880, 980)])
    hy = rng.uniform(420, 1560)
    rot = rng.uniform(-14, 14)
    n = rng.randint(3, 6)
    svg.append('  <g transform="rotate(%.1f %.1f %.1f)">' % (rot, hx, hy))
    for j in range(n):
        svg.append('  <rect x="%.1f" y="%.1f" width="13" height="19" rx="3" fill="%s" opacity="%.2f"/>'
                   % (hx, hy + j * 30, INK, rng.uniform(0.16, 0.30)))
    svg.append('  </g>')

# ---- 飘散的碎片（拼贴感，避开左上标题区）
for k in range(11):
    fx = rng.choice([rng.uniform(58, 218), rng.uniform(830, 1016)])
    fy = rng.uniform(330, 1760)
    fw = rng.uniform(70, 168)
    fh = rng.uniform(50, 132)
    rot = rng.uniform(-24, 24)
    op = rng.uniform(0.16, 0.42)
    kind = rng.choice(["arc", "dot", "line"])
    if kind == "arc":
        svg.append('  <g transform="rotate(%.1f %.1f %.1f)"><path d="M %.1f %.1f a %.1f %.1f 0 0 1 %.1f 0" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f"/></g>'
                     % (rot, fx, fy, fx, fy + fh / 2, fw / 2, fh / 2, fw * 0.8, ORANGE if k % 3 == 0 else INK, rng.uniform(1.2, 2.6), op))
    elif kind == "dot":
        svg.append('  <g transform="rotate(%.1f %.1f %.1f)"><circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/></g>'
                     % (rot, fx, fy, fx, fy, rng.uniform(16, 44), ORANGE if k % 4 == 0 else INK, op))
    else:
        svg.append('  <g transform="rotate(%.1f %.1f %.1f)"><line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f"/></g>'
                     % (rot, fx, fy, fx, fy, fx + fw, fy + fh * 0.3, ORANGE if k % 5 == 0 else INK, rng.uniform(1.2, 2.4), op))

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC","STSong","PingFang SC","Microsoft YaHei",serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .kicker { left:58px; top:80px; font-size:18px; font-weight:700; color:%(orange)s; letter-spacing:8px; line-height:1.34; }
  .title { left:56px; top:116px; font-size:96px; font-weight:700; letter-spacing:6px; line-height:1.02; }
  .title27 { right:56px; bottom:96px; font-size:60px; font-weight:700; letter-spacing:5px; line-height:1.04; color:%(ink)s; opacity:.92; }
  .note { left:60px; bottom:100px; font-size:17px; font-weight:600; color:#8a8f96; letter-spacing:2px; line-height:1.4; }
  .sign { right:58px; bottom:56px; font-size:15px; font-weight:700; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.6; }
</style></head><body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="glow" cx="50%%" cy="50%%" r="64%%">
      <stop offset="0%%" stop-color="#fffdf6"/><stop offset="55%%" stop-color="#f9f5ec"/><stop offset="100%%" stop-color="#f0ebe0"/>
    </radialGradient>
    <radialGradient id="lamp" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0%%" stop-color="#f7d3a2" stop-opacity=".80"/><stop offset="52%%" stop-color="#f0c08a" stop-opacity=".20"/><stop offset="100%%" stop-color="#f0c08a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vig" cx="50%%" cy="47%%" r="74%%">
      <stop offset="56%%" stop-color="#c9c0ad" stop-opacity="0"/><stop offset="100%%" stop-color="#b3a894" stop-opacity=".42"/>
    </radialGradient>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%%" stop-color="%(paper)s" stop-opacity=".66"/><stop offset="20%%" stop-color="%(paper)s" stop-opacity="0"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <radialGradient id="exp" cx="50%%" cy="46%%" r="72%%">
      <stop offset="0%%" stop-color="#ffffff" stop-opacity="0"/><stop offset="62%%" stop-color="#c9c0ad" stop-opacity=".12"/><stop offset="100%%" stop-color="#9a927f" stop-opacity=".42"/>
    </radialGradient>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
  <circle cx="884" cy="236" r="306" fill="url(#lamp)" opacity=".55"/>
%(svg)s
  <rect x="0" y="0" width="1080" height="330" fill="url(#fade)"/>
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".55"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".05" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">二 〇 二 六 · 岁 末</div>
  <div class="t title">再见 2026</div>
  <div class="t note">亮着的那些是这一年，空着的那些是明年</div>
  <div class="t title27">你好 2027</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY, "gold": GOLD,
    "svg": "\n".join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
print("shots", len(SHOTS), "blank frames", NFRAME - len(SHOTS))
