# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.html')
t = io.open(p, encoding='utf-8').read()
PAIRS = [
 ('top:700px; width:478px; height:326px;', 'top:700px; width:478px; height:362px;'),
 ('top:1054px; width:984px; height:262px;', 'top:1088px; width:984px; height:266px;'),
 ('top:1344px; width:984px; height:300px;', 'top:1380px; width:984px; height:402px;'),
 ('.ft { left:48px; top:1846px;', '.ft { left:48px; top:1812px;'),
]
for a, b in PAIRS:
    n = t.count(a)
    t = t.replace(a, b)
    print('replaced', n, a[:40])
io.open(p, 'w', encoding='utf-8').write(t)
HTML = p
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), HTML, PNG, '--w', '1080', '--h', '1920', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-1800:])
print('ERR:', (r.stderr or '')[-800:])
