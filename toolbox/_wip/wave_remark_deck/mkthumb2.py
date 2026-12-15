# -*- coding: utf-8 -*-
"""用 Chromium 生成缩略图（无 PIL）"""
import os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
code = [
"import sys",
"from playwright.sync_api import sync_playwright",
"html, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3])",
"h = int(w * 1920 / 1080) if '16x9' in html else int(w * 1920 / 1080)",
"with sync_playwright() as pw:",
"    b = pw.chromium.launch(args=['--disable-gpu'])",
"    pg = b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=1).new_page()",
"    pg.goto('file:///' + html.replace('\\\\', '/'), wait_until='networkidle')",
"    pg.wait_for_timeout(500)",
"    pg.screenshot(path=out)",
"    b.close()",
"print('ok', out)",
]
open(os.path.join(T, 'thumb2.py'), 'w', encoding='utf-8').write(chr(10).join(code))
for name, w, h in [('09_架构与资产沉淀_信息图_9x16.html', 600, 1067), ('09_架构与资产沉淀_信息图_16x9.html', 1200, 675)]:
    src = os.path.join(D, name)
    dst = os.path.join(T, 'th_' + name.replace('.html', '.png'))
    code[4] = "h = %d" % h
    open(os.path.join(T, 'thumb2.py'), 'w', encoding='utf-8').write(chr(10).join(code))
    r = subprocess.run([PYV, os.path.join(T, 'thumb2.py'), src, dst, str(w)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '').strip(), (r.stderr or '')[-300:])
