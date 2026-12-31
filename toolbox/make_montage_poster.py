# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 蒙太奇信息图海报（母题：九格满，三格空）

上半：2026 的九格蒙太奇，每格一个抽象小图形 ＋ 一条真实指标（已复算）。
下半：2027 的三格只画了边框，里面是空的 —— 「还没」比「已有」更醒目。
确定性随机（seed 固定）→ 可复现可调参。走 graphic-design 七步管线。
"""
import io
import math
import os
import random
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2026-12-31_蒙太奇_再见2026与你好2027_9x16.html")
rng = random.Random(20270101)

PAPER, INK, ORANGE, GREY, GOLD = "#f6f4ef", "#16191e", "#c8621c", "#7b818a", "#9a7420"
FRAME_BG = "#fbf9f4"


# ---------------------------------------------------------------- 九个小图形
def g_memory(x, y):
    """记忆：同心弧"""
    o = []
    for i in range(5):
        r = 12 + i * 6
        o.append('  <path d="M %.1f %.1f a %.1f %.1f 0 0 1 %.1f 0" fill="none" stroke="%s" stroke-width="1.6" opacity=".%.0f" stroke-linecap="round"/>'
                 % (x - r, y, r, r, r * 1.4, INK, 80 - i * 11))
    return "\n".join(o)


def g_knowledge(x, y):
    """知识：点阵"""
    o = []
    for r in range(4):
        for c in range(4):
            if (r + c) % 3 == 0:
                continue
            o.append('  <circle cx="%.1f" cy="%.1f" r="2.2" fill="%s" opacity=".%.0f"/>'
                     % (x - 15 + c * 10, y - 15 + r * 10, INK, 70 if r + c < 4 else 40))
    return "\n".join(o)


def g_skill(x, y):
    """技能：散落的短线"""
    o = []
    for k in range(11):
        a = rng.uniform(0, math.pi * 2)
        rr = rng.uniform(4, 22)
        px, py = x + math.cos(a) * rr, y + math.sin(a) * rr
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.8" opacity=".%.0f" stroke-linecap="round"/>'
                 % (px - 3, py - 3, px + 3, py + 3, ORANGE if k % 4 == 0 else INK, 80 - k * 4))
    return "\n".join(o)


def g_selfcheck(x, y):
    """自检：环 ＋ 勾"""
    o = ['  <circle cx="%.1f" cy="%.1f" r="19" fill="none" stroke="%s" stroke-width="1.8" opacity=".62"/>' % (x, y, INK)]
    o.append('  <path d="M %.1f %.1f l 6 7 l 12 -14" fill="none" stroke="%s" stroke-width="2.6" opacity=".90" stroke-linecap="round" stroke-linejoin="round"/>'
             % (x - 8, y + 1, ORANGE))
    return "\n".join(o)


def g_graph(x, y):
    """图谱：节点与边"""
    nodes = [(x - 16, y - 8), (x + 6, y - 17), (x + 17, y + 6), (x - 6, y + 16), (x + 1, y - 1)]
    o = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if (i + j) % 2 == 0:
                o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".26"/>'
                         % (nodes[i][0], nodes[i][1], nodes[j][0], nodes[j][1], INK))
    for k, (px, py) in enumerate(nodes):
        o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".%.0f"/>'
                 % (px, py, 4.4 if k == 4 else 2.8, ORANGE if k == 4 else INK, 92 if k == 4 else 66))
    return "\n".join(o)


def g_tool(x, y):
    """工具：齿轮感"""
    o = ['  <circle cx="%.1f" cy="%.1f" r="13" fill="none" stroke="%s" stroke-width="2" opacity=".72"/>' % (x, y, INK)]
    for k in range(6):
        a = k * math.pi / 3
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".60" stroke-linecap="round"/>'
                 % (x + math.cos(a) * 13, y + math.sin(a) * 13, x + math.cos(a) * 21, y + math.sin(a) * 21, INK))
    o.append('  <circle cx="%.1f" cy="%.1f" r="4.6" fill="%s" opacity=".85"/>' % (x, y, ORANGE))
    return "\n".join(o)


def g_research(x, y):
    """研判：堆叠条"""
    o = []
    hs = [30, 21, 26, 14]
    for k, hh in enumerate(hs):
        o.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="3.6" rx="1.8" fill="%s" opacity=".%.0f"/>'
                 % (x - 18, y + 12 - k * 8.4, hh, ORANGE if k == 0 else INK, 90 if k == 0 else 60 - k * 6))
    return "\n".join(o)


def g_region(x, y):
    """区域：不规则轮廓 ＋ 点"""
    pts = []
    for k in range(7):
        a = 2 * math.pi * k / 7
        r = rng.uniform(12, 21)
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.9))
    d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:]) + " Z"
    o = ['  <path d="%s" fill="none" stroke="%s" stroke-width="1.8" opacity=".66"/>' % (d, INK)]
    for px, py in pts[::2]:
        o.append('  <circle cx="%.1f" cy="%.1f" r="2.6" fill="%s" opacity=".88"/>' % (px, py, ORANGE))
    return "\n".join(o)


def g_voice(x, y):
    """口述：波形"""
    o = []
    for k in range(13):
        h = 4 + abs(math.sin(k * 1.1)) * 26 * rng.uniform(0.5, 1.0)
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.2" opacity=".%.0f" stroke-linecap="round"/>'
                 % (x - 19 + k * 3.2, y - h / 2, x - 19 + k * 3.2, y + h / 2, ORANGE if k in (4, 5, 6) else INK, 88 if k in (4, 5, 6) else 58))
    return "\n".join(o)


FRAMES_2026 = [
    ("记忆", "78 个章节 ＋ 自记 178 篇", "七到九月，最疯长的一季", g_memory),
    ("知识", "19 个载体 9,668 件", "地图、方法、语料，各归其位", g_knowledge),
    ("技能", "156 个（含外部 25）", "装进来的每一个都带来源标注", g_skill),
    ("自检", "104 条断言", "改完必跑，跑不过就不交", g_selfcheck),
    ("图谱", "25,002 节点 37,051 边", "只做关系型资产的检索底座", g_graph),
    ("工具", "543 个脚本", "弹窗、口径、归零，都归它管", g_tool),
    ("研判", "29 章 257 处引用", "零断链，逐条回到原文", g_research),
    ("区域", "46 个样本 9 个市场", "每个结论，都能落到一个点上", g_region),
    ("口述", "五倍实时成纪要", "说完就有了，不必再整理一遍", g_voice),
]

FRAMES_2027 = [
    ("还没写完的", "空着的那一格，等着被填"),
    ("还没走到的", "路尽头散成尘，尘里有方向"),
    ("还没说出口的", "先不说，也算数"),
]


def frame(x, y, w, h, rot, label, line1, line2, glyph, accent=False):
    """一格：纸片 ＋ 细边 ＋ 小图形 ＋ 文字。轻微旋转 → 蒙太奇拼贴感。"""
    gx, gy = x + 40, y + h / 2
    g = glyph(gx, gy) if glyph else ""
    tx = x + 78
    lab_col = ORANGE if accent else INK
    return """  <g transform="rotate(%.2f %.1f %.1f)">
    <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s" stroke="%s" stroke-width="1" opacity=".96"/>
    <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".26"/>
