# -*- coding: utf-8 -*-
import os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
for name, w, h in [('09B_架构与资产沉淀_信息图_对外版_9x16.html', '1080', '1920'), ('09B_架构与资产沉淀_信息图_对外版_16x9.html', '1920', '1080')]:
    HTML = os.path.join(D, name)
    PNG = HTML[:-5] + '.png'
    res = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), HTML, PNG, '--w', w, '--h', h, '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((res.stdout or '')[-700:])
