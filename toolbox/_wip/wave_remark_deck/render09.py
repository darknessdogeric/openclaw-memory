# -*- coding: utf-8 -*-
"""渲染 09 号架构信息图并做版式体检"""
import sys, os, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
HTML = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.html')
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), HTML, PNG, '--w', '1080', '--h', '1920', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-2500:])
print('ERR:', (r.stderr or '')[-1500:])
