# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
out = []
for f in glob.glob(os.path.join(D, '*.html')):
    t = io.open(f, encoding='utf-8').read()
    for i, ln in enumerate(t.split('\n'), 1):
        if any(k in ln for k in ['40%', '三方', '里程碑', '合资', '股权']):
            out.append('%s L%-4d %s' % (os.path.basename(f), i, ln.strip()[:200]))
out.append('=== 06 委托说明 结构行')
p6 = glob.glob(os.path.join(D, '06_涉外法律意见委托说明*.md'))[0]
for i, ln in enumerate(io.open(p6, encoding='utf-8').read().split('\n'), 1):
    if any(k in ln for k in ['A1', 'A2', 'A3', 'B1', 'B2', 'C1', 'C2', '问题清单', 'A 组', 'B 组', 'C 组']):
        out.append('L%-4d %s' % (i, ln.strip()[:190]))
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\html_and_06.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok')
