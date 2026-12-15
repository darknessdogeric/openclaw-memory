# -*- coding: utf-8 -*-
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
dx = [p for p in glob.glob(os.path.join(D, '*.docx')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
tmp = tempfile.mkdtemp(prefix='chk_')
shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'plan.docx')])
shutil.rmtree(tmp, ignore_errors=True)
