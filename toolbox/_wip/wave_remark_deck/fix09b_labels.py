# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
FILES = [('09B_架构与资产沉淀_信息图_对外版_9x16.html', '1080', '1920'),
         ('09B_架构与资产沉淀_信息图_对外版_16x9.html', '1920', '1080')]
for name, w, h in FILES:
    p = os.path.join(D, name)
    t = io.open(p, encoding='utf-8').read()
    t = t.replace('<div style="width:65%;">投资方 60–70%</div>', '<div style="width:65%;padding-right:8px;">投资方 60–70%</div>')
    t = t.replace('<div style="width:22%;">团队池 20–25%</div>', '<div style="width:22%;padding-right:8px;">团队池 20–25%</div>')
    t = t.replace('<div style="width:13%;">合作方 10–15%</div>', '<div style="width:13%;">合作方 10–15%</div>')
    t = t.replace('font-size:16px;color:#C9D8EC;white-space:nowrap;', 'font-size:15px;color:#C9D8EC;white-space:nowrap;')
    io.open(p, 'w', encoding='utf-8').write(t)
    PNG = p[:-5] + '.png'
    res = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), p, PNG, '--w', w, '--h', h, '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((res.stdout or '')[-420:])
res = subprocess.run([PY, os.path.join(T, 'build09b.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print((res.stdout or '').strip()[-200:])
