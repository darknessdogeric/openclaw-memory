# -*- coding: utf-8 -*-
"""2027 新年快乐 —— 贺卡海报（喜庆版）

与年度系列刻意分开：黑体厚重 ＋ 朱红 ＋ 金 ＋ 纸底。
母题：灯笼（提梁 ＋ 流苏 ＋ 暖光）｜烟花（放射线 ＋ 火星）｜纸屑｜朱印。
确定性随机（seed 固定）→ 可复现。
"""
import io
import math
import os
import random
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT = os.path.join(DST, "2027-01-01_新年快乐_9x16.html")
rng = random.Random(20270101)

PAPER = "#f7f1e4"
RED = "#b8402f"
GOLD = "#c9a227"
INK = "#16191e"

W, H = 1080, 1920
svg = []


def lantern(cx, top, scale, hue):
    """提梁 ＋ 灯身 ＋ 流苏 ＋ 暖光"""
    o = []
    s = scale
    body_rx, body_ry = 52 * s, 62 * s
    body_cy = top + 34 * s + body_ry
    # 提绳
    o.append('  <line x1="%.1f" y1="0" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity=".70"/>'
             % (cx, cx, top + 34 * s, GOLD, 2.2 * s))
    # 提梁
    o.append('  <path d="M %.1f %.1f a %.1f %.1f 0 0 1 %.1f 0" fill="none" stroke="%s" stroke-width="%.1f" opacity=".85"/>'
             % (cx - 26 * s, top + 36 * s, 26 * s, 20 * s, 52 * s, GOLD, 3 * s))
    # 上下金盖
    o.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>'
             % (cx - 30 * s, top + 30 * s, 60 * s, 11 * s, 5 * s, GOLD))
    o.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="%.1f" fill="%s"/>'
             % (cx - 30 * s, body_cy + body_ry - 8 * s, 60 * s, 11 * s, 5 * s, GOLD))
    # 灯身
    o.append('  <ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="%s"/>'
             % (cx, body_cy, body_rx, body_ry, hue))
    # 金色竖骨
    for k in (-1, 0, 1):
        o.append('  <path d="M %.1f %.1f Q %.1f %.1f %.1f %.1f" fill="none" stroke="%s" stroke-width="%.1f" opacity=".55"/>'
                 % (cx + k * 17 * s, body_cy - body_ry * 0.92,
                    cx + k * 22 * s, body_cy,
                    cx + k * 17 * s, body_cy + body_ry * 0.92, GOLD, 2.2 * s))
    o.append('  <ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="none" stroke="%s" stroke-width="%.1f" opacity=".70"/>'
             % (cx, body_cy, body_rx, body_ry, GOLD, 2.4 * s))
    # 流苏
    ty = body_cy + body_ry + 10 * s
    for k in range(7):
        a = (k - 3) * 0.18
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity=".75" stroke-linecap="round"/>'
                 % (cx, ty, cx + math.sin(a) * 30 * s, ty + 46 * s, GOLD, 2.2 * s))
    o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s"/>' % (cx, ty + 52 * s, 9 * s, GOLD))
    return "\n".join(o), body_cy


def firework(cx, cy, r, color, n=26):
    """放射烟花"""
    o = []
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.05, 0.05)
        rr = r * rng.uniform(0.72, 1.0)
        x2, y2 = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        o.append('  <line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%.1f" opacity="%.2f" stroke-linecap="round"/>'
                 % (cx, cy, x2, y2, color, rng.uniform(1.6, 3.0), rng.uniform(0.45, 0.9)))
        o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity="%.2f"/>'
                 % (x2, y2, rng.uniform(1.8, 3.6), color, rng.uniform(0.5, 0.95)))
    o.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="%s" opacity=".9"/>' % (cx, cy, 5.0, color))
    return "\n".join(o)


# ---------------------------------------------------------------- 画面元素
# 暖光（灯笼的喜庆底光）
svg.append('  <circle cx="540" cy="360" r="640" fill="url(#warm)"/>')

# 灯笼（三个，高低错落）
for cx, top, sc, hue in ((196, 0, 1.0, RED), (540, 0, 1.24, RED), (884, 0, 0.92, RED)):
    body, cy = lantern(cx, top, sc, hue)
    svg.append('  <circle cx="%.1f" cy="%.1f" r="%.1f" fill="url(#glow)"/>' % (cx, cy, 210 * sc))
    svg.append(body)

# 烟花（左上 / 右上 / 中下）
svg.append(firework(150, 560, 190, GOLD, 28))
svg.append(firework(946, 690, 165, RED, 24))
svg.append(firework(300, 1360, 150, GOLD, 22))
svg.append(firework(880, 1500, 132, RED, 20))

