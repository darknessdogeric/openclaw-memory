# -*- coding: utf-8 -*-
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
md = glob.glob(os.path.join(D, '06_*.md'))[0]
dx = md[:-3] + '.docx'
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
tmp = tempfile.mkdtemp(prefix='qa06_')
shutil.copy(dx, os.path.join(tmp, 'memo.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'memo.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'memo.docx')])
shutil.rmtree(tmp, ignore_errors=True)
print('docx', os.path.getsize(dx))
