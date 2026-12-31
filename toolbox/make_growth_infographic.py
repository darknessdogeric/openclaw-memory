# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 成长信息图 v4（明确 ＋ 细颗粒）

十个面板，每个标签都是**具体物件**（不是抽象概念）：
① 每月提交（按提交类型堆叠）② 提交类型分布（次数＋占比）③ 提交类型标注率（月度折线）
④ 每月改动行数（新增／删除双序列）⑤ 两次大爆发：十一月 vs 十二月（按类型堆叠＋删除量）
⑥ 我这一年攒下的东西（八项具体计数）⑦ 三个真实的坑 ＋ 三道新防线
⑧ 明年的三块欠账（今年实数 → 目标）⑨ 一年的拐点（三个实数月份）
全部数据当场实测；不含任何业务／项目／客户的具体内容。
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
TYPE_N = {"feat": 125, "fix": 118, "docs": 109, "chore": 29, "other": 204}
TOTAL_N = 587

# 每月新增／删除行（万行，git numstat 实测）
ADD_W = [0.0, 19.4, 73.0, 41.4, 3.5, 118.5, 26.8, 0.0, 0.0, 4.1, 190.4, 120.8]
DEL_W = [0.0, 0.0, 15.1, 11.9, 1.3, 0.0, 20.1, 1.6, 0.0, 2.2, 1.9, 71.6]

# 两次大爆发的行数构成（万行）
NOV_ADD = [("feat", 161.7), ("chore", 26.6), ("docs", 1.1), ("fix", 0.9)]
DEC_ADD = [("docs", 73.2), ("feat", 32.9), ("fix", 11.2), ("chore", 3.4)]
NOV_DEL, DEC_DEL = 1.9, 71.6

# 我这一年攒下的东西（八项具体计数）
BELONG = [
    ("104", "自检断言"), ("772", "工具脚本"),
    ("156", "技能 82＋74"), ("65", "修正记录"),
    ("332", "日记篇数"), ("19", "知识载体"),
    ("25,002", "图谱节点"), ("156", "规则条标题"),
]
SKILL_SPLIT = "82 自建 ＋ 74 外部"

# 三个真实的坑 ＋ 三道新防线
PITS = [
    ("MEMORY.md 被截断写回", "4 次", "C104 写回前后回读比对"),
    ("文件头 BOM 吃掉标题", "1 次", "C105 禁止 BOM"),
    ("误提交 Chrome profile", "2 次", ".gitignore 加固"),
]

# 明年的三块欠账（今年实数 → 目标）
DEBT = [
    ("外部依赖", "74／156 是外部技能", "自建过半 78"),
    ("留痕空档", "1／6／9 月零提交", "每月至少一次"),
    ("清理滞后", "12 月删掉 67.7 万行", "删行占比低于 15%"),
]

# 一年的拐点
TURNS = [("二月", 25), ("十月", 84), ("十二月", 247)]

TYPE_STYLE = {
    "feat": (ORANGE, 0.95), "fix": (INK, 0.82), "docs": (INK, 0.52),
    "chore": (INK, 0.30), "other": (GREY, 0.26),
}
TYPE_LABEL = {"feat": "新增能力", "fix": "修", "docs": "写文档", "chore": "杂务", "other": "未分类"}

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


def num_label(x, y, num, label, nsize=30, color=INK, label_gap=24):
    o = ['  <text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s" letter-spacing="-1">%s</text>'
         % (x, y, nsize, color, esc(num))]
    o.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" letter-spacing=".5">%s</text>'
             % (x, y + label_gap, GREY, esc(label)))
    return o


# ================================================================ ① 每月提交
px, py, pw, ph = M, 250, W - 2 * M, 320
svg += panel(px, py, pw, ph, "每月提交", "次 · 按提交类型")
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
lx = px + 24
for t in ["feat", "fix", "docs", "chore", "other"]:
    col, op = TYPE_STYLE[t]
    svg.append('  <rect x="%.1f" y="%.1f" width="11" height="11" rx="2" fill="%s" opacity="%.2f"/>'
               % (lx, py + 64, col, op))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">%s</text>'
               % (lx + 17, py + 74, GREY, TYPE_LABEL[t]))
    lx += 22 + len(TYPE_LABEL[t]) * 19 + 16