# 纸屑
for i in range(96):
    x = rng.uniform(20, 1060)
    y = rng.uniform(20, 1880)
    w = rng.uniform(6, 15)
    h = rng.uniform(9, 22)
    col = RED if rng.random() < 0.42 else GOLD
    rot = rng.uniform(0, 180)
    op = rng.uniform(0.30, 0.85)
    svg.append('  <rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="1.5" fill="%s" opacity="%.2f" transform="rotate(%.1f %.1f %.1f)"/>'
               % (x, y, w, h, col, op, rot, x + w / 2, y + h / 2))

# 祥云弧线（底部）
for k in range(3):
    cx = 350 + k * 280
    cy = 1806 + (k % 2) * 26
    d = ("M %.1f %.1f "
         "a 26 26 0 0 1 46 -20 "
         "a 32 32 0 0 1 58 4 "
         "a 24 24 0 0 1 40 20 "
         "l -144 0 z") % (cx - 72, cy)
    svg.append('  <path d="%s" fill="none" stroke="%s" stroke-width="2.6" opacity=".38" stroke-linejoin="round" stroke-linecap="round"/>'
               % (d, GOLD))

TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"PingFang SC","Microsoft YaHei","Source Han Sans SC","Noto Sans CJK SC","Hiragino Sans GB","Heiti SC",sans-serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .year { left:50px; top:520px; font-size:300px; font-weight:800; letter-spacing:10px; line-height:1; }
  .shadow { left:60px; top:533px; font-size:300px; font-weight:800; letter-spacing:10px; line-height:1; color:%(red)s; }
  .gold { left:50px; top:520px; font-size:300px; font-weight:800; letter-spacing:10px; line-height:1;
          background:linear-gradient(160deg,#e6c357 0%%,%(gold)s 46%%,#9c7a1a 100%%);
          -webkit-background-clip:text; background-clip:text; color:transparent;
          -webkit-text-stroke:3px %(ink)s; }
  .title { left:56px; top:900px; font-size:104px; font-weight:800; color:%(red)s; letter-spacing:14px; line-height:1.06; }
  .line { left:60px; top:1052px; font-size:30px; font-weight:600; color:#6a5f4c; letter-spacing:4px; line-height:1.4; }
  .meta { left:60px; bottom:106px; font-size:22px; font-weight:700; color:%(red)s; letter-spacing:8px; line-height:1.4; }
  .seal { right:66px; top:1180px; font-size:38px; font-weight:800; color:%(paper)s; letter-spacing:4px; line-height:1.22;
          text-align:center; background:%(red)s; padding:16px 20px 18px 20px; border-radius:10px;
          transform:rotate(-7deg); }
  .sign { left:60px; bottom:58px; font-size:24px; font-weight:800; color:%(ink)s; letter-spacing:4px; line-height:1.4; }
</style></head><body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="warm" cx="50%%" cy="16%%" r="62%%">
      <stop offset="0%%" stop-color="#fdf3d8" stop-opacity=".95"/>
      <stop offset="46%%" stop-color="#faeac9" stop-opacity=".55"/>
      <stop offset="100%%" stop-color="#f7f1e4" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glow" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0%%" stop-color="#ffd98a" stop-opacity=".55"/>
      <stop offset="46%%" stop-color="#f3c96b" stop-opacity=".20"/>
      <stop offset="100%%" stop-color="#f3c96b" stop-opacity="0"/>
    </radialGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="11"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
  </defs>
  <rect width="1080" height="1920" fill="%(paper)s"/>
  <rect x="34" y="34" width="1012" height="1852" fill="none" stroke="%(gold)s" stroke-width="2.4" opacity=".55"/>
  <rect x="46" y="46" width="988" height="1828" fill="none" stroke="%(gold)s" stroke-width="1" opacity=".32"/>
%(svg)s
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".04" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t shadow year">2027</div>
  <div class="t gold year">2027</div>
  <div class="t title">新年快乐</div>
  <div class="t line">旧年收进灯笼里，新年从灯下开始</div>
  <div class="t seal">新<br>年</div>
  <div class="t meta">二 〇 二 七 · 元 旦</div>
  <div class="t sign">ERIC &amp; B166ER</div>
</body></html>
"""

HTML = TEMPLATE % {
    "paper": PAPER, "red": RED, "gold": GOLD, "ink": INK,
    "svg": chr(10).join(svg),
}

io.open(OUT, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT, len(HTML), "bytes")
