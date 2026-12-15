# -*- coding: utf-8 -*-
import sys, os, io, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
md = glob.glob(os.path.join(D, '06_*.md'))[0]
dx = md[:-3] + '.docx'
t = io.open(md, encoding='utf-8').read()
NB = '\u00a0'
for a in ['前提条件', '测算口径']:
    t = t.replace(a, a[0] + NB + a[1:])
io.open(md, 'w', encoding='utf-8').write(t)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
tmp = tempfile.mkdtemp(prefix='qa06b_')
shutil.copy(dx, os.path.join(tmp, 'memo.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'memo.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'memo.docx')])
shutil.rmtree(tmp, ignore_errors=True)
print('docx', os.path.getsize(dx))