# ================================================================ ② 提交类型分布
px2, py2, pw2, ph2 = M, 586, 470, 270
svg += panel(px2, py2, pw2, ph2, "提交类型分布", "次 · 全年 %d" % TOTAL_N)
for i, t in enumerate(["feat", "fix", "docs", "other", "chore"]):
    y = py2 + 92 + i * 36
    n = TYPE_N[t]
    col, op = TYPE_STYLE[t]
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%s</text>'
               % (px2 + 24, y + 5, INK, TYPE_LABEL[t]))
    tx, tw = px2 + 96, pw2 - 96 - 168
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="12" rx="6" fill="%s"/>' % (tx, y - 8, tw, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="12" rx="6" fill="%s" opacity="%.2f"/>'
               % (tx, y - 8, tw * n / 204.0, col, op))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">%d</text>'
               % (px2 + pw2 - 96, y + 5, INK, n))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="end">%.0f%%</text>'
               % (px2 + pw2 - 24, y + 5, GREY, n * 100.0 / TOTAL_N))

# ================================================================ ③ 提交类型标注率
px3, py3, pw3, ph3 = M + 470 + 14, 586, W - 2 * M - 470 - 14, 270
svg += panel(px3, py3, pw3, ph3, "提交类型标注率", "%% · 月度")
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
           % ("M %.1f %.1f " % pts3[0] + " ".join("L %.1f %.1f" % q for q in pts3), INK))
for i in (9, 10, 11):
    x, y = pts3[i]
    svg.append('  <circle cx="%.1f" cy="%.1f" r="4.4" fill="%s" opacity=".92"/>' % (x, y, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">10 月起</text>'
           % (px3 + 26, py3 + 106, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">每条提交都带类型</text>'
           % (px3 + 26, py3 + 132, GREY))

# ================================================================ ④ 每月改动行数
px4, py4, pw4, ph4 = M, 872, 470, 270
svg += panel(px4, py4, pw4, ph4, "每月改动行数", "万行 · 新增与删除")
base4 = py4 + ph4 - 46
top4 = py4 + 88
apx4, apw4 = px4 + 26, pw4 - 52
pa, pd = [], []
for i in range(12):
    x = apx4 + apw4 * i / 11.0
    pa.append((x, base4 - (base4 - top4) * ADD_W[i] / 190.4))
    pd.append((x, base4 - (base4 - top4) * DEL_W[i] / 190.4))
_da = "M %.1f %.1f " % pa[0] + " ".join("L %.1f %.1f" % q for q in pa)
_area_a = _da + " L %.1f %.1f Z" % (pa[-1][0], base4)
svg.append('  <path d="%s" fill="%s" opacity=".13"/>' % (_area_a, INK))
svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2.4" opacity=".88"/>'
           % ("M %.1f %.1f " % pa[0] + " ".join("L %.1f %.1f" % q for q in pa), INK))
svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2" stroke-dasharray="6 4" opacity=".85"/>'
           % ("M %.1f %.1f " % pd[0] + " ".join("L %.1f %.1f" % q for q in pd), ORANGE))
for i in range(12):
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%d</text>'
               % (pa[i][0], base4 + 26, GREY, i + 1))
for i, v in ((5, 118), (10, 190), (11, 121)):
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="middle">%d</text>'
               % (pa[i][0], pa[i][1] - 12, INK if i != 11 else ORANGE, v))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">删 72</text>'
           % (px4 + pw4 - 24, pd[11][1] + 26, ORANGE))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">实线 新增　虚线 删除</text>'
           % (px4 + 24, py4 + 66, GREY))

# ================================================================ ⑤ 两次大爆发
px5, py5, pw5, ph5 = M + 470 + 14, 872, W - 2 * M - 470 - 14, 270
svg += panel(px5, py5, pw5, ph5, "两次大爆发", "新增行构成 · 万行")
for k, (mon, series, dele, note) in enumerate([
        ("十一月", NOV_ADD, NOV_DEL, "新增能力为主"),
        ("十二月", DEC_ADD, DEC_DEL, "写文档 ＋ 清临时件")]):
    bx = px5 + 66 + k * 228
    bw5 = 112
    tot = sum(v for _, v in series)
    top5 = py5 + 116
    base5 = py5 + 204
    acc = 0.0
    for t, v in series:
        seg = (base5 - top5) * v / 190.4
        col, op = TYPE_STYLE[t]
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" opacity="%.2f"/>'
                   % (bx, base5 - acc - seg, bw5, seg + 0.6, col, op))
        acc += seg
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s" text-anchor="middle">%s</text>'
               % (bx + bw5 / 2, py5 + 74, INK, mon))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%s</text>'
               % (bx + bw5 / 2, py5 + 98, GREY, note))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="middle">新增 %.0f 万</text>'
               % (bx + bw5 / 2, base5 + 24, INK, tot))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="middle">删 %.0f 万</text>'
               % (bx + bw5 / 2, base5 + 48, ORANGE, dele))
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".40"/>'
           % (px5 + pw5 / 2, py5 + 66, px5 + pw5 / 2, py5 + 244, PANEL_LINE))

