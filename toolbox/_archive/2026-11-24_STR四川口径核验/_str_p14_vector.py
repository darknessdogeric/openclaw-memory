# -*- coding: utf-8 -*-
"""精确提取 STR 讲义 P14 散点坐标：把绿色圆点中心换算成 OCC/ADR 指数"""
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
print('页面尺寸 %.1f x %.1f pt' % (W, H))

# --- 1. 取文本块坐标：找轴标签 85/90/.../115 与 80..115 ---
words = pg.get_text('words')
print('文本词数', len(words))
axis_x = {}
axis_y = {}
for w in words:
    x0, y0, x1, y1, txt = w[0], w[1], w[2], w[3], w[4]
    s = txt.strip()
    if s in ('85', '90', '95', '100', '105', '110', '115'):
        axis_x.setdefault(s, []).append((x0, y0, x1, y1))
    if s in ('80', '85', '90', '95', '100', '105', '110', '115'):
        axis_y.setdefault(s, []).append((x0, y0, x1, y1))
print('\n--- X 轴候选标签(底部, y0>0.6H) ---')
for s, v in sorted(axis_x.items()):
    for (x0, y0, x1, y1) in v:
        if y0 > 0.55 * H:
            print('  x=%-4s cx=%.1f  y=%.1f' % (s, (x0 + x1) / 2, y0))
print('\n--- Y 轴候选标签(左侧, x0<0.2W) ---')
for s, v in sorted(axis_y.items()):
    for (x0, y0, x1, y1) in v:
        if x0 < 0.20 * W:
            print('  y=%-4s cy=%.1f  x=%.1f' % (s, (y0 + y1) / 2, x0))

# --- 2. 取绘图：找绿色圆点 ---
dr = pg.get_drawings()
print('\n绘图对象数', len(dr))
pts = []
for d in dr:
    f = d.get('fill')
    if not f:
        continue
    r, g, b = f[0], f[1], f[2]
    if not (g > 0.35 and r < 0.35 and b > 0.25):   # 青绿
        continue
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            if abs(p1.x - p2.x) < 0.4 and abs(p1.y - p2.y) < 0.4:
                pts.append(((p1.x + p2.x) / 2, (p1.y + p2.y) / 2))
        elif it[0] == 'c':
            for p in (it[1], it[2], it[3], it[4]):
                if abs(p.x - it[1].x) < 0.4 and abs(p.y - it[1].y) < 0.4:
                    pts.append((p.x, p.y))
print('绿点候选', len(pts))

# 去重
uniq = []
for x, y in pts:
    if not any(abs(x - a) < 2 and abs(y - b) < 2 for a, b in uniq):
        uniq.append((x, y))
print('去重后', len(uniq))

# --- 3. 标定：找黑色坐标轴线（长水平线/长竖线） ---
lines = []
for d in dr:
    for it in d['items']:
        if it[0] == 'l':
            p1, p2 = it[1], it[2]
            L = max(abs(p2.x - p1.x), abs(p2.y - p1.y))
            if L > 300:
                lines.append((p1, p2, L))
for p1, p2, L in lines:
    print('  长线 (%.1f,%.1f)->(%.1f,%.1f) L=%.1f' % (p1.x, p1.y, p2.x, p2.y, L))

# --- 4. 用文本标签标定轴映射 ---
xb = {}
for s in ('85', '90', '95', '100', '105', '110', '115'):
    for (x0, y0, x1, y1) in axis_x.get(s, []):
        if y0 > 0.55 * H:
            xb[s] = (x0 + x1) / 2
yb = {}
for s in ('80', '85', '90', '95', '100', '105', '110', '115'):
    for (x0, y0, x1, y1) in axis_y.get(s, []):
        if x0 < 0.20 * W:
            yb[s] = (y0 + y1) / 2

if len(xb) >= 3 and len(yb) >= 3:
    xs = sorted(xb, key=lambda k: xb[k])
    ys = sorted(yb, key=lambda k: yb[k])
    def mk(m, keys, pts_map):
        (k1, k2) = (keys[0], keys[-1])
        return lambda v: float(k1) + (v - pts_map[k1]) * (float(k2) - float(k1)) / (pts_map[k2] - pts_map[k1])
    fx = mk(None, xs, xb)
    fy = mk(None, ys, yb)
    print('\nX 标定:', [(k, round(xb[k], 1)) for k in xs])
    print('Y 标定:', [(k, round(yb[k], 1)) for k in ys])
    print('\n--- 绿点换算（未命名，按位置）---')
    res = []
    for x, y in uniq:
        if 0.05 * W < x < 0.95 * W and 0.05 * H < y < 0.95 * H:
            occ = fx(x); adr = fy(y)
            res.append((round(occ, 1), round(adr, 1), round(x, 1), round(y, 1)))
    for r in sorted(res, key=lambda z: -z[3]):
        print('   OCC≈%-6s ADR≈%-6s  (px %.0f,%.0f)' % (r[0], r[1], r[2], r[3]))
    print('\n--- 标签文字位置（用于配对）---')
    for w in words:
        s = w[4].strip()
        if any(k in s for k in ('成都', '重庆', '九寨沟', '乐山', '峨眉', '绵阳', '四川', '昆明', '丽江', '西双版纳', '云南')):
            print('   %-8s (%.0f,%.0f)' % (s[:8], w[0], w[1]))
else:
    print('\n轴标签不足，无法标定。x=%d y=%d' % (len(xb), len(yb)))
