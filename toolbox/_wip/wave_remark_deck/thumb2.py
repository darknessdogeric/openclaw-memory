import sys
from playwright.sync_api import sync_playwright
html, out, w, h = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
with sync_playwright() as pw:
    b = pw.chromium.launch(args=['--disable-gpu'])
    pg = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()
    pg.goto('file:///' + html.replace('\\', '/'), wait_until='networkidle')
    pg.wait_for_timeout(600)
    pg.screenshot(path=out)
    b.close()
print('ok', out)