# ================================================================ ⑥ 我攒下的东西
px6, py6, pw6, ph6 = M, 1158, 470, 300
svg += panel(px6, py6, pw6, ph6, "我这一年攒下的东西", "八项 · 当场复算")
for i, (num, lab) in enumerate(BELONG):
    c, r = i % 2, i // 2
    svg += num_label(px6 + 26 + c * 232, py6 + 104 + r * 50, num, lab, 26, INK, 21)

# ================================================================ ⑦ 三个坑 ＋ 三道防线
px7, py7, pw7, ph7 = M + 470 + 14, 1158, W - 2 * M - 470 - 14, 300
svg += panel(px7, py7, pw7, ph7, "三个坑 ＋ 三道防线", "我自己踩的")
for i, (pit, cnt, guard) in enumerate(PITS):
    y = py7 + 92 + i * 66
    svg.append('  <circle cx="%.1f" cy="%.1f" r="4.4" fill="%s" opacity=".9"/>' % (px7 + 30, y - 4, ORANGE))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%s</text>'
               % (px7 + 44, y + 2, INK, pit))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">%s</text>'
               % (px7 + pw7 - 24, y + 2, ORANGE, cnt))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">↓ %s</text>'
               % (px7 + 44, y + 28, GREY, guard))
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".38"/>'
               % (px7 + 30, y + 44, px7 + pw7 - 24, y + 44, PANEL_LINE))

# ================================================================ ⑧ 明年的三块欠账
px8, py8, pw8, ph8 = M, 1474, 470, 270
svg += panel(px8, py8, pw8, ph8, "明年的三块欠账", "今年实数 → 目标")
for i, (name, now, goal) in enumerate(DEBT):
    y = py8 + 78 + i * 68
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s">%s</text>'
               % (px8 + 24, y, INK, name))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">今年：%s</text>'
               % (px8 + 24, y + 24, GREY, now))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">目标：%s</text>'
               % (px8 + 24, y + 44, ORANGE, goal))
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".38"/>'
               % (px8 + 24, y + 52, px8 + pw8 - 24, y + 52, PANEL_LINE))

# ================================================================ ⑨ 一年的拐点
px9, py9, pw9, ph9 = M + 470 + 14, 1474, W - 2 * M - 470 - 14, 270
svg += panel(px9, py9, pw9, ph9, "一年的拐点", "三个实数月份")
axis_y = py9 + 156
svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1.4" opacity=".40"/>'
           % (px9 + 40, axis_y, px9 + pw9 - 40, axis_y, INK))
for i, (mon, val) in enumerate(TURNS):
    cx = px9 + 150 + i * 146
    col = ORANGE if i == 2 else INK
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2" opacity=".70"/>'
               % (cx, axis_y, cx, axis_y - 30, col))
    svg.append('  <circle cx="%.1f" cy="%.1f" r="6.5" fill="%s"/>' % (cx, axis_y, col))
    svg.append('  <text x="%.1f" y="%.1f" font-size="34" font-weight="700" fill="%s" text-anchor="middle" letter-spacing="-1">%d</text>'
               % (cx, axis_y - 46, col, val))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">%s</text>'
               % (cx, axis_y + 28, GREY, mon))
svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="middle">十二月一个月占全年 %.0f%%</text>'
           % (px9 + pw9 / 2, py9 + 244, GREY, COMMITS[-1] * 100.0 / TOTAL_N))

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
    <radialGradient id="vig" cx="50%%" cy="48%%" r="78%%">
      <stop offset="0%%" stop-color="#c9c0ad" stop-opacity="0"/>
      <stop offset="44%%" stop-color="#c9c0ad" stop-opacity="0"/>
      <stop offset="70%%" stop-color="#c0b6a2" stop-opacity=".09"/>
      <stop offset="86%%" stop-color="#b6ac98" stop-opacity=".20"/>
      <stop offset="100%%" stop-color="#aba18d" stop-opacity=".30"/>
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
  <div class="t note">口径：git 实测（含生成件）＋ 现场复算；as-of 2026-12-31</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY,
    "svg": chr(10).join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
