# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 成长信息图（数据蒙太奇）

七个模块化面板，全部只讲**我自己这一年怎么长出来的**：
投入节奏（每月/累计）、资产沉淀、能力维度体检、记忆与连接、明年的空位、一年的拐点。
不含任何业务／项目／客户的具体内容。
版式硬数值（Eric 2026-12-28）：主标题 62px｜段标题 27px｜正文 ≥19px｜纸底不用黑底｜色板 ≤4。
"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2026-12-31_成长信息图_再见2026与你好2027_9x16.html")

PAPER, INK, ORANGE, GREY = "#f6f4ef", "#16191e", "#c8621c", "#7b818a"
PANEL_BG, PANEL_LINE, TRACK = "#fbf9f4", "#e2ddd0", "#e8e3d7"

W, H = 1080, 1920
M = 52

# ---------------------------------------------------------------- 数据（当场复算 / 工具复算）
COMMITS = [0, 25, 64, 38, 29, 2, 34, 2, 0, 84, 62, 247]
TOTAL_COMMITS = sum(COMMITS)
CUM = []
_s = 0
for v in COMMITS:
    _s += v
    CUM.append(_s)

N_SKILL, N_ASSERT, N_RULE, N_SCRIPT = 156, 104, 87, 769
N_MEM, KB_CARRIER, GRAPH_NODE, GRAPH_EDGE = 79, 19, 25002, 37051

READINESS = [("分析层", 100), ("机制层", 100), ("推导层", 95),
             ("数据层", 70), ("覆盖层", 55), ("缺口层", 25)]
GAPS = [("数据层", 70), ("覆盖层", 55), ("缺口层", 25)]
TURNS = [("二月", 25, "起步"), ("十月", 84, "提速"), ("十二月", 247, "峰值")]

svg = []


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def panel(x, y, w, h, title, unit=""):
    o = ['  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="5" fill="%s" stroke="%s" stroke-width="1"/>'
         % (x, y, w, h, PANEL_BG, PANEL_LINE)]
    o.append('  <text x="%.1f" y="%.1f" font-size="27" font-weight="700" fill="%s" letter-spacing="1">%s</text>'
             % (x + 22, y + 42, INK, esc(title)))
    if unit:
        o.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="end" letter-spacing=".5">%s</text>'
                 % (x + w - 22, y + 40, GREY, esc(unit)))
    return o


def num_label(x, y, num, label, nsize=44, color=INK, label_gap=30):
    """大数字 + 下方标签。行距由调用方保证：数字高 nsize，标签基线 +label_gap。"""
    o = ['  <text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s" letter-spacing="-1">%s</text>'
         % (x, y, nsize, color, esc(num))]
    o.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" letter-spacing=".5">%s</text>'
             % (x, y + label_gap, GREY, esc(label)))
    return o


# ================================================================ P1 每月投入
px, py, pw, ph = M, 250, W - 2 * M, 300
svg += panel(px, py, pw, ph, "每月投入", "次 · 全年 %d · 实测" % TOTAL_COMMITS)
base = py + ph - 54
top = py + 76
bw = (pw - 56) / 12.0
mx = max(COMMITS)
for i, v in enumerate(COMMITS):
    bx = px + 28 + i * bw + bw * 0.16
    bwid = bw * 0.56
    if v <= 0:
        svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".40"/>'
                   % (bx, base - 4, bx + bwid, base - 4, GREY))
    else:
        bh = (base - top) * v / mx
        col = ORANGE if v == mx else INK
        op = 0.92 if v == mx else 0.68
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="%s" opacity="%.2f"/>'
                   % (bx, base - bh, bwid, bh, col, op))
        if v == mx:
            svg.append('  <text x="%.1f" y="%.1f" font-size="22" font-weight="700" fill="%s" text-anchor="middle">%d</text>'
                       % (bx + bwid / 2, base - bh - 12, ORANGE, v))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (bx + bwid / 2, base + 26, GREY, i + 1))
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2" opacity=".45"/>'
           % (px + 22, base, px + pw - 22, base, INK))

# ================================================================ P2 累计投入
px2, py2, pw2, ph2 = M, 566, 470, 268
svg += panel(px2, py2, pw2, ph2, "累计投入", "次")
base2 = py2 + ph2 - 46
top2 = py2 + 76
apx, apw = px2 + 26, pw2 - 52
pts = []
for i, v in enumerate(CUM):
    x = apx + apw * i / 11.0
    y = base2 - (base2 - top2) * v / CUM[-1]
    pts.append((x, y))
area = "M %.1f %.1f " % (pts[0][0], base2) + " ".join("L %.1f %.1f" % p for p in pts) + " L %.1f %.1f Z" % (pts[-1][0], base2)
svg.append('  <path d="%s" fill="%s" opacity=".14"/>' % (area, INK))
svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2.2" opacity=".85"/>'
           % ("M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % p for p in pts), INK))
for i in (0, 3, 6, 9, 11):
    x, y = pts[i]
    svg.append('  <circle cx="%.1f" cy="%.1f" r="3.6" fill="%s" opacity=".%0.f"/>' % (x, y, ORANGE if i == 11 else INK, 95 if i == 11 else 70))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (x, base2 + 26, GREY, i + 1))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">%d</text>'
           % (apx + apw, pts[-1][1] - 12, INK, CUM[-1]))

# ================================================================ P3 资产沉淀
px3, py3, pw3, ph3 = M + 470 + 14, 566, W - 2 * M - 470 - 14, 268
svg += panel(px3, py3, pw3, ph3, "资产沉淀", "个 · 当场复算")
stats = [(str(N_SKILL), "技能"), (str(N_ASSERT), "自检断言"),
         (str(N_RULE), "纪律条款"), (str(N_SCRIPT), "工具脚本")]
