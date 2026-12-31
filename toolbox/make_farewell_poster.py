# -*- coding: utf-8 -*-
"""2026 告别 / 2027 期待 · 海报生成器（母题：共轮 —— 两株年轮，一株闭合，一株未闭合）
确定性随机（固定 seed）→ 可复现。走 graphic-design 管线：设计哲学 → 母题 → 风格 → 排版数值 → 渲染 → 体检 → 导出
"""
import io, math, os, random, sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

DST = r"D:\产业发展部\标准与模板\方法论沉淀"
OUT_HTML = os.path.join(DST, "2026-12-31_告别与期待_共轮_9x16.html")
random.seed(20261231)

PAPER, INK, ORANGE, GOLD = "#f6f4ef", "#16191e", "#c8621c", "#9a7420"

CXA, CXB, CY = 438, 662, 986
RMAX = 382
GROUND = CY + RMAX

svg = []
svg.append('  <ellipse cx="550" cy="986" rx="112" ry="365" fill="#e0b177" opacity=".06"/>')
svg.append('  <circle cx="872" cy="262" r="300" fill="url(#lamp)" opacity=".55"/>')
svg.append('  <g fill="none" stroke-linecap="round">')

# 2026：闭合的一株 —— 实线墨环，一圈一圈收紧
r = 96.0
i = 0
while r < RMAX - 6:
    rr = r + random.uniform(-4, 4)
    w = 1.0 + random.uniform(0, 1.5)
    op = random.uniform(0.16, 0.42)
    svg.append('  <circle cx="%d" cy="%d" r="%.1f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>' % (CXA, CY, rr, INK, w, op))
    r += random.uniform(26, 44)
    i += 1
svg.append('  <circle cx="%d" cy="%d" r="%.1f" stroke="%s" stroke-width="3" opacity=".95"/>' % (CXA, CY, RMAX, INK))

# 2027：未闭合的一株 —— 每一圈只画一段，越外越淡、越开放
r = 96.0
i = 0
while r < RMAX - 6:
    rr = r + random.uniform(-4, 4)
    span = 210 + i * 16            # 越外圈画得越开
    start = random.uniform(-200, 160)
    op = random.uniform(0.18, 0.5)
    w = 1.1 + random.uniform(0, 1.4)
    a0 = math.radians(start)
    a1 = math.radians(start + span)
    x0, y0 = CXB + rr * math.cos(a0), CY + rr * math.sin(a0)
    x1, y1 = CXB + rr * math.cos(a1), CY + rr * math.sin(a1)
    large = 1 if span > 180 else 0
    svg.append('  <path d="M %.1f %.1f A %.1f %.1f 0 %d 1 %.1f %.1f" stroke="%s" stroke-width="%.2f" opacity="%.2f"/>'
               % (x0, y0, rr, rr, large, x1, y1, ORANGE, w, op))
    r += random.uniform(26, 44)
    i += 1
# 2027 的未闭合留白：只在顶端画一段收束的弧
svg.append('  <path d="M %.1f %.1f A %.1f %.1f 0 0 1 %.1f %.1f" stroke="%s" stroke-width="2.6" opacity=".85"/>'
           % (CXB + RMAX * math.cos(math.radians(-62)), CY + RMAX * math.sin(math.radians(-62)),
              RMAX, RMAX, CXB + RMAX * math.cos(math.radians(-18)), CY + RMAX * math.sin(math.radians(-18)), ORANGE))
svg.append('</g>')

# 地平线：两株站在同一条线上
svg.append('  <line x1="56" y1="%.0f" x2="1024" y2="%.0f" stroke="%s" stroke-width="1.4" opacity=".28"/>' % (GROUND, GROUND, INK))

# 共同之处：一枚点，落在两株重叠的心上
svg.append('  <circle cx="%.0f" cy="%.0f" r="7" fill="%s" opacity=".9"/>' % ((CXA + CXB) / 2.0, CY, ORANGE))

