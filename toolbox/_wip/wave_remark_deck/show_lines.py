# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
out = []
for pat in ['01_供给侧接入规则与标准合同条款框架_v1.0*.md', '01b_Supply-Side_Access_Rules_English_v1.0*.md']:
    p = glob.glob(os.path.join(D, pat))[0]
    lines = io.open(p, encoding='utf-8').read().split('\n')
    out.append('=== ' + os.path.basename(p))
    for i, ln in enumerate(lines[:14], 1):
        out.append('L%-3d %s' % (i, ln[:220]))
    for i, ln in enumerate(lines, 1):
        if '多语言' in ln or '多鈥?璇' in ln:
            out.append('ML L%-3d %s' % (i, ln[:200]))
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\lines.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('written')