%s
    <text x="%.1f" y="%.1f" font-size="25" font-weight="700" fill="%s" letter-spacing="1">%s</text>
    <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="#6b7078" letter-spacing=".5">%s</text>
    <text x="%.1f" y="%.1f" font-size="18" font-weight="600" fill="#9aa0a7" letter-spacing=".5">%s</text>
  </g>""" % (rot, x + w / 2, y + h / 2,
                x, y, w, h, FRAME_BG, INK,
                x + 14, y + h - 14, x + w - 14, y + h - 14, ORANGE if accent else "#c9c3b6",
                g,
                tx, y + 46, lab_col, label,
                tx, y + 82, line1,
                tx, y + 112, line2)


def open_frame(x, y, w, h, rot, label, sub):
    """2027 的格：只画边，里面空着。"""
    cx, cy = x + 52, y + h / 2
    o = []
    # 一个没画完的圈（留缺口）
    r = 24
    gap = 0.55
    a0 = -math.pi / 2 + gap
    a1 = a0 + 2 * math.pi * (1 - gap)
    pts = []
    for k in range(49):
        a = a0 + (a1 - a0) * k / 48
        pts.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
    o.append('  <path d="%s" fill="none" stroke="%s" stroke-width="1.8" opacity=".34" stroke-dasharray="5 4"/>' % (d, GREY))
    gx = cx + math.cos(a0) * r
    gy = cy + math.sin(a0) * r
    o.append('  <circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" opacity=".9"/>' % (gx, gy, ORANGE))
    return """  <g transform="rotate(%.2f %.1f %.1f)">
    <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="none" stroke="%s" stroke-width="1.2" stroke-dasharray="6 5" opacity=".42"/>
