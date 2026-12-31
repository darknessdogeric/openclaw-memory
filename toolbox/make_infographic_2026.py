# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 年度信息图（数据蒙太奇）

八个模块化面板，大小错落拼贴：柱状／面积／计数／条形／点阵／展望卡。
全部数字为当场复算或工具复算（git 提交、技能数、断言数、章节数、KB 注册表）。
版式硬数值（Eric 2026-12-28）：主标题 62px｜段标题 27px｜正文 ≥19px｜纸底不用黑底｜色板 ≤4。
"""
import io
import os
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2026-12-31_年度信息图_再见2026与你好2027_9x16.html")

PAPER, INK, ORANGE, GREY = "#f6f4ef", "#16191e", "#c8621c", "#7b818a"
PANEL_BG, PANEL_LINE, TRACK = "#fbf9f4", "#e2ddd0", "#e8e3d7"

W, H = 1080, 1920
M = 52

# ---------------------------------------------------------------- 数据（当场复算）
COMMITS = [0, 25, 64, 38, 29, 2, 34, 2, 0, 84, 62, 247]
TOTAL_COMMITS = sum(COMMITS)
CUM = []
_s = 0
for v in COMMITS:
    _s += v
    CUM.append(_s)

N_MEM, N_SKILL, N_ASSERT, N_SCRIPT = 79, 156, 104, 769
KB_CARRIER, KB_FILE = 19, 9668
GRAPH_NODE, GRAPH_EDGE = 25002, 37051
RPT_CHAP, RPT_CITE, RPT_SAMPLE, RPT_MKT = 29, 257, 46, 9

READINESS = [("分析层", 100), ("机制层", 100), ("推导层", 95),
             ("数据层", 70), ("覆盖层", 55), ("缺口层", 25)]

OUTLOOK = [
    ("卷四", "投资匡算与测算", "待建", "标准流程 第四卷"),
    ("卷五", "采购与合同", "待建", "标准流程 第五卷"),
    ("卷六", "施工交付与投后复盘", "待建", "标准流程 第六卷"),
    ("雷达", "政策窗口监控", "在跑", "38 厅局级监控位 18 条机会"),
    ("台账", "预测到期结算", "在跑", "下一批 2027-01-15 三条情景"),
]

MKT = [("锦江", "-2~+2"), ("青羊", "-3~+1"), ("武侯", "-3~+1"), ("金牛", "-2~+2"),
       ("高新", "-5~0"), ("双流", "-4~0"), ("成华", "-2~+3"), ("郫都", "-4~+1"), ("都江堰", "-3~+2")]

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


def big_num(x, y, num, label, nsize=48, color=INK):
    o = ['  <text x="%.1f" y="%.1f" font-size="%d" font-weight="700" fill="%s" letter-spacing="-1">%s</text>'
         % (x, y, nsize, color, esc(num))]
    o.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" letter-spacing=".5">%s</text>'
             % (x, y + 28, GREY, esc(label)))
    return o


# ================================================================ P1 月度提交柱状
px, py, pw, ph = M, 250, W - 2 * M, 300
svg += panel(px, py, pw, ph, "每月提交", "次 · 全年 %d · git 实测" % TOTAL_COMMITS)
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

# ================================================================ P2 累计面积
px2, py2, pw2, ph2 = M, 566, 470, 268
svg += panel(px2, py2, pw2, ph2, "累计提交", "次")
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

# ================================================================ P3 存量计数
px3, py3, pw3, ph3 = M + 470 + 14, 566, W - 2 * M - 470 - 14, 268
svg += panel(px3, py3, pw3, ph3, "存量资产", "个 · 当场复算")
stats = [(str(N_MEM), "记忆章节"), (str(N_SKILL), "技能"), (str(N_ASSERT), "自检断言"), (str(N_SCRIPT), "工具脚本")]
for i, (num, lab) in enumerate(stats):
    c, r = i % 2, i // 2
    svg += big_num(px3 + 26 + c * 232, py3 + 116 + r * 92, num, lab, 44, INK)

# ================================================================ P4 能力成型度
px4, py4, pw4, ph4 = M, 850, 640, 250
svg += panel(px4, py4, pw4, ph4, "能力成型度", "% · 体检实测")
bx4 = px4 + 118
bw4 = pw4 - 118 - 78
for i, (lab, v) in enumerate(READINESS):
    y = py4 + 78 + i * 28
    gap = lab == "缺口层"
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="%s" fill="%s" text-anchor="end">%s</text>'
               % (px4 + 104, y + 6, "700" if gap else "600", ORANGE if gap else INK, lab))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="13" rx="6.5" fill="%s"/>' % (bx4, y - 8, bw4, TRACK))
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="13" rx="6.5" fill="%s" opacity=".90"/>'
               % (bx4, y - 8, bw4 * v / 100.0, ORANGE if gap else INK))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%d</text>'
               % (bx4 + bw4 + 14, y + 6, ORANGE if gap else INK, v))

# ================================================================ P5 知识资产
px5, py5, pw5, ph5 = M + 640 + 14, 850, W - 2 * M - 640 - 14, 250
svg += panel(px5, py5, pw5, ph5, "知识资产", "注册表")
kstats = [(str(KB_CARRIER), "知识载体"), ("{:,}".format(KB_FILE), "文件件"),
          ("{:,}".format(GRAPH_NODE), "图谱节点"), ("{:,}".format(GRAPH_EDGE), "图谱边")]
for i, (num, lab) in enumerate(kstats):
    svg += big_num(px5 + 24, py5 + 92 + i * 44, num, lab, 30, INK)

# ================================================================ P6 研判产出
px6, py6, pw6, ph6 = M, 1114, 322, 232
svg += panel(px6, py6, pw6, ph6, "研判产出", "行业版 v2.3")
for i, (num, lab) in enumerate([(str(RPT_CHAP), "章"), (str(RPT_CITE), "引用"), (str(RPT_SAMPLE), "样本")]):
    svg += big_num(px6 + 24, py6 + 100 + i * 46, num, lab, 32, INK)

# ================================================================ P7 九微市场
px7, py7, pw7, ph7 = M + 322 + 14, 1114, W - 2 * M - 322 - 14, 232
svg += panel(px7, py7, pw7, ph7, "成都九微市场 · 2027 区间", "%")
for i, (name, rg) in enumerate(MKT):
    c, r = i % 3, i // 3
    x = px7 + 26 + c * 200
    y = py7 + 86 + r * 46
    low = rg.startswith("-5")
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s">%s</text>'
               % (x, y, ORANGE if low else INK, name))
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s">%s</text>'
               % (x + 78, y, ORANGE if low else GREY, rg))

# ================================================================ P8 2027 展望行
px8, py8, pw8, ph8 = M, 1362, W - 2 * M, 292
svg += panel(px8, py8, pw8, ph8, "2027 待办与机会", "待建 ／ 在跑")
rowh = 40
for i, (tag, name, state, note) in enumerate(OUTLOOK):
    y = py8 + 66 + i * rowh
    running = state == "在跑"
    col = ORANGE if running else INK
    if i % 2 == 0:
        svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="3" fill="%s"/>'
                   % (px8 + 12, y, pw8 - 24, rowh - 6, PAPER))
    # 状态方块
    svg.append('  <rect x="%.1f" y="%.1f" width="9" height="9" rx="2" fill="%s"/>'
               % (px8 + 26, y + 15, col))
    # 标签
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" letter-spacing="1">%s</text>'
               % (px8 + 46, y + 24, GREY, tag))
    # 名称
    svg.append('  <text x="%.1f" y="%.1f" font-size="21" font-weight="700" fill="%s">%s</text>'
               % (px8 + 106, y + 25, INK, name))
    # 状态
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="700" fill="%s" text-anchor="end">%s</text>'
               % (px8 + pw8 - 236, y + 24, col, state))
    # 说明
    svg.append('  <text x="%.1f" y="%.1f" font-size="19" font-weight="600" fill="%s" text-anchor="end">%s</text>'
               % (px8 + pw8 - 26, y + 24, GREY, note))
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="1" opacity=".55"/>'
               % (px8 + 22, y + rowh - 6, px8 + pw8 - 22, y + rowh - 6, PANEL_LINE))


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
  <div class="t sub">一年的收成，和明年的空位</div>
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
