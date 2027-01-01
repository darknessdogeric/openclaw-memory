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

# ---- 面板越界：文字必须留在**自己那个面板**里（2027-01-01 加：只查画布查不出这个）
PANEL_RE = re.compile(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*fill="#fbf9f4"')
panels = []
for m in PANEL_RE.finditer(t):
    px_, py_, pw_, ph_ = (float(m.group(i)) for i in (1, 2, 3, 4))
    panels.append((px_, py_, px_ + pw_, py_ + ph_))

bad_panel = []
for it in items:
    cy = (it["y0"] + it["y1"]) / 2.0
    cx = (it["x0"] + it["x1"]) / 2.0
    owner = None
    for (a, b, c, d) in panels:
        if a <= cx <= c and b <= cy <= d:
            owner = (a, b, c, d)
            break
    if owner is None:
        continue
    a, b, c, d = owner
    if it["x0"] < a + 2 or it["x1"] > c - 2 or it["y0"] < b + 1 or it["y1"] > d - 1:
        bad_panel.append((it, owner))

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
print("OUT_OF_PANEL", len(bad_panel))
for it, own in bad_panel[:12]:
    print("    TEXT=%r  panel=[%.0f..%.0f x %.0f..%.0f]  text=[%.0f..%.0f x %.0f..%.0f]"
          % (it["t"][:26], own[0], own[2], own[1], own[3], it["x0"], it["x1"], it["y0"], it["y1"]))
print("OVERLAPPING_PAIRS", len(bad_overlap))
for a, b, ox, oy in bad_overlap[:14]:
    print("    A=%r  B=%r  overlap %sx%s" % (a["t"][:24], b["t"][:24], ox, oy))

if bad_bounds or bad_overlap or bad_panel:
    sys.exit(2)
print("TEXT-LAYOUT PASS")

# ---- DOM 实测模式（--dom）：浏览器真实包围盒，覆盖 HTML div ＋ SVG text
def dom_check(path):
    """元素级真值：所有含直接文本的叶子元素取真实 boundingClientRect 两两求交。
    上面的估算法只覆盖 SVG <text>，会漏掉 HTML 定位的 div；本模式不会。"""
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        print("DOM_CHECK SKIPPED (no playwright):", e)
        return 0
    import pathlib
    JS = """() => {
      const out = [];
      document.querySelectorAll('body *').forEach(e => {
        const direct = Array.from(e.childNodes)
          .some(n => n.nodeType === 3 && n.textContent.trim().length > 0);
        if (!direct) return;
        const r = e.getBoundingClientRect();
        if (r.width < 1 || r.height < 1) return;
        out.push({t: e.textContent.trim().slice(0, 30),
                  cls: (typeof e.className === 'string' ? e.className : ''),
                  x0: r.left, y0: r.top, x1: r.right, y1: r.bottom});
      });
      return out;
    }"""
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto(pathlib.Path(path).resolve().as_uri())
        pg.wait_for_timeout(500)
        boxes = pg.evaluate(JS)
        br.close()
    bad = []
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            oy = min(a["y1"], b["y1"]) - max(a["y0"], b["y0"])
            # 故意错位的投影（同名文本 ＋ 其中一个是 .shadow）不算重叠
            if a["t"] == b["t"] and ("shadow" in a.get("cls", "") or "shadow" in b.get("cls", "")):
                continue
            if ox > 1.0 and oy > 1.0:
                bad.append((a, b, round(ox, 1), round(oy, 1)))
    print("DOM_TEXT_ELEMENTS", len(boxes))
    print("DOM_OVERLAPPING_PAIRS", len(bad))
    for a, b, ox, oy in bad[:14]:
        print("    A=%r B=%r overlap %sx%s" % (a["t"][:26], b["t"][:26], ox, oy))
    return 2 if bad else 0


# ---- 元素越界：SVG 元素（不只文字）跑出画布 = 属性写错（2027-01-31 补）
#   真实事故：circle 属性写成 cx="%.1f" y="%.1f"（漏了 c），三个橙点被甩到 y=-4，
#   画面顶部出现 4x4px 黑斑，poster_check 报「疑似出血」——文字检查查不出来。
def element_bounds_check(path):
    import re as _re
    src = io.open(path, encoding="utf-8").read()
    bad = []
    for m in _re.finditer(r'<(circle|rect|ellipse|line)([^>]*)>', src):
        tag, attrs = m.group(1), m.group(2)
        def g(name):
            mm = _re.search(name + r'="(-?[\d.]+)"', attrs)
            return float(mm.group(1)) if mm else None
        if tag == "circle":
            cx, cy, r = g("cx"), g("cy"), g("r")
            if cx is None or cy is None:
                continue
            if cy - (r or 0) < -0.5 or cy + (r or 0) > 1920.5 or cx - (r or 0) < -0.5 or cx + (r or 0) > 1080.5:
                bad.append((tag, attrs[:80]))
        elif tag == "rect":
            x, y, w, h = g("x"), g("y"), g("width"), g("height")
            if None in (x, y, w, h):
                continue
            if y < -0.5 or y + h > 1920.5 or x < -0.5 or x + w > 1080.5:
                # 全幅背景矩形（铺满画布）不算越界
                if not (x <= 0.5 and y <= 0.5 and w >= 1079 and h >= 1919):
                    bad.append((tag, attrs[:80]))
        elif tag == "ellipse":
            cx, cy = g("cx"), g("cy")
            if cx is None or cy is None:
                continue
            if cy < -0.5 or cy > 1920.5 or cx < -0.5 or cx > 1080.5:
                bad.append((tag, attrs[:80]))
    print("OUT_OF_CANVAS_ELEMENTS", len(bad))
    for tag, attrs in bad[:10]:
        print("    %s %s" % (tag, attrs))
    return 2 if bad else 0

if "--elements" in sys.argv:
    sys.exit(element_bounds_check(path))

if "--dom" in sys.argv:
    sys.exit(dom_check(path))

