# -*- coding: utf-8 -*-
"""精确定位计划书里的「三方共建/股比」类表述，写文件供逐条改写"""
import sys, io, os, glob, re
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
plan = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.md'))[0]
lines = io.open(plan, encoding='utf-8').read().split('\n')
PAT = ['40%', '35%', '25%', '三方共建', '三方合资', '三方共同', '三方主体', '合资主体', '股比',
       '股权比例', '三方', '合资', '三方合资体', '三方战略']
out = []
for i, ln in enumerate(lines, 1):
    if any(k in ln for k in PAT):
        out.append('L%-4d %s' % (i, ln.strip()[:240]))
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\plan_stake_hits.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('hits', len(out))
