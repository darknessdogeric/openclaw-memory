# -*- coding: utf-8 -*-
"""① 08 生成 docx；② 9问归档（已被 12 条清单取代）；③ 查信息图渲染脚本"""
import sys, io, os, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\\Users\\ericz\\Desktop\\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\\Users\\ericz\\python-sdk\\python3.13.2\\python.exe'
MD2DOCX = r'D:\\B166ER-openclaw\\workspace\\toolbox\\md2docx.py'
md8 = os.path.join(D, '08_给李源与美方的确认清单_12条_2026-12-14.md')
dx8 = md8[:-3] + '.docx'
subprocess.run([PY, MD2DOCX, md8, dx8], stdout=subprocess.DEVNULL)
print('08 docx', os.path.getsize(dx8) if os.path.exists(dx8) else 'FAIL')

arch = os.path.join(D, '版本归档', '_已被取代_9问版')
os.makedirs(arch, exist_ok=True)
for f in glob.glob(os.path.join(D, '00_给李博士的9个问题*')):
    tgt = os.path.join(arch, os.path.basename(f))
    if os.path.exists(tgt):
        os.remove(tgt)
    os.replace(f, tgt)
    print('archived ->', os.path.basename(tgt))

tools = os.listdir(r'D:\\B166ER-openclaw\\workspace\\toolbox\\_wip\\wave_remark_deck')
print('deck tools:', tools)
