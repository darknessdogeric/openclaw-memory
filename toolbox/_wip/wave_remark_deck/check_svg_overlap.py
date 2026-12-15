# -*- coding: utf-8 -*-
"""SVG 内部文字/图形重叠检查（HTML 叶子节点检测覆盖不到 SVG 内部）"""
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
HTML = os.path.join(D, "03_文化内容输出平台_信息图_9x16.html")
JS = r"""
() => {
  const res = [];
  document.querySelectorAll('svg').forEach((svg, si) => {
    const items = [];
    svg.querySelectorAll('text, rect, line, circle, polyline, path').forEach(el => {
      let b;
      try { b = el.getBBox(); } catch (e) { return; }
      if (b.width < 0.5 || b.height < 0.5) return;
      const m = el.getCTM ? el.getCTM() : null;
      let x = b.x, y = b.y, w = b.width, h = b.height;
      if (m) {
        const p1 = svg.createSVGPoint(); p1.x = b.x; p1.y = b.y;
        const p2 = svg.createSVGPoint(); p2.x = b.x + b.width; p2.y = b.y + b.height;
        const a = p1.matrixTransform(m), c = p2.matrixTransform(m);
        x = Math.min(a.x, c.x); y = Math.min(a.y, c.y);
        w = Math.abs(c.x - a.x); h = Math.abs(c.y - a.y);
      }
      items.push({tag: el.tagName, x, y, w, h, t: (el.textContent || '').trim().slice(0, 24)});
    });
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const A = items[i], B = items[j];
      if (A.tag === 'line' || B.tag === 'line') continue;
      if (A.tag === 'path' || B.tag === 'path' || A.tag === 'polyline' || B.tag === 'polyline') continue;
      if (A.tag === 'rect' && B.tag === 'rect') continue;
      const ox = Math.min(A.x + A.w, B.x + B.w) - Math.max(A.x, B.x);
      const oy = Math.min(A.y + A.h, B.y + B.h) - Math.max(A.y, B.y);
      if (ox > 2 && oy > 2) res.push({svg: si, ox: Math.round(ox), oy: Math.round(oy),
        a: A.tag + ':' + A.t, b: B.tag + ':' + B.t});
    }
  });
  return res;
}
"""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--disable-gpu"])
    pg = b.new_context(viewport={"width":1080,"height":1920}).new_page()
    pg.goto("file:///" + HTML.replace("\\","/"), wait_until="networkidle")
    pg.wait_for_timeout(600)
    res = pg.evaluate(JS)
    b.close()
print("SVG overlaps:", len(res))
for r in res:
    print("  svg%d ox=%d oy=%d | %s  <>  %s" % (r["svg"], r["ox"], r["oy"], r["a"], r["b"]))
