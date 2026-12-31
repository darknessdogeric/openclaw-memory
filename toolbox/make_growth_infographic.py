# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 成长信息图 v2（更细致）

九个面板，全部只讲我自己这一年怎么长出来的：
① 每月投入（按提交类型堆叠，12×5）② 类型总览（5 类占比）③ 纪律化曲线（月度类型前缀占比）
④ 累计投入 ⑤ 资产沉淀（自建/外部技能、断言、纪律、工具）⑥ 能力维度体检
⑦ 记忆与连接 ⑧ 明年的空位 ⑨ 一年的拐点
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

# ---------------------------------------------------------------- 实测数据
COMMITS = [0, 25, 64, 38, 29, 2, 34, 2, 0, 84, 62, 247]
TYPES = ["feat", "fix", "docs", "chore", "other"]
TYPE_MONTH = {
    "2026-02": {"other": 25}, "2026-03": {"other": 64},
    "2026-04": {"other": 37, "fix": 1}, "2026-05": {"other": 29},
    "2026-06": {"other": 2},
    "2026-07": {"other": 28, "feat": 4, "fix": 1, "chore": 1},
    "2026-08": {"other": 2}, "2026-09": {},
    "2026-10": {"docs": 22, "chore": 7, "fix": 39, "other": 7, "feat": 9},
    "2026-11": {"feat": 23, "fix": 11, "refactor": 1, "docs": 21, "chore": 6},
    "2026-12": {"docs": 66, "fix": 66, "chore": 15, "feat": 89, "other": 10, "test": 1},
}
TYPE_TOTAL = {"feat": 125, "fix": 118, "docs": 109, "chore": 29, "other": 204}
TOTAL_COMMITS = 587

CUM = []
_s = 0
for v in COMMITS:
    _s += v
    CUM.append(_s)

N_SKILL, N_EXT, N_MINE = 156, 74, 82
N_ASSERT, N_RULE, N_SCRIPT = 104, 29, 769
N_MEM, KB_CARRIER, GRAPH_NODE, GRAPH_EDGE = 79, 19, 25002, 37051

READINESS = [("分析层", 100), ("机制层", 100), ("推导层", 95),
             ("数据层", 70), ("覆盖层", 55), ("缺口层", 25)]
GAPS = [("数据层", 70), ("覆盖层", 55), ("缺口层", 25)]
TURNS = [("二月", 25, "起步"), ("十月", 84, "提速"), ("十二月", 247, "峰值")]

# 每月新增／删除行（git numstat 实测；单位：万行）
ADDS_W = [0.0, 19.4, 73.0, 41.5, 3.5, 118.5, 27.2, 0.0, 0.0, 4.1, 190.4, 120.8]
DELS_W = [0.0, 0.0, 15.1, 11.9, 1.3, 0.0, 20.2, 1.6, 0.0, 2.2, 1.9, 71.6]
ADD_TOTAL_W, DEL_TOTAL_W = 598.3, 126.0
PEAKS = [(5, "六月", 118), (10, "十一月", 190), (11, "十二月", 121)]

TYPE_STYLE = {
    "feat": (ORANGE, 0.95), "fix": (INK, 0.82), "docs": (INK, 0.52),
    "chore": (INK, 0.30), "other": (GREY, 0.26),
}
TYPE_LABEL = {"feat": "新能力", "fix": "修", "docs": "文档", "chore": "杂务", "other": "未分类"}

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
    o = ['  <text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s" letter-spacing="-1">%s</text>'
         % (x, y, nsize, color, esc(num))]
    o.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" letter-spacing=".5">%s</text>'
             % (x, y + label_gap, GREY, esc(label)))
    return o


# ================================================================ P1 每月投入（类型堆叠）
px, py, pw, ph = M, 250, W - 2 * M, 320
svg += panel(px, py, pw, ph, "每月投入", "次 · 按提交类型")
base = py + ph - 46
top = py + 108
bw = (pw - 56) / 12.0
mx = max(COMMITS)
for i, v in enumerate(COMMITS):
    bx = px + 28 + i * bw + bw * 0.14
    bwid = bw * 0.60
    if v <= 0:
        svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".40"/>'
                   % (bx, base - 4, bx + bwid, base - 4, GREY))
    else:
        acc = 0.0
        for t in ["other", "chore", "docs", "fix", "feat"]:
            n = TYPE_MONTH.get("2026-%02d" % (i + 1), {}).get(t, 0)
            if not n:
                continue
            seg = (base - top) * n / mx
            col, op = TYPE_STYLE[t]
            svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="%.2f"/>'
                       % (bx, base - acc - seg, bwid, seg + 0.6, col, op))
            acc += seg
        if v == mx:
            svg.append('  <text x="%.1f" y="%.1f" font-size="22" font-weight="700" fill="%s" text-anchor="middle">%d</text>'
                       % (bx + bwid / 2, base - acc - 12, ORANGE, v))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (bx + bwid / 2, base + 26, GREY, i + 1))
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.2" opacity=".45"/>'
           % (px + 22, base, px + pw - 22, base, INK))
