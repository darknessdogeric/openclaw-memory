# -*- coding: utf-8 -*-
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

src = Path(sys.argv[1]); png = Path(sys.argv[2])
W = int(sys.argv[3]); H = int(sys.argv[4]); SCALE = float(sys.argv[5]) if len(sys.argv)>5 else 2.0
CHECK = """() => {
  const issues = [];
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
  const vw = window.innerWidth, vh = window.innerHeight;
  if (b.scrollWidth > vw + 2) issues.push('CLIPPED-X ' + b.scrollWidth + ' > vw ' + vw);
  if (b.scrollHeight > vh + 2) issues.push('CLIPPED-Y ' + b.scrollHeight + ' > vh ' + vh);
  return issues;
}"""
with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=SCALE)
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(700)
    issues = pg.evaluate(CHECK)
    print("OVERFLOW:", ("; ".join(issues) if issues else "none"))
    vw, vh = pg.evaluate("() => [window.innerWidth, window.innerHeight]")
    clipped = [x for x in issues if x.startswith("CLIPPED") or x.startswith("BODY OVERFLOW")]
    print("FIT:", ("OK vp=%dx%d" % (vw, vh)) if not clipped else ("BAD vp=%dx%d" % (vw, vh)))
    print("BODY SIZE:", pg.evaluate("() => [document.body.scrollWidth, document.body.scrollHeight]"))
    pg.screenshot(path=str(png), full_page=False)
    br.close()
print("SAVED", png, png.stat().st_size)

# thumbnail
from PIL import Image
im = Image.open(png).convert("RGB")
im.thumbnail((800, 800), Image.LANCZOS)
tp = png.with_name(png.stem + "_thumb.png")
im.save(tp, "PNG")
print("THUMB", tp, im.size)

if clipped:
    print("FIT-FAIL: 内容超出视口，full_page=False 会裁切；请修正版式后重出")
    sys.exit(2)
