# -*- coding: utf-8 -*-
"""v2.3：绑定三处被拆开的两字词 → 重新生成 docx → 复检"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
md = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
dx = md[:-3] + '.docx'
t = io.open(md, encoding='utf-8').read()
NB = '\u00a0'
pairs = [('变现资格', '变现资' + NB + '格'),
         ('远程算力新规', '远程算力新' + NB + '规'),
         ('自有内容品牌', '自有内容品' + NB + '牌')]
for a, b in pairs:
    n = t.count(a)
    t = t.replace(a, b)
    print('bind', a, '->', n)
io.open(md, 'w', encoding='utf-8').write(t)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
print('docx', os.path.getsize(dx))
tmp = tempfile.mkdtemp(prefix='qa23b_')
shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'plan.docx')])
shutil.rmtree(tmp, ignore_errors=True)
