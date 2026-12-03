# -*- coding: utf-8 -*-
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright
src = Path(sys.argv[1])
DIAG = """() => {
  const out = [];
  const W = document.documentElement.clientWidth;
  document.querySelectorAll('*').forEach((e) => {
    const r = e.getBoundingClientRect();
    if (r.right > W + 1 || r.left < -1) {
      out.push({
        sel: e.tagName + '.' + (e.className || '(none)'),
        l: Math.round(r.left), r: Math.round(r.right), w: Math.round(r.width),
        txt: (e.textContent || '').trim().slice(0, 46)
      });
    }
  });
  return {W: W, bodyW: document.body.scrollWidth, bodyH: document.body.scrollHeight, out: out.slice(0, 14)};
}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": 1080, "height": 1440})
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(500)
    print(json.dumps(pg.evaluate(DIAG), ensure_ascii=False, indent=1))
    br.close()