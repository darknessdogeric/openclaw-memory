# -*- coding: utf-8 -*-
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
md = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
dx = md[:-3] + '.docx'
t = io.open(md, encoding='utf-8').read()
NB = '\u00a0'
t2 = t.replace('变现资' + NB + '格', '可变现性')
print('reword count', t.count('变现资' + NB + '格'))
io.open(md, 'w', encoding='utf-8').write(t2)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
tmp = tempfile.mkdtemp(prefix='qa23c_')
shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'plan.docx')])
shutil.rmtree(tmp, ignore_errors=True)
print('docx', os.path.getsize(dx))
