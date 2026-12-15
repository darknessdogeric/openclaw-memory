# -*- coding: utf-8 -*-
"""扫描对外件里与「平台开放」口径相关的表述，供口径统一时一次性改到位"""
import sys, io, os, glob, re
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
KEYS = ['平台开放', '开放接入', '接入国内', '国内文化内容创作团队', '供给侧接入', '规模', '三年', '36 个月', '20 家', '平台化']
files = [p for p in glob.glob(os.path.join(D, '*.md'))
         if os.path.basename(p).startswith(('00_给李博士', '01_供给侧', '01b_', '02_', '04_'))]
for p in sorted(files):
    t = io.open(p, encoding='utf-8').read()
    hits = []
    for i, ln in enumerate(t.split('\n'), 1):
        if any(k in ln for k in KEYS):
            hits.append((i, ln.strip()))
    if hits:
        print('=' * 90)
        print(os.path.basename(p), '->', len(hits), 'lines')
        for i, ln in hits[:14]:
            print('  L%-4d %s' % (i, ln[:150]))
