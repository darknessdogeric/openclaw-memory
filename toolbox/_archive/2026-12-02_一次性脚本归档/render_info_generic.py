# -*- coding: utf-8 -*-
import sys, json
from pathlib import Path
from playwright.sync_api import sync_playwright

src = Path(sys.argv[1]); out = Path(sys.argv[2])
W = int(sys.argv[3]); H = int(sys.argv[4]); SCALE = float(sys.argv[5]) if len(sys.argv) > 5 else 2.0
CHECK = """() => {
  const issues = [];
  const R = (e) => e.getBoundingClientRect();
  document.querySelectorAll('*').forEach((e) => {
    if (e.scrollHeight - e.clientHeight > 2 || e.scrollWidth - e.clientWidth > 2) {
      const cs = getComputedStyle(e);
      if (cs.overflow !== 'visible' && cs.overflowY !== 'auto' && cs.overflowX !== 'auto') {
        issues.push(e.tagName + '.' + (e.className||'') + ' over ' + e.scrollWidth + 'x' + e.scrollHeight);
      }
    }
  });
  const b = document.body;
  if (b.scrollHeight > b.clientHeight + 2) issues.push('BODY OVERFLOW ' + b.scrollHeight + ' > ' + b.clientHeight);
  return issues;
}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(700)
    issues = pg.evaluate(CHECK)
    print("OVERFLOW:", json.dumps(issues, ensure_ascii=False) if issues else "none")
    dim = pg.evaluate("() => [document.body.scrollWidth, document.body.scrollHeight]")
    print("BODY SIZE:", dim)
    pg.screenshot(path=str(out), full_page=False)
    br.close()
print("SAVED", out, out.stat().st_size)
