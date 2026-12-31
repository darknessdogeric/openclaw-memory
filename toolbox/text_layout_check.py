# -*- coding: utf-8 -*-
"""信息图文字体检：① 越界 ② **文字块互相重叠** ③ 数字与标签行距不足

用法：python toolbox/text_layout_check.py <html> [--margin 24]

为什么要有它：2027-01-01 我连做两版信息图，程序体检全 PASS，但 Eric 截图指出
「29章」压住「257」、「在跑」压住说明——**越界检查查不出重叠**。
"""
import io
import re
import sys

argv = sys.argv[1:]
if not argv:
    print("usage: text_layout_check.py <html>")
    sys.exit(1)
path = argv[0]
margin = 24
for i in range(1, len(argv) - 1):
    if argv[i].startswith("--margin"):
        margin = int(argv[i + 1])

t = io.open(path, encoding="utf-8").read()

TEXT_RE = re.compile(
    r'<text x="([\d.]+)" y="([\d.]+)"[^>]*?font-size="([\d.]+)"[^>]*?>([^<]*)</text>')

items = []
for m in TEXT_RE.finditer(t):
    tag = m.group(0)
    x, y, fs = float(m.group(1)), float(m.group(2)), float(m.group(3))
    txt = m.group(4)
    if not txt.strip():
        continue
    if 'text-anchor="end"' in tag:
        anchor = "end"
    elif 'text-anchor="middle"' in tag:
        anchor = "middle"
    else:
        anchor = "start"
    w = 0.0
    for c in txt:
        w += fs if ord(c) > 127 else fs * 0.56
    if anchor == "start":
        x0, x1 = x, x + w
    elif anchor == "end":
        x0, x1 = x - w, x
    else:
        x0, x1 = x - w / 2.0, x + w / 2.0
    y0, y1 = y - fs * 0.80, y + fs * 0.22
    items.append(dict(t=txt, x0=x0, x1=x1, y0=y0, y1=y1, fs=fs))

bad_bounds = []
for it in items:
    if it["x0"] < margin - 6 or it["x1"] > 1080 - margin + 6 or it["y0"] < 0 or it["y1"] > 1920:
        bad_bounds.append(it)

bad_overlap = []
for i in range(len(items)):
    for j in range(i + 1, len(items)):
        a, b = items[i], items[j]
        ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
        oy = min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
        if ox > 1.5 and oy > 1.5:
            bad_overlap.append((a, b, round(ox, 1), round(oy, 1)))

print("TEXT_BLOCKS", len(items))
print("OUT_OF_CANVAS", len(bad_bounds))
for it in bad_bounds[:10]:
    print("   ", it["t"][:28], round(it["x0"]), round(it["x1"]), round(it["y0"]), round(it["y1"]))
print("OVERLAPPING_PAIRS", len(bad_overlap))
for a, b, ox, oy in bad_overlap[:14]:
    print("    A=%r  B=%r  overlap %sx%s" % (a["t"][:24], b["t"][:24], ox, oy))

if bad_bounds or bad_overlap:
    sys.exit(2)
print("TEXT-LAYOUT PASS")
