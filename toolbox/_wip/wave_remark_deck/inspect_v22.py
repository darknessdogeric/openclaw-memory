# -*- coding: utf-8 -*-
import sys, io, os, glob, re
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
src = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.2' in os.path.basename(p)][0]
t = io.open(src, encoding='utf-8').read()
for ln in t.split('\n'):
    if ln.startswith('## ') or ln.startswith('### 14'):
        print('H:', ln[:80])
print('--- P0 rows sample ---')
for ln in t.split('\n'):
    if 'P0-1' in ln:
        print('P:', ln[:120])