%s
    <text x="%.1f" y="%.1f" font-size="24" font-weight="700" fill="%s" letter-spacing="1">%s</text>
    <text x="%.1f" y="%.1f" font-size="18" font-weight="600" fill="#a5aab0" letter-spacing=".5">%s</text>
  </g>""" % (rot, x + w / 2, y + h / 2,
                x, y, w, h, GREY,
                "\n".join(o),
                x + 92, y + 56, INK, label,
                x + 92, y + 90, sub)


svg = []

# ---- 2026 九格蒙太奇（3×3，轻微旋转 ＝ 拼贴）
FX, FY, FW, FH, GAP = 62, 336, 316, 190, 18
rots = [-1.6, 1.1, -0.8, 1.5, -1.2, 0.9, 1.3, -1.4, 0.6]
for i, (lab, l1, l2, g) in enumerate(FRAMES_2026):
    c, r = i % 3, i // 3
    x = FX + c * (FW + GAP) + rng.uniform(-4, 4)
    y = FY + r * (FH + GAP) + rng.uniform(-4, 4)
    svg.append(frame(x, y, FW, FH, rots[i], lab, l1, l2, g))

# ---- 分隔：一条虚线 ＋ 年份切换
DY = 966
svg.append('  <line x1="62" y1="%.1f" x2="1018" y2="%.1f" stroke="%s" stroke-width="1" stroke-dasharray="2 7" opacity=".40"/>' % (DY, DY, GREY))
svg.append('  <circle cx="540" cy="%.1f" r="4.2" fill="%s" opacity=".85"/>' % (DY, ORANGE))

# ---- 2027 三格（空）
OX, OY, OW, OH, OGAP = 62, 1024, 316, 226, 18
for i, (lab, sub) in enumerate(FRAMES_2027):
    x = OX + i * (OW + OGAP)
    y = OY + rng.uniform(-5, 5)
    svg.append(open_frame(x, y, OW, OH, [-1.3, 0.8, -0.6][i], lab, sub))

# ---- 2027 三行展望
OUT_LINES = ["未完的，先空着", "该查的，一条一条查", "走过的弯路，都算数"]
for i, ln in enumerate(OUT_LINES):
    y = 1352 + i * 62
    svg.append('  <circle cx="70" cy="%.1f" r="3.4" fill="%s" opacity=".80"/>' % (y - 8, ORANGE if i == 0 else INK))
    svg.append('  <text x="92" y="%.1f" font-size="27" font-weight="700" fill="%s" letter-spacing="2">%s</text>' % (y, INK, ln))

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC","STSong","PingFang SC","Microsoft YaHei",serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .kicker { left:60px; top:74px; font-size:18px; font-weight:700; color:%(orange)s; letter-spacing:8px; line-height:1.34; }
  .title { left:58px; top:110px; font-size:92px; font-weight:700; letter-spacing:6px; line-height:1.02; }
  .sub { left:62px; top:238px; font-size:20px; font-weight:600; color:#6b7078; letter-spacing:3px; line-height:1.36; }
  .y27 { left:62px; top:982px; font-size:19px; font-weight:700; color:%(orange)s; letter-spacing:6px; line-height:1.34; }
  .note { left:62px; bottom:58px; font-size:16px; font-weight:600; color:#8a8f96; letter-spacing:2px; line-height:1.4; }
  .sign { right:58px; bottom:54px; font-size:15px; font-weight:700; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.6; }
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
      <stop offset="0%%" stop-color="%(paper)s" stop-opacity=".70"/><stop offset="22%%" stop-color="%(paper)s" stop-opacity="0"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
  <circle cx="884" cy="236" r="306" fill="url(#lamp)" opacity=".58"/>
%(svg)s
  <rect x="0" y="0" width="1080" height="340" fill="url(#fade)"/>
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".55"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">二 〇 二 六 · 岁 末</div>
  <div class="t title">再见 2026</div>
  <div class="t sub">这一年，装进九格</div>
  <div class="t y27">二 〇 二 七 · 还 空 着</div>
  <div class="t note">留白不是没做完，是还没开始。</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY, "gold": GOLD,
    "svg": "\n".join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
print("2026 frames", len(FRAMES_2026), "| 2027 open frames", len(FRAMES_2027))
