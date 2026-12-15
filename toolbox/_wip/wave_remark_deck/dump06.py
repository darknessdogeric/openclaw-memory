# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
p = glob.glob(os.path.join(D, '06_涉外法律意见委托说明*.md'))[0]
lines = io.open(p, encoding='utf-8').read().split('\n')
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\doc06.txt', 'w', encoding='utf-8').write('\n'.join('L%-3d %s' % (i, l) for i, l in enumerate(lines, 1)))
print('lines', len(lines))
