# -*- coding: utf-8 -*-
"""量 b-circle / brand / pgnum / meta 的实际矩形，判断遮挡是否真实。"""
import os, sys
from playwright.sync_api import sync_playwright
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
D = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点",
             "2026国庆酒店行业全景_小红书9图")

PROBE = """() => {
  const g = s => {
    const e = document.querySelector(s);
    if (!e) return null;
    const r = e.getBoundingClientRect();
    return {sel: s, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width),
            h: Math.round(r.height), txt: (e.textContent||"").trim().slice(0, 30)};
  };
  return [".bmark-tl", ".b-circle", ".b-text", ".brand", ".pgnum", ".meta"].map(g);
}"""

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
    ctx = b.new_context(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
    pg = ctx.new_page()
    pg.goto("file:///" + os.path.join(D, "p03_value.html").replace("\\", "/"),
            wait_until="load", timeout=60000)
    pg.wait_for_timeout(600)
    rows = pg.evaluate(PROBE)
    b.close()
for r in rows:
    if r:
        print("  %-12s x=%-5s y=%-5s w=%-4s h=%-4s  %s" % (r["sel"], r["x"], r["y"], r["w"], r["h"], r["txt"]))