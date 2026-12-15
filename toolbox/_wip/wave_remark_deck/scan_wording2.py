# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
files = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith(('00_给李博士','01_供给侧','01b_','02_','04_'))]
for p in sorted(files):
    t = io.open(p, encoding='utf-8').read()
    hits = [(i, ln.strip()) for i, ln in enumerate(t.split('\n'), 1) if '开放' in ln or '对外' in ln or '平台' in ln and ('接入' in ln or '建设' in ln)]
    if hits:
        print('=== ' + os.path.basename(p) + ' (' + str(len(hits)) + ')')
        for i, ln in hits[:12]:
            print('  L%-4d %s' % (i, ln[:160]))
