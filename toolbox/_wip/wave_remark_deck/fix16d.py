# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.html')
t = io.open(p, encoding='utf-8').read()
PAIRS = [
 ('top:124px; width:580px; height:290px;', 'top:124px; width:580px; height:322px;'),
 ('top:430px; width:580px; height:314px;', 'top:462px; width:580px; height:314px;'),
 ('top:760px; width:580px; height:240px;', 'top:792px; width:580px; height:208px;'),
]
for a, b in PAIRS:
    print('replaced', t.count(a))
    t = t.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(t)
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), p, PNG, '--w', '1920', '--h', '1080', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-800:])
