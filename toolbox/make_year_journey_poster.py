# -*- coding: utf-8 -*-
"""再见 2026 · 心路历程（母题：径）—— 一条穿过一年的路
12 道刻痕＝12 个月，其中 4 道着橙（7/8/9 连续三月为全年最密，12 月最重）；
路末端散成尘＝尚未被踩过的一段。
确定性随机（seed 固定）→ 可复现。走 graphic-design 七步管线。
"""
import io, math, os, random, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2026-12-31_再见2026_心路历程_9x16.html")
random.seed(20261231)

PAPER, INK, ORANGE, GREY = "#f6f4ef", "#16191e", "#c8621c", "#7b818a"
Y0, Y1 = 372, 1462
XC, AMP = 646, 92
HEAVY = {7, 8, 9, 12}          # 7-9 月最密、12 月最重 → 四道橙痕

N = 260
PTS = []
for i in range(N + 1):
    t = i / N
    y = Y0 + (Y1 - Y0) * t
    x = XC + AMP * math.sin(t * 2.35 * math.pi + 0.6) + 30 * t + random.uniform(-6, 6)
    PTS.append((x, y))


def pt(t):
    i = max(0, min(N, int(round(t * N))))
    return PTS[i]


def tangent(t):
    a = pt(max(0.0, t - 0.012))
    b = pt(min(1.0, t + 0.012))
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    return dx / L, dy / L


d = "M %.1f %.1f " % PTS[0] + " ".join("L %.1f %.1f" % p for p in PTS[1:])

svg = []
# 路的柔光（宽带低透明度）
svg.append('  <path d="%s" fill="none" stroke="url(#pg)" stroke-width="26" opacity=".14" stroke-linecap="round" stroke-linejoin="round"/>' % d)
# 主路
svg.append('  <path d="%s" fill="none" stroke="url(#pg)" stroke-width="4.2" opacity=".92" stroke-linecap="round" stroke-linejoin="round"/>' % d)

# 12 道刻痕＝12 个月
for m in range(1, 13):
    t = (m - 0.5) / 12.0
    x, y = pt(t)
    tx, ty = tangent(t)
    nx, ny = -ty, tx
    half = 27.0 if m in HEAVY else 15.0
    col = ORANGE if m in HEAVY else INK
    op = 0.85 if m in HEAVY else random.uniform(0.28, 0.46)
    svg.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
               % (x - nx * half, y - ny * half, x + nx * half, y + ny * half, col, 3.0 if m in HEAVY else 1.8, op))
    if m in HEAVY:
        svg.append('  <circle cx="%.1f" cy="%.1f" r="4.6" fill="%s" opacity=".9"/>' % (x, y, ORANGE))

# 末端散尘＝尚未被踩过的一段
ex, ey = pt(1.0)
for i in range(170):
    a = random.uniform(0, math.pi * 2)
    rr = abs(random.gauss(0, 1)) * 62
    x = ex + math.cos(a) * rr * 1.05 + random.uniform(-40, 40)
    y = ey + 46 + abs(random.gauss(0, 1)) * 46 + random.uniform(-16, 16)
    if y > 1748:
        continue
    r = random.uniform(1.0, 3.1)
    col = random.choice([ORANGE, ORANGE, INK, GREY])
    op = random.uniform(0.14, 0.58) * max(0.25, 1 - (y - ey) / 420.0)
    svg.append('  <circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" opacity="%.2f"/>' % (x, y, r, col, op))

HTML = """<!DOCTYPE html>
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
  .l1 { left:62px; top:578px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
  .l2 { left:62px; top:878px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
  .l3 { left:62px; top:1178px; font-size:26px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.4; }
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
    <linearGradient id="pg" gradientUnits="userSpaceOnUse" x1="0" y1="%(y0)d" x2="0" y2="%(y1)d">
      <stop offset="0%%" stop-color="%(ink)s" stop-opacity=".92"/>
      <stop offset="52%%" stop-color="#6f737a" stop-opacity=".70"/>
      <stop offset="100%%" stop-color="%(orange)s" stop-opacity=".92"/>
    </linearGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%%" stop-color="%(paper)s" stop-opacity=".72"/><stop offset="24%%" stop-color="%(paper)s" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
  <circle cx="884" cy="236" r="306" fill="url(#lamp)" opacity=".62"/>
%(svg)s
  <rect x="0" y="0" width="1080" height="360" fill="url(#fade)"/>
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".55"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">二 〇 二 六 · 岁 末</div>
  <div class="t title">再见 2026</div>
  <div class="t sub">一年走完，脚印都留在身后</div>
  <div class="t l1">出发的时候，以为远方是亮的</div>
  <div class="t l2">走到中段才懂，路要自己踩</div>
  <div class="t l3">回头看，弯的那些，也算里程</div>
  <div class="t note">前面那一段路，还是空的。</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
""" % {"paper": PAPER, "ink": INK, "orange": ORANGE, "svg": "\n".join(svg), "y0": Y0, "y1": Y1}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
print("path pts =", N + 1, " ticks = 12  heavy =", sorted(HEAVY))