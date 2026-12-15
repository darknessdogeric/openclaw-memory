# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.html')
t = io.open(p, encoding='utf-8').read()
PAIRS = [
 ('top:124px; width:580px; height:224px;', 'top:124px; width:580px; height:238px;'),
 ('top:372px; width:580px; height:250px;', 'top:388px; width:580px; height:264px;'),
 ('top:646px; width:580px; height:200px;', 'top:678px; width:580px; height:206px;'),
]
for a, b in PAIRS:
    print('replaced', t.count(a), a[:30])
    t = t.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(t)
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), p, PNG, '--w', '1920', '--h', '1080', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-900:])
