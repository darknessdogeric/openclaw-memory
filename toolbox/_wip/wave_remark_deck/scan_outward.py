# -*- coding: utf-8 -*-
"""扫描对外件里的「三方/股比/出资方」表述"""
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PAT = ['三方', '股比', '40%', '35%', '25%', '合资', '股权比例', '投资方', '投资人', '出资']
out = []
for p in sorted(glob.glob(os.path.join(D, '*.md'))):
    bn = os.path.basename(p)
    if bn.startswith(('RemarkAI_波浪新文化_合资商业计划书_v2.4', '07_')):
        continue
    lines = io.open(p, encoding='utf-8').read().split('\n')
    hits = [(i, ln.strip()) for i, ln in enumerate(lines, 1) if any(k in ln for k in PAT)]
    if hits:
        out.append('=== ' + bn + ' (' + str(len(hits)) + ')')
        for i, ln in hits[:20]:
            out.append('  L%-4d %s' % (i, ln[:180]))
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\outward_scan.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('files scanned')
