# -*- coding: utf-8 -*-
import os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
r = subprocess.run([PY, os.path.join(T, 'build09.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '').strip()[:120])
r = subprocess.run([PY, os.path.join(T, 'thumb3.py'), os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png'), os.path.join(T, 'th_16x9.png'), '1200'], capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '').strip())
for f in sorted(os.listdir(D)):
    if f.startswith('09_'):
        print(' ', f, os.path.getsize(os.path.join(D, f)))
