# -*- coding: utf-8 -*-
"""① 归档 toolbox 残留脚本 ② 定位截图那段文字的源文档（docx 全文搜 3059/2171/8500）"""
import io, os, sys, re, glob, zipfile, shutil
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
DESK = r'C:\Users\ericz\Desktop'

# ---------- ① 归档残留脚本 ----------
ARC = os.path.join(WS, 'toolbox', '_archive', '2026-11-24_安逸每房收益测算')
os.makedirs(ARC, exist_ok=True)
moved = []
for f in ('_anyi_landing.py', '_fix_fffd.py'):
    p = os.path.join(WS, 'toolbox', f)
    if os.path.exists(p):
        shutil.move(p, ARC)
        moved.append(f)
print('归档 toolbox 残留脚本: %s' % (', '.join(moved) if moved else '无'))

# ---------- ② 搜源文档 ----------
def docx_text(p):
    try:
        with zipfile.ZipFile(p) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
    except Exception:
        return ''
    xml = re.sub(r'</w:p>', '\n', xml)
    txt = re.sub(r'<[^>]+>', '', xml)
    return txt.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>')

NEED = ['3059', '2171']
roots = [os.path.join(DESK, '产业发展部'), DESK, os.path.join(WS, 'anyi-ops-kb'),
         os.path.join(WS, 'output'), os.path.join(WS, 'obsidian-vault')]
found = []
scanned = 0
for root in roots:
    if not os.path.isdir(root):
        continue
    for dp, dn, fn in os.walk(root):
        for f in fn:
            if not f.lower().endswith('.docx'):
                continue
            if f.startswith('~$'):
                continue
            p = os.path.join(dp, f)
            scanned += 1
            t = docx_text(p)
            if not t:
                continue
            if all(k in t for k in NEED):
                found.append((p, t))
print('')
print('扫描 docx %d 个，命中 %d 个' % (scanned, len(found)))
for p, t in found:
    print('')
    print('=' * 92)
    print('FILE: ' + p)
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if any(k in s for k in ('3059', '2171', '8500', '7600', '4987', '5000')):
            print('   L%-4d %s' % (i, s[:260]))
