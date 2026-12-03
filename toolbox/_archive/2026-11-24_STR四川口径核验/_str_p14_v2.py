# -*- coding: utf-8 -*-
"""P14 精确读数 v2：绿点聚类求圆心 → 换算 OCC/ADR 指数 → 与标签配对"""
import io, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
import pymupdf

WS = r'D:\B166ER-openclaw\workspace'
PDF = os.path.join(WS, 'anyi-ops-kb', '04_情报', '2026-11-19_STR成都研讨会_数据解码成都酒店市场_讲义.pdf')
doc = pymupdf.open(PDF)
pg = doc[13]
W, H = pg.rect.width, pg.rect.height

# 绘图区：由黑色长线确定
# 横线 y=254.0 (ADR=100)，竖线 x=489.2 (OCC=100)
X0, X1 = 112.4, 863.2   # OCC 轴 85→115
Y_TOP, Y_BOT = 116.4, 438.0   # ADR 轴 115→80
def fx(px): return 85.0 + (px - 114.4) * (115.0 - 85.0) / (864.3 - 114.4)
def fy(py): return 115.0 + (py - 116.1) * (80.0 - 115.0) / (437.7 - 116.1)

dr = pg.get_drawings()
pts = []
for d in dr:
    f = d.get('fill')
    if not f:
        continue
    r, g, b = f[0], f[1], f[2]
    if not (g > 0.35 and r < 0.35 and b > 0.25):
        continue
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            if abs(p1.x - p2.x) < 0.5 and abs(p1.y - p2.y) < 0.5:
                pts.append((p1.x, p1.y))
        elif it[0] == 'c':
            # 四段 bezier，取所有控制点，曲线中点近似
            for p in (it[1], it[2], it[3], it[4]):
                pts.append((p.x, p.y))
        elif it[0] == 're':
            rr = it[1]
            pts.append((rr.x0, rr.y0)); pts.append((rr.x1, rr.y1))
            pts.append(((rr.x0 + rr.x1) / 2, (rr.y0 + rr.y1) / 2))

# 聚类（半径 14pt 内视为同一圆）
clusters = []
for x, y in pts:
    if not (X0 - 30 < x < X1 + 30 and Y_TOP - 30 < y < Y_BOT + 30):
        continue
    hit = None
    for c in clusters:
        if abs(c['x'] - x) < 16 and abs(c['y'] - y) < 16:
            hit = c
            break
    if hit:
        hit['pts'].append((x, y))
        hit['x'] = sum(p[0] for p in hit['pts']) / len(hit['pts'])
        hit['y'] = sum(p[1] for p in hit['pts']) / len(hit['pts'])
    else:
        clusters.append({'x': x, 'y': y, 'pts': [(x, y)]})

print('聚类出圆数:', len(clusters))
for c in clusters:
    print('   圆心 (%.1f,%.1f) n=%d  → OCC=%.1f ADR=%.1f' % (c['x'], c['y'], len(c['pts']), fx(c['x']), fy(c['y'])))

# 标签
words = pg.get_text('words')
labels = []
for w in words:
    s = w[4].strip()
    if s and any(ch > '\u4e00' for ch in s) and len(s) <= 12:
        if any(k in s for k in ('成都', '重庆', '九寨沟', '乐山', '峨眉', '绵阳', '四川', '昆明', '丽江', '西双版纳', '云南')):
            labels.append((s, w[0], w[1]))
print('\n标签锚点:')
for s, x, y in labels:
    print('   %-10s (%.0f,%.0f)' % (s, x, y))

print('\n=== 圆 ↔ 标签 配对（取最近标签）===')
res = []
for c in clusters:
    best = None
    for s, x, y in labels:
        d = (x - c['x']) ** 2 + (y - c['y']) ** 2
        if best is None or d < best[0]:
            best = (d, s)
    res.append((best[1], fx(c['x']), fy(c['y']), c['x'], c['y'], best[0] ** 0.5))
for name, occ, adr, px, py, dist in sorted(res, key=lambda z: z[1]):
    print('   %-10s OCC %5.1f   ADR %5.1f   距离标签 %4.0f pt' % (name, occ, adr, dist))
