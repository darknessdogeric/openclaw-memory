# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
plan = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.md'))[0]
lines = io.open(plan, encoding='utf-8').read().split('\n')
out = ['L%-4d %s' % (i, lines[i-1][:240]) for i in range(600, 652)]
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\plan_ch18.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok')
