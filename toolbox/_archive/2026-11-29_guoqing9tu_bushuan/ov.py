# -*- coding: utf-8 -*-
"""查 9 图 ov=3 的具体重叠对，判断是真重叠还是探针假阳性。"""
import os, sys, json
from playwright.sync_api import sync_playwright
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
D = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点",
             "2026国庆酒店行业全景_小红书9图")

PROBE = """() => {
  const poster = document.querySelector(".poster");
  const items = [...poster.querySelectorAll("*")].filter(e => {
    const t = (e.textContent || "").trim();
    return t.length > 0 && e.children.length === 0;
  });
  const pairs = [];
  for (let i = 0; i < items.length; i++) {
    const a = items[i].getBoundingClientRect();
    for (let j = i + 1; j < items.length; j++) {
      const b = items[j].getBoundingClientRect();
      const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ix > 1.5 && iy > 1.5) pairs.push({
        a: (items[i].className || items[i].tagName) + " :: " + items[i].textContent.trim().slice(0, 24),
        b: (items[j].className || items[j].tagName) + " :: " + items[j].textContent.trim().slice(0, 24),
        ix: Math.round(ix), iy: Math.round(iy),
        aInB: items[j].contains(items[i]), bInA: items[i].contains(items[j]),
      });
    }
  }
  return pairs;
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
    ctx = b.new_context(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto("file:///" + os.path.join(D, "p03_value.html").replace("\\", "/"),
            wait_until="load", timeout=60000)
    pg.wait_for_timeout(600)
    pairs = pg.evaluate(PROBE)
    b.close()
for p in pairs:
    print("  %-46s X %-40s ix=%s iy=%s nested=%s/%s" % (p["a"], p["b"], p["ix"], p["iy"], p["aInB"], p["bInA"]))
print("count:", len(pairs))