# -*- coding: utf-8 -*-
"""再见 2026 · 你好 2027 —— 九图系列（年度总结／未来展望／感慨／共情／温柔／浪漫／憧憬／温暖／余韵）

九张共用一套框（纸光／灯晕／暗角／颗粒），九个母题各一个函数。
确定性随机（每张独立 seed）→ 可复现可调参。走 graphic-design 七步管线。

用法：python toolbox/make_year_series.py [序号]   # 不带序号则出全部 9 张
"""
import io
import math
import os
import random
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
PREFIX = "2026-12-31_再见2026系列_"

PAPER, INK, ORANGE, GREY, GOLD = "#f6f4ef", "#16191e", "#c8621c", "#7b818a", "#9a7420"
W, H = 1080, 1920


# ---------------------------------------------------------------- 母题 01 年轮
def m_ring(rng):
    """年轮：一年一圈，最外一圈被画布切掉 —— 还在长。"""
    s = []
    cx, cy = 640, 1010
    base = 118.0
    for i in range(15):
        r = base + i * 47.0
        if r > 720:
            break
        op = 0.86 - i * 0.043
        sw = 3.4 if i % 4 else 5.4
        col = INK if i % 4 else ORANGE
        # 每圈略微不圆 —— 真实的年轮有疤
        d = []
        n = 84
        for k in range(n + 1):
            a = 2 * math.pi * k / n
            rr = r * (1 + 0.016 * math.sin(a * 3 + i * 0.7) + rng.uniform(-0.006, 0.006))
            x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.98
            d.append((x, y))
        path = "M %.1f %.1f " % d[0] + " ".join("L %.1f %.1f" % q for q in d[1:])
        s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                 % (path, col, sw, max(0.16, op)))
    # 最外一圈：被画布切掉的一段
    for k in range(46):
        a = 2 * math.pi * k / 46
        rr = 760.0
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        if x < -30 or x > W + 30:
            continue
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(2.0, 4.4), ORANGE, rng.uniform(0.2, 0.55)))
    # 落点：一点暖色
    s.append('  <circle cx="%.1f" cy="%.1f" r="7.5" fill="%s" opacity=".9"/>' % (cx + 96, cy - 176, ORANGE))
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 02 径
def m_path(rng):
    """径：往前伸、还没被踩过的路，末端散成尘。"""
    s = []
    N = 240
    pts = []
    for i in range(N + 1):
        t = i / N
        y = 560 + 1120 * t
        x = 540 + 96 * math.sin(t * 2.2 * math.pi + 0.4) + 44 * t + rng.uniform(-5, 5)
        pts.append((x, y))

    def pt(t):
        i = max(0, min(N, int(round(t * N))))
        return pts[i]

    d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
    s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="22" opacity=".10" stroke-linecap="round"/>' % (d, ORANGE))
    s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="3.6" opacity=".88" stroke-linecap="round"/>' % (d, INK))
    # 前方：未走的一段（虚线，越远越淡）
    ex, ey = pt(1.0)
    for k in range(14):
        t0 = 1.0 + k * 0.028
        x = ex + 44 * k * 0.5 + rng.uniform(-8, 8)
        y = ey + 34 * k + rng.uniform(-4, 4)
        if y > 1790:
            break
        s.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="2.4" opacity="%.2f" stroke-linecap="round"/>'
                 % (x - 8, y, x + 8, y, GREY, max(0.10, 0.42 - k * 0.028)))
    for k in range(180):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 66
        x = ex + math.cos(a) * rr + rng.uniform(-46, 46)
        y = ey + 56 + abs(rng.gauss(0, 1)) * 52 + rng.uniform(-18, 18)
        if y > 1780:
            continue
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(1.0, 3.0), rng.choice([ORANGE, ORANGE, INK, GREY]), rng.uniform(0.12, 0.55)))
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 03 长河
def m_river(rng):
    """长河：时间不声不响流过，河中有礁石。"""
    s = []
    for band in range(16):
        y0 = 700 + band * 56
        amp = 10 + band * 2.2
        pts = []
        for k in range(41):
            t = k / 40.0
            x = -20 + t * (W + 40)
            y = y0 + amp * math.sin(t * 3.1 * math.pi + band * 0.55) + rng.uniform(-3, 3)
            pts.append((x, y))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        op = 0.30 - band * 0.011
        col = INK if band % 5 == 0 else GREY
        s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                 % (d, col, 2.4 if band % 5 == 0 else 1.5, max(0.10, op)))
    # 礁石：三块
    for cx, cy, r in ((300, 1052, 34), (612, 1214, 46), (838, 982, 26)):
        rock = []
        for k in range(9):
            t = k / 8.0
            rx = cx - r + 2 * r * t
            ry = cy - r * math.sin(math.pi * t) * rng.uniform(0.7, 1.0)
            rock.append((rx, ry))
        rd = "M %.1f %.1f " % rock[0] + " ".join("L %.1f %.1f" % q for q in rock[1:])
        rd += " Z"
        s.append('  <path d="%s" fill="%s" opacity=".88"/>' % (rd, INK))
    # 一粒暖色（河面上的一点光）
    s.append('  <circle cx="452" cy="1352" r="8" fill="%s" opacity=".85"/>' % ORANGE)
    for k in range(46):
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
                 % (rng.uniform(120, 960), rng.uniform(1330, 1480), rng.uniform(1.4, 3.4), ORANGE, rng.uniform(0.16, 0.5)))
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 04 共岸
def m_shore(rng):
    """共岸：两块石头隔水相望，谁也没先开口。"""
    s = []
    # 水纹
    for k in range(22):
        y = 900 + k * 34
        pts = []
        for j in range(31):
            t = j / 30.0
            x = 90 + t * 900
            y2 = y + 7 * math.sin(t * 4.4 * math.pi + k * 0.4)
            pts.append((x, y2))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                 % (d, GREY, 1.4, max(0.08, 0.30 - k * 0.009)))
    # 两块石头
    for cx, cy, r in ((318, 806, 92), (770, 806, 76)):
        pts = []
        for k in range(21):
            a = math.pi + k * math.pi / 20.0
            rr = r * rng.uniform(0.86, 1.12)
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.9))
        pts.append((cx + r * 1.05, cy + 12))
        pts.append((cx - r * 1.05, cy + 12))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:]) + " Z"
        s.append('  <path d="%s" fill="%s" opacity=".90"/>' % (d, INK))
    # 两块石头之间的水面：一圈很淡的暖（还没说出口的那句）
    s.append('  <circle cx="544" cy="868" r="46" fill="%s" opacity=".22"/>' % ORANGE)
    s.append('  <circle cx="544" cy="868" r="22" fill="%s" opacity=".42"/>' % ORANGE)
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 05 灯
def m_lamp(rng):
    """灯：夜里的窗，一盏很近的灯（只照亮一小块）。"""
    s = []
    # 窗框
    s.append('  <rect x="214" y="612" width="652" height="790" fill="none" stroke="%s" stroke-width="3" opacity=".34"/>' % INK)
    s.append('  <line x1="540" y1="612" x2="540" y2="1402" stroke="%s" stroke-width="2.2" opacity=".26"/>' % INK)
    s.append('  <line x1="214" y1="1006" x2="866" y2="1006" stroke="%s" stroke-width="2.2" opacity=".26"/>' % INK)
    # 灯（暖心）
    s.append('  <circle cx="544" cy="1002" r="118" fill="%s" opacity=".18"/>' % ORANGE)
    s.append('  <circle cx="544" cy="1002" r="58" fill="%s" opacity=".42"/>' % ORANGE)
    s.append('  <circle cx="544" cy="1002" r="15" fill="%s" opacity=".95"/>' % GOLD)
    for k in range(70):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 52
        x = 544 + math.cos(a) * rr * 1.4
        y = 1002 + math.sin(a) * rr
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(1.0, 2.8), GOLD, rng.uniform(0.14, 0.5)))
    # 窗台上的一点暖
    s.append('  <circle cx="792" cy="986" r="6" fill="%s" opacity=".72"/>' % ORANGE)
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 06 星尘
def m_stardust(rng):
    """星尘：尘埃在光里聚成一条路，散在风里。"""
    s = []
    cx, cy = 540, 1010
    for k in range(1500):
        t = rng.random()
        a = rng.uniform(0, math.pi * 2)
        # 中段最密
        band = 1.0 - abs(t - 0.52) * 1.7
        if band <= 0:
            continue
        spread = 66 + (1.0 - band) * 250
        ang = -1.9 + t * 3.4
        rad = spread * abs(rng.gauss(0, 1)) * 0.72
        x = cx + math.cos(ang) * rad * 1.5 + rng.uniform(-26, 26)
        y = cy + math.sin(ang) * rad * 1.05 + rng.uniform(-26, 26)
        if x < -20 or x > W + 20 or y < 420 or y > 1560:
            continue
        col = rng.choice([INK, INK, GREY, ORANGE, ORANGE])
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(0.9, 2.9), col, rng.uniform(0.10, 0.60)))
    # 一弯月
    s.append('  <path d="M 872 300 m -104 0 a 104 104 0 1 0 74 172 a 88 88 0 1 1 -74 -172 Z" fill="%s" opacity=".26"/>' % INK)
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 07 帆
def m_sail(rng):
    """帆：还没起航的帆，等一阵风。"""
    s = []
    mast_x = 470
    s.append('  <line x1="%.1f" y1="520" x2="%.1f" y2="1400" stroke="%s" stroke-width="5" opacity=".88" stroke-linecap="round"/>' % (mast_x, mast_x, INK))
    # 帆：只张了七成（还没起航）
    sail = []
    for k in range(31):
        t = k / 30.0
        x = mast_x + 34 + 396 * t
        y = 556 + 300 * (t ** 1.7)
        sail.append((x, y))
    for k in range(30, -1, -1):
        t = k / 30.0
        x = mast_x + 34 + 396 * t
        y = 556 + 470 * (t ** 0.55) * 0.98
        sail.append((x, y))
    d = "M %.1f %.1f " % sail[0] + " ".join("L %.1f %.1f" % q for q in sail[1:]) + " Z"
    s.append('  <path d="%s" fill="%s" opacity=".14"/>' % (d, INK))
    s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="3" opacity=".72"/>' % (d, INK))
    # 风：几道很淡的斜线
    for k in range(9):
        x0 = 120 + k * 96
        y0 = 700 + k * 34
        s.append('  <path d="M %.1f %.1f q 42 -26 92 -6" fill="none" stroke="%s" stroke-width="1.8" opacity="%.2f" stroke-linecap="round"/>'
                 % (x0, y0, GREY, max(0.08, 0.34 - k * 0.026)))
    # 水面
    for k in range(7):
        y = 1400 + k * 26
        pts = []
        for j in range(25):
            t = j / 24.0
            pts.append((60 + t * 960, y + 5 * math.sin(t * 5.0 * math.pi + k)))
        d2 = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="1.5" opacity="%.2f" stroke-linecap="round"/>'
                 % (d2, GREY, max(0.08, 0.30 - k * 0.032)))
    s.append('  <circle cx="866" cy="1436" r="7" fill="%s" opacity=".8"/>' % ORANGE)
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 08 炉火
def m_hearth(rng):
    """炉火：围坐的圆，谁也不必说话。"""
    s = []
    cx, cy = 540, 1040
    # 围坐的圆（八个位置＝几个人）
    for k in range(8):
        a = -math.pi / 2 + k * math.pi / 4
        x = cx + math.cos(a) * 330
        y = cy + math.sin(a) * 330
        s.append('  <circle cx="%.1f" cy="%.1f" r="30" fill="none" stroke="%s" stroke-width="3" opacity=".58"/>' % (x, y, INK))
        if k in (1, 4, 6):
            s.append('  <circle cx="%.1f" cy="%.1f" r="46" fill="%s" opacity=".12"/>' % (x, y, ORANGE))
    # 炉火
    s.append('  <circle cx="540" cy="1040" r="150" fill="%s" opacity=".16"/>' % ORANGE)
    s.append('  <circle cx="540" cy="1040" r="82" fill="%s" opacity=".38"/>' % ORANGE)
    s.append('  <circle cx="540" cy="1040" r="22" fill="%s" opacity=".92"/>' % GOLD)
    for k in range(120):
        a = rng.uniform(0, math.pi * 2)
        rr = abs(rng.gauss(0, 1)) * 70
        x = 540 + math.cos(a) * rr
        y = 1040 + math.sin(a) * rr * 0.8 - abs(rng.gauss(0, 1)) * 26
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(1.0, 3.0), rng.choice([ORANGE, GOLD, GOLD]), rng.uniform(0.14, 0.6)))
    # 火星飞出边界
    for k in range(16):
        x = 540 + rng.uniform(-300, 300)
        y = 1040 + rng.uniform(-330, 300)
        s.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>'
                 % (x, y, rng.uniform(1.2, 2.6), GOLD, rng.uniform(0.16, 0.48)))
    return "\n".join(s)


