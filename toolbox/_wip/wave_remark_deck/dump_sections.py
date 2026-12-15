# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
plan = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.md'))[0]
lines = io.open(plan, encoding='utf-8').read().split('\n')
def sec(a, b):
    return ['L%-4d %s' % (i, lines[i-1][:230]) for i in range(a, min(b, len(lines))+1)]
out = []
out.append('### HEAD 1-60'); out += sec(1, 60)
out.append('')
out.append('### CH6 175-285'); out += sec(175, 285)
out.append('')
out.append('### CH18-19 640-720'); out += sec(640, 720)
out.append('')
out.append('### TOC/HEADINGS'); out += [('L%-4d %s' % (i, ln)) for i, ln in enumerate(lines, 1) if ln.startswith('#')]
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\plan_sections.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok', len(lines))
