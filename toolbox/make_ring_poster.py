# -*- coding: utf-8 -*-
"""生成抽象年轮海报（确定性随机，seed 固定 → 每次渲染一致）。
输出 HTML：矢量年轮 + 纸纹 + 极少文字。
"""
import io, math, random

OUT = r"D:\产业发展部\标准与模板\方法论沉淀\2026-12-31_年轮海报_9x16.html"
CX, CY = 556, 1216
random.seed(20261231)

rings = []
r = 118.0
i = 0
while r < 706:
    jitter = random.uniform(-5.5, 5.5)
    rr = r + jitter
    # 三圈"疯长"：橙、较粗
    if i in (11, 12, 13):
        rings.append((rr, "#c8621c", random.uniform(2.4, 3.6), random.uniform(.72, .95)))
    # 若干金圈
    elif i % 7 == 3:
        rings.append((rr, "#9a7420", random.uniform(1.2, 2.0), random.uniform(.18, .34)))
    # 内圈与外圈偏淡
    elif i < 3:
        rings.append((rr, "#16191e", 1.2, random.uniform(.16, .26)))
    elif i > 22:
        rings.append((rr, "#16191e", random.uniform(1.2, 2.0), random.uniform(.20, .40)))
    else:
        rings.append((rr, "#16191e", random.uniform(1.0, 1.9), random.uniform(.10, .30)))
    r += random.uniform(16, 30)
    i += 1

# 最外一圈：剪（干净利落的整圆）
rings.append((712, "#16191e", 2.6, .92))

arcs = []
for k, (rad, col, op, dash) in enumerate([
    (188, "#9a7420", .30, "520 40 260 60"),
    (306, "#9a7420", .24, "700 30 180 50"),
    (470, "#c8621c", .26, "430 60 300 40"),
    (624, "#9a7420", .22, "820 50 240 40"),
]):
    rot = random.uniform(-40, 40)
    arcs.append((rad, col, op, dash, rot))

svg = []
svg.append('<g fill="none" stroke-linecap="round">')
for rr, col, w, op in rings:
    svg.append('  <circle cx="%d" cy="%d" r="%.1f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>' % (CX, CY, rr, col, w, op))
svg.append('</g>')

svg.append('<g fill="none" stroke-linecap="round">')
for rad, col, op, dash, rot in arcs:
    svg.append('  <circle cx="%d" cy="%d" r="%d" stroke="%s" stroke-width="2" opacity="%.2f" stroke-dasharray="%s" transform="rotate(%d %d %d)"/>'
               % (CX, CY, rad, col, op, dash, rot, CX, CY))
svg.append('</g>')

# 十二道月痕
ticks = []
import math as _m
for k in range(12):
    a = _m.radians(-90 + k * 30)
    x1 = CX + 742 * _m.cos(a); y1 = CY + 742 * _m.sin(a)
    x2 = CX + 772 * _m.cos(a); y2 = CY + 772 * _m.sin(a)
    hot = k in (6, 7, 8)
    col = "#c8621c" if hot else "#cdc6b4"
    w = 2.8 if hot else 2.0
    op = .9 if hot else 1.0
    ticks.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f"/>'
                 % (x1, y1, x2, y2, col, w, op))

html = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:#f6f4ef; overflow:hidden;
         font-family:"PingFang SC","Microsoft YaHei","Source Han Sans SC","Noto Sans CJK SC",sans-serif; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:#16191e; }
  .big { left:58px; bottom:206px; font-size:106px; font-weight:800; letter-spacing:9px; line-height:1; }
  .big span { color:#c8621c; }
  .sub { left:62px; bottom:150px; font-size:22px; font-weight:600; color:#4b5057; letter-spacing:1px; }
  .quote { left:62px; bottom:86px; font-size:19px; font-weight:600; color:#6b7078; letter-spacing:.5px; line-height:1.34; }
  .sign { right:58px; bottom:88px; font-size:15px; font-weight:800; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.6; }
  .mark { left:62px; top:104px; font-size:17px; font-weight:800; color:#c8621c; letter-spacing:8px; }
</style>
</head>
<body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="glow" cx="52%" cy="63%" r="62%">
      <stop offset="0%" stop-color="#fffdf6"/><stop offset="55%" stop-color="#f9f5ec"/><stop offset="100%" stop-color="#f0ebe0"/>
    </radialGradient>
    <filter id="grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#f6f4ef" stop-opacity=".8"/><stop offset="28%" stop-color="#f6f4ef" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
__RINGS__
  <g stroke-linecap="round">
__TICKS__
  </g>
  <line x1="0" y1="1216" x2="470" y2="1216" stroke="#16191e" stroke-width="1.6" opacity=".3"/>
  <rect x="0" y="0" width="1080" height="420" fill="url(#fade)"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t mark">年　轮</div>
  <div class="t big">二〇<span>二六</span></div>
  <div class="t sub">十二圈，一年</div>
  <div class="t quote">那些疯长的月份，后来都变成了骨架上的年轮</div>
  <div class="t sign">ERIC &amp; B166ER<br>2026.12.31</div>
</body>
</html>
"""

html = html.replace("__RINGS__", "\n".join(svg)).replace("__TICKS__", "\n".join(ticks))
io.open(OUT, "w", encoding="utf-8").write(html)
print("WROTE", OUT, len(html), "bytes;  rings=", len(rings), " arcs=", len(arcs), " ticks=", len(ticks))