for i, (num, lab) in enumerate(stats):
    c, r = i % 2, i // 2
    svg += num_label(px3 + 26 + c * 232, py3 + 118 + r * 96, num, lab, 44, INK, 30)

# ================================================================ P4 能力维度
px4, py4, pw4, ph4 = M, 850, 640, 306
svg += panel(px4, py4, pw4, ph4, "能力维度体检", "%")
bx4 = px4 + 118
bw4 = pw4 - 118 - 82
for i, (lab, v) in enumerate(READINESS):
    y = py4 + 80 + i * 28
    gap = lab == "缺口层"
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="%s" fill="%s" text-anchor="end">%s</text>'
               % (px4 + 104, y + 6, "700" if gap else "600", ORANGE if gap else INK, lab))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="13" rx="6.5" fill="%s"/>' % (bx4, y - 8, bw4, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="13" rx="6.5" fill="%s" opacity=".90"/>'
               % (bx4, y - 8, bw4 * v / 100.0, ORANGE if gap else INK))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%d</text>'
               % (bx4 + bw4 + 14, y + 6, ORANGE if gap else INK, v))

# ================================================================ P5 记忆与连接
px5, py5, pw5, ph5 = M + 640 + 14, 850, W - 2 * M - 640 - 14, 306
svg += panel(px5, py5, pw5, ph5, "记忆与连接", "注册表")
kstats = [(str(N_MEM), "记忆章节"), (str(KB_CARRIER), "知识载体"),
          ("{:,}".format(GRAPH_NODE), "连接节点"), ("{:,}".format(GRAPH_EDGE), "连接边")]
for i, (num, lab) in enumerate(kstats):
    svg += num_label(px5 + 24, py5 + 92 + i * 58, num, lab, 30, INK, 26)

# ================================================================ P6 明年的空位
px6, py6, pw6, ph6 = M, 1172, W - 2 * M, 286
svg += panel(px6, py6, pw6, ph6, "明年的空位", "还差多少")
for i, (lab, v) in enumerate(GAPS):
    y = py6 + 92 + i * 66
    track_x = px6 + 176
    track_w = pw6 - 176 - 150
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s">%s</text>'
               % (px6 + 24, y + 6, INK, lab))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="%s"/>' % (track_x, y - 9, track_w, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="%s" opacity=".90"/>'
               % (track_x, y - 9, track_w * v / 100.0, INK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="5 5"/>'
               % (track_x + track_w * v / 100.0, y - 9, track_w * (100 - v) / 100.0, ORANGE))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">还差 %d</text>'
               % (px6 + pw6 - 24, y + 6, ORANGE, 100 - v))

# ================================================================ P7 一年的拐点
px7, py7, pw7, ph7 = M, 1474, W - 2 * M, 270
svg += panel(px7, py7, pw7, ph7, "一年的拐点", "三个刻度")
axis_y = py7 + 178
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4" opacity=".40"/>'
           % (px7 + 40, axis_y, px7 + pw7 - 40, axis_y, INK))
for i, (mon, val, word) in enumerate(TURNS):
    cx = px7 + 190 + i * 300
    col = ORANGE if i == 2 else INK
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".70"/>'
               % (cx, axis_y, cx, axis_y - 34, col))
    svg.append('  <circle cx="%.1f" cy="%.1f" r="7" fill="%s"/>' % (cx, axis_y, col))
    svg.append('  <text x="%.1f" y="%.1f" font-size="40" font-weight="700" fill="%s" text-anchor="middle" letter-spacing="-1">%d</text>'
               % (cx, axis_y - 50, col, val))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%s</text>'
               % (cx, axis_y + 30, GREY, mon))
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s" text-anchor="middle">%s</text>'
               % (cx, axis_y + 58, col, word))

# ================================================================ 页眉页脚
TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC","STSong","PingFang SC","Microsoft YaHei",serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .kicker { left:52px; top:62px; font-size:19px; font-weight:700; color:%(orange)s; letter-spacing:6px; line-height:1.34; }
  .title { left:50px; top:100px; font-size:62px; font-weight:700; letter-spacing:3px; line-height:1.14; }
  .sub { left:54px; top:186px; font-size:20px; font-weight:600; color:#6b7078; letter-spacing:2px; line-height:1.36; }
  .note { left:52px; bottom:56px; font-size:19px; font-weight:600; color:#8a8f96; letter-spacing:1px; line-height:1.4; }
  .sign { right:52px; bottom:52px; font-size:19px; font-weight:700; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.5; }
</style></head><body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="glow" cx="50%%" cy="42%%" r="70%%">
      <stop offset="0%%" stop-color="#fffdf6"/><stop offset="60%%" stop-color="#f9f5ec"/><stop offset="100%%" stop-color="#f1ece1"/>
    </radialGradient>
    <radialGradient id="vig" cx="50%%" cy="46%%" r="76%%">
      <stop offset="62%%" stop-color="#c9c0ad" stop-opacity="0"/><stop offset="100%%" stop-color="#b3a894" stop-opacity=".34"/>
    </radialGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
%(svg)s
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".5"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".035" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">二 〇 二 六 年 终 盘 点</div>
  <div class="t title">再见 2026，你好 2027</div>
  <div class="t sub">这一年，我长成了什么样</div>
  <div class="t note">口径：git 实测 ＋ 现场复算 ＋ 知识库注册表；as-of 2026-12-31</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY,
    "svg": chr(10).join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
print("commits", COMMITS, "total", TOTAL_COMMITS)