# 图例
lx = px + 24
for t in ["feat", "fix", "docs", "chore", "other"]:
    col, op = TYPE_STYLE[t]
    svg.append('  <rect x="%.1f" y="%.1f" width="11" height="11" rx="2" fill="%s" opacity="%.2f"/>'
               % (lx, py + 64, col, op))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">%s</text>'
               % (lx + 17, py + 74, GREY, TYPE_LABEL[t]))
    lx += 22 + len(TYPE_LABEL[t]) * 19 + 16

# ================================================================ P2 类型总览
px2, py2, pw2, ph2 = M, 586, 470, 260
svg += panel(px2, py2, pw2, ph2, "类型总览", "次 · 全年 %d" % TOTAL_COMMITS)
for i, t in enumerate(["feat", "fix", "docs", "other", "chore"]):
    y = py2 + 88 + i * 34
    n = TYPE_TOTAL[t]
    col, op = TYPE_STYLE[t]
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%s</text>'
               % (px2 + 24, y + 5, INK, TYPE_LABEL[t]))
    track_x = px2 + 84
    track_w = pw2 - 84 - 116
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="12" rx="6" fill="%s"/>' % (track_x, y - 8, track_w, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="12" rx="6" fill="%s" opacity="%.2f"/>'
               % (track_x, y - 8, track_w * n / max(TYPE_TOTAL.values()), col, op))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">%d</text>'
               % (px2 + pw2 - 24, y + 5, INK, n))

# ================================================================ P3 纪律化曲线
px3, py3, pw3, ph3 = M + 470 + 14, 586, W - 2 * M - 470 - 14, 260
svg += panel(px3, py3, pw3, ph3, "提交类型标注率", "% · 月度")
RATIO = []
for i in range(1, 13):
    mo = "2026-%02d" % i
    tot = COMMITS[i - 1]
    typed = sum(v for k, v in TYPE_MONTH.get(mo, {}).items() if k != "other")
    RATIO.append(round(typed * 100.0 / tot, 1) if tot else 0.0)
base3 = py3 + ph3 - 46
top3 = py3 + 84
apx, apw = px3 + 28, pw3 - 56
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" stroke-dasharray="4 4" opacity=".45"/>'
           % (apx, top3, apx + apw, top3, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">100</text>'
           % (apx + apw, top3 - 8, ORANGE))
pts3 = []
for i, r in enumerate(RATIO):
    x = apx + apw * i / 11.0
    y = base3 - (base3 - top3) * r / 100.0
    pts3.append((x, y))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (x, base3 + 26, GREY, i + 1))
svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2.4" opacity=".88"/>'
           % ("M %.1f %.1f " % pts3[0] + " ".join("L %.1f %.1f" % p for p in pts3), INK))
for i in (9, 10, 11):
    x, y = pts3[i]
    svg.append('  <circle cx="%.1f" cy="%.1f" r="4.4" fill="%s" opacity=".92"/>' % (x, y, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">10 月起</text>'
           % (px3 + 26, py3 + 106, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">每条提交都带类型</text>'
           % (px3 + 26, py3 + 132, GREY))

# ================================================================ P4 每月改动行数
px4, py4, pw4, ph4 = M, 862, 470, 260
svg += panel(px4, py4, pw4, ph4, "每月改动行数", "万行 · 新增")
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">全年新增 %s 万 · 删除 %s 万</text>'
           % (px4 + 24, py4 + 68, GREY, "598.3", "126.0"))
base4 = py4 + ph4 - 44
top4 = py4 + 92
apx4, apw4 = px4 + 26, pw4 - 52
pts4 = []
for i, v in enumerate(ADDS_W):
    x = apx4 + apw4 * i / 11.0
    y = base4 - (base4 - top4) * v / max(ADDS_W)
    pts4.append((x, y))
_d4 = "M %.1f %.1f " % pts4[0] + " ".join("L %.1f %.1f" % q for q in pts4)
svg.append('  <path d="%s L %.1f %.1f Z" fill="%s" opacity=".15"/>'
           % (_d4, pts4[-1][0], base4, INK))
svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2.2" opacity=".88"/>' % (_d4, INK))
for i in (0, 3, 6, 9, 11):
    x, y = pts4[i]
    svg.append('  <circle cx="%.1f" cy="%.1f" r="3.4" fill="%s" opacity=".%0.f"/>' % (x, y, ORANGE if i == 11 else INK, 95 if i == 11 else 60))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (x, base4 + 26, GREY, i + 1))
for i, mon, val in PEAKS:
    x, y = pts4[i]
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="middle">%d</text>'
               % (x, y - 12, ORANGE, val))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="middle">三月 %d</text>'
           % (pts4[2][0], pts4[2][1] - 12, INK, 73))

