# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
p = os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.4_2026-12-14.md')
lines = io.open(p, encoding='utf-8').read().split('\n')
PAT = ['三方', '合资体', '25/40/35', '40%', '35%', '25%', '股权', '股比', '2:3:5']
out = []
for i, ln in enumerate(lines, 1):
    if any(k in ln for k in PAT):
        out.append('L%-4d %s' % (i, ln.strip()[:200]))
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\v24_residual.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('residual', len(out))