HTML = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8"><style>
  * { margin:0; padding:0; box-sizing:border-box; }
  html,body { width:1080px; height:1920px; }
  body { position:relative; background:%(paper)s; overflow:hidden;
         font-family:"Songti SC","SimSun","Source Han Serif SC","Noto Serif CJK SC","PingFang SC","Microsoft YaHei",sans-serif;
         -webkit-font-smoothing:antialiased; }
  svg { position:absolute; inset:0; display:block; }
  .t { position:absolute; color:%(ink)s; }
  .kicker { left:58px; top:92px; font-size:18px; font-weight:700; color:%(orange)s; letter-spacing:7px; }
  .title { left:58px; top:126px; font-size:80px; font-weight:700; letter-spacing:12px; line-height:1.04; }
  .sub { left:62px; top:238px; font-size:19px; font-weight:600; color:#6b7078; letter-spacing:2px; line-height:1.34; }
  .labA { left:246px; top:%(labAy)dpx; font-size:16px; font-weight:700; color:#7b818a; letter-spacing:2px; line-height:1.34; }
  .labB { left:734px; top:%(labBy)dpx; font-size:16px; font-weight:700; color:%(orange)s; letter-spacing:2px; line-height:1.34; }
  .l1 { left:60px; bottom:286px; font-size:27px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.36; }
  .l2 { left:62px; bottom:228px; font-size:27px; font-weight:700; letter-spacing:2px; color:%(ink)s; line-height:1.36; }
  .l3 { left:62px; bottom:168px; font-size:24px; font-weight:700; color:%(orange)s; letter-spacing:2px; line-height:1.36; }
  .sign { right:58px; bottom:52px; font-size:15px; font-weight:800; color:#7b818a; letter-spacing:1px; text-align:right; line-height:1.6; }
  .note { left:62px; bottom:54px; font-size:15px; font-weight:600; color:#8a8f96; letter-spacing:1px; line-height:1.34; }
</style></head><body>
<svg width="1080" height="1920" viewBox="0 0 1080 1920" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <radialGradient id="glow" cx="51%%" cy="52%%" r="62%%">
      <stop offset="0%%" stop-color="#fffdf6"/><stop offset="55%%" stop-color="#f9f5ec"/><stop offset="100%%" stop-color="#f0ebe0"/>
    </radialGradient>
    <radialGradient id="lamp" cx="50%%" cy="50%%" r="50%%">
      <stop offset="0%%" stop-color="#f7d3a2" stop-opacity=".85"/><stop offset="55%%" stop-color="#f0c08a" stop-opacity=".22"/><stop offset="100%%" stop-color="#f0c08a" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="vig" cx="50%%" cy="48%%" r="72%%">
      <stop offset="58%%" stop-color="#c9c0ad" stop-opacity="0"/><stop offset="100%%" stop-color="#b3a894" stop-opacity=".45"/>
    </radialGradient>
    <filter id="grain" x="0" y="0" width="100%%" height="100%%">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="7"/>
      <feColorMatrix type="saturate" values="0"/>
    </filter>
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%%" stop-color="%(paper)s" stop-opacity=".7"/><stop offset="22%%" stop-color="%(paper)s" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="1080" height="1920" fill="url(#glow)"/>
%(svg)s
  <rect x="0" y="0" width="1080" height="360" fill="url(#fade)"/>
  <rect width="1080" height="1920" fill="url(#vig)" opacity=".55"/>
  <rect width="1080" height="1920" filter="url(#grain)" opacity=".045" style="mix-blend-mode:multiply"/>
</svg>
  <div class="t kicker">年 轮 ｜ 旧 岁 与 未 竟</div>
  <div class="t title">年轮会记得</div>
  <div class="t sub">旧的那一圈，已经收好了。</div>
  <div class="t labA">二〇二六　已收口</div>
  <div class="t labB">二〇二七　待续</div>
  <div class="t l1">两圈相叠的地方，藏着一整个夏天。</div>
  <div class="t l2">灯还亮着的那些夜晚，都长在这一圈里。</div>
  <div class="t l3">未合拢的那一圈，先放在那儿。</div>
  <div class="t note">新的那一圈，还欠着一段。</div>
  <div class="t sign">ERIC &amp; B166ER<br>二〇二六 → 二〇二七</div>
</body></html>
""" % {
    "paper": PAPER, "ink": INK, "orange": ORANGE, "svg": "\n".join(svg),
    "labAy": CY - RMAX - 46, "labBy": CY - RMAX - 46,
}

io.open(OUT_HTML, "w", encoding="utf-8").write(HTML)
print("WROTE", OUT_HTML, len(HTML), "bytes")
print("ground y =", GROUND, " centers =", CXA, CXB, CY)