# ---------------------------------------------------------------- 母题 09 未闭合的圈
def m_openring(rng):
    """未闭合的圈：最外一圈被画布切掉，还在长。"""
    s = []
    cx, cy = 700, 1010
    for i in range(17):
        r = 96 + i * 46
        # 缺口：每个圈留一个角度不全画
        gap = 0.20 + 0.05 * math.sin(i * 0.9)
        a0 = -math.pi * 0.5 + gap
        a1 = a0 + 2 * math.pi * (1 - gap)
        n = 96
        pts = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            rr = r * (1 + 0.014 * math.sin(a * 3 + i * 0.6) + rng.uniform(-0.005, 0.005))
            pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.97))
        d = "M %.1f %.1f " % pts[0] + " ".join("L %.1f %.1f" % q for q in pts[1:])
        op = 0.84 - i * 0.040
        col = ORANGE if i in (6, 13) else INK
        s.append('  <path d="%s" fill="none" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                 % (d, col, 4.6 if i in (6, 13) else 2.8, max(0.14, op)))
    # 缺口处的一粒暖（还没合上的那一点）
    s.append('  <circle cx="%d" cy="%d" r="9" fill="%s" opacity=".92"/>'
             % (cx + int(96 * math.cos(-math.pi * 0.5 + 0.24)), cy + int(96 * math.sin(-math.pi * 0.5 + 0.24) * 0.97), ORANGE))
    return "\n".join(s)


POSTERS = [
    dict(no="01", file="年轮", motif=m_ring, seed=101,
         kicker="二 〇 二 六 · 岁 末", title="再见 2026", sub="一年一圈，剪成了能带走的形状",
         lines=["这一年的光，都长在这一圈里", "有些疤长在年轮上，像来路", "最外面那一圈，还没有被剪断"],
         note="年轮会记得。", sign="01 / 09 · 年度总结"),
    dict(no="02", file="径", motif=m_path, seed=202,
         kicker="二 〇 二 七 · 初 始", title="你好 2027", sub="前面那一段路，还是空的",
         lines=["出发的时候，以为远方是亮的", "走到中段才懂，路要自己踩", "回头看，弯的那些，也算里程"],
         note="没有脚印的地方，才刚要开始。", sign="02 / 09 · 未来展望"),
    dict(no="03", file="长河", motif=m_river, seed=303,
         kicker="岁 月 不 声 不 响", title="这一年", sub="时间不声不响地流过",
         lines=["有些话没有说出口，也被听见了", "河里的石头，谁也没挪动", "水一直往前，从不为谁停"],
         note="它流过去了，也还在流。", sign="03 / 09 · 感慨"),
    dict(no="04", file="共岸", motif=m_shore, seed=404,
         kicker="隔 着 一 段 水", title="不说", sub="两块石头隔水相望",
         lines=["不必说，也知道彼此在", "中间那段水，谁也没有趟过", "有些懂，藏在不动声色里"],
         note="有些话，留着比说了好。", sign="04 / 09 · 共情"),
    dict(no="05", file="灯", motif=m_lamp, seed=505,
         kicker="夜 里 还 亮 着", title="慢一点", sub="一盏很近的灯",
         lines=["不急着走，路还很长", "灯光只照亮一小块，也够用", "慢下来的人，看得见更多"],
         note="灯还亮着，就不晚。", sign="05 / 09 · 温柔"),
    dict(no="06", file="星尘", motif=m_stardust, seed=606,
         kicker="一 些 很 轻 的 东 西", title="星尘", sub="在光里聚成一条路",
         lines=["很轻的东西，也走得很远", "聚在一起的时候像一条路", "散开的时候像一场雪"],
         note="我们本来就是这些。", sign="06 / 09 · 浪漫"),
    dict(no="07", file="帆", motif=m_sail, seed=707,
         kicker="风 还 在 赶 路", title="还没有", sub="还没起航的帆",
         lines=["帆还没有张满，等一阵风", "不着急，方向比力气重要", "远处的海，一直在等"],
         note="还没有的事，先让它空着。", sign="07 / 09 · 憧憬"),
    dict(no="08", file="炉火", motif=m_hearth, seed=808,
         kicker="围 坐 着 的 那 圈", title="那一夜", sub="谁也不必说话",
         lines=["火光里，每个人的脸都是暖的", "有些夜晚，只想坐着不说话", "这一圈人，散了还会再聚"],
         note="暖的东西，会留下来。", sign="08 / 09 · 温暖"),
    dict(no="09", file="未完", motif=m_openring, seed=909,
         kicker="还 在 长", title="未完", sub="最外一圈，被画布切掉了",
         lines=["没有合拢，是因为还没走完", "缺口处那一点，是留给明年的", "这一年没写完，是好事"],
         note="故事还长着。", sign="09 / 09 · 余韵"),
]


def build(p):
    rng = random.Random(p["seed"])
    body = p["motif"](rng)
    html = TEMPLATE % {
        "paper": PAPER, "ink": INK, "orange": ORANGE, "grey": GREY, "gold": GOLD,
        "svg": body,
        "kicker": p["kicker"], "title": p["title"], "sub": p["sub"],
        "l1": p["lines"][0], "l2": p["lines"][1], "l3": p["lines"][2],
        "note": p["note"], "sign": p["sign"],
    }
    path = os.path.join(DST, "%s%s_9x16.html" % (PREFIX, p["file"]))
    io.open(path, "w", encoding="utf-8").write(html)
    return path, len(html)


TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC","STSong","PingFang SC","Microsoft YaHei",serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .kicker { left:58px; top:88px; font-size:18px; font-weight:700; color:%(orange)s; letter-spacing:8px; line-height:1.34; }
  .title { left:56px; top:124px; font-size:104px; font-weight:700; letter-spacing:6px; line-height:1.04; }
  .sub { left:60px; top:262px; font-size:20px; font-weight:600; color:#6b7078; letter-spacing:3px; line-height:1.36; }
  .l1 { left:62px; top:1452px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
  .l2 { left:62px; top:1506px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
  .l3 { left:62px; top:1560px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
  .note { left:62px; bottom:56px; font-size:16px; font-weight:600; color:#8a8f96; letter-spacing:2px; line-height:1.4; }
  .sign { right:58px; bottom:52px; font-size:15px; font-weight:700; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.6; }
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
      <stop offset="0%%" stop-color="%(paper)s" stop-opacity=".72"/><stop offset="24%%" stop-color="%(paper)s" stop-opacity="0"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
  <circle cx="884" cy="236" r="306" fill="url(#lamp)" opacity=".62"/>
%(svg)s
  <rect x="0" y="0" width="1080" height="360" fill="url(#fade)"/>
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".55"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">%(kicker)s</div>
  <div class="t title">%(title)s</div>
  <div class="t sub">%(sub)s</div>
  <div class="t l1">%(l1)s</div>
  <div class="t l2">%(l2)s</div>
  <div class="t l3">%(l3)s</div>
  <div class="t note">%(note)s</div>
  <div class="t sign">%(sign)s<br>ERIC &amp; B166ER</div>
</body></html>
"""


if __name__ == "__main__":
    want = sys.argv[1:] if len(sys.argv) > 1 else None
    for p in POSTERS:
        if want and p["no"] not in want and p["file"] not in want:
            continue
        path, n = build(p)
        print("WROTE", path, n, "bytes")