# ================================================================ P5 资产沉淀
px5, py5, pw5, ph5 = M + 470 + 14, 862, W - 2 * M - 470 - 14, 260
svg += panel(px5, py5, pw5, ph5, "资产沉淀", "个 · 当场复算")
stats = [(str(N_SKILL), "技能"), (str(N_MINE), "自建"), (str(N_EXT), "外部"),
         (str(N_ASSERT), "断言"), (str(N_RULE), "纪律章"), (str(N_SCRIPT), "工具脚本")]
for i, (num, lab) in enumerate(stats):
    c, r = i % 3, i // 3
    svg += num_label(px5 + 24 + c * 152, py5 + 112 + r * 96, num, lab, 34, INK, 28)
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".40"/>'
           % (px5 + 22, py5 + 78, px5 + pw5 - 22, py5 + 78, PANEL_LINE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">技能构成</text>'
           % (px5 + 24, py5 + 68, GREY))

# ================================================================ P6 能力维度
px6, py6, pw6, ph6 = M, 1138, 640, 280
svg += panel(px6, py6, pw6, ph6, "能力维度体检", "%")
bx6 = px6 + 118
bw6 = pw6 - 118 - 82
for i, (lab, v) in enumerate(READINESS):
    y = py6 + 86 + i * 30
    gap = lab == "缺口层"
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="%s" fill="%s" text-anchor="end">%s</text>'
               % (px6 + 104, y + 6, "700" if gap else "600", ORANGE if gap else INK, lab))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="14" rx="7" fill="%s"/>' % (bx6, y - 9, bw6, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="14" rx="7" fill="%s" opacity=".90"/>'
               % (bx6, y - 9, bw6 * v / 100.0, ORANGE if gap else INK))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%d</text>'
               % (bx6 + bw6 + 14, y + 6, ORANGE if gap else INK, v))

# ================================================================ P7 记忆与连接
px7, py7, pw7, ph7 = M + 640 + 14, 1138, W - 2 * M - 640 - 14, 280
svg += panel(px7, py7, pw7, ph7, "记忆与连接", "注册表")
kstats = [(str(N_MEM), "记忆章节"), (str(KB_CARRIER), "知识载体"),
          ("{:,}".format(GRAPH_NODE), "连接节点"), ("{:,}".format(GRAPH_EDGE), "连接边")]
for i, (num, lab) in enumerate(kstats):
    svg += num_label(px7 + 24, py7 + 96 + i * 56, num, lab, 30, INK, 26)

# ================================================================ P8 明年的空位
px8, py8, pw8, ph8 = M, 1434, 470, 280
svg += panel(px8, py8, pw8, ph8, "明年的空位", "还差多少")
for i, (lab, v) in enumerate(GAPS):
    y = py8 + 88 + i * 62
    track_x = px8 + 110
    track_w = pw8 - 110 - 104
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s">%s</text>'
               % (px8 + 24, y + 6, INK, lab))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="%s"/>' % (track_x, y - 9, track_w, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="%s" opacity=".90"/>'
               % (track_x, y - 9, track_w * v / 100.0, INK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="16" rx="8" fill="none" stroke="%s" stroke-width="1.4" stroke-dasharray="5 5"/>'
               % (track_x + track_w * v / 100.0, y - 9, track_w * (100 - v) / 100.0, ORANGE))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">还差 %d</text>'
               % (px8 + pw8 - 24, y + 6, ORANGE, 100 - v))

# ================================================================ P9 一年的拐点
px9, py9, pw9, ph9 = M + 470 + 14, 1434, W - 2 * M - 470 - 14, 280
svg += panel(px9, py9, pw9, ph9, "一年的拐点", "三个刻度")
axis_y = py9 + 158
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4" opacity=".40"/>'
           % (px9 + 40, axis_y, px9 + pw9 - 40, axis_y, INK))
for i, (mon, val, word) in enumerate(TURNS):
    cx = px9 + 150 + i * 146
    col = ORANGE if i == 2 else INK
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".70"/>'
               % (cx, axis_y, cx, axis_y - 30, col))
    svg.append('  <circle cx="%.1f" cy="%.1f" r="6.5" fill="%s"/>' % (cx, axis_y, col))
    svg.append('  <text x="%.1f" y="%.1f" font-size="34" font-weight="700" fill="%s" text-anchor="middle" letter-spacing="-1">%d</text>'
               % (cx, axis_y - 46, col, val))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%s</text>'
               % (cx, axis_y + 28, GREY, mon))
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s" text-anchor="middle">%s</text>'
               % (cx, axis_y + 56, col, word))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">十二月占了全年 %.0f%%</text>'
           % (px9 + pw9 / 2, py9 + 262, GREY, COMMITS[-1] * 100.0 / TOTAL_COMMITS))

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
  <div class="t note">口径：git 实测（含生成件）＋ 现场复算 ＋ 注册表｜as-of 2026-12-31</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY,
    "svg": chr(10).join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
print("ratio", RATIO)
