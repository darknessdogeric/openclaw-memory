# -*- coding: utf-8 -*-
"""① 06 改名 v1.1 ② 生成 08 给李源与美方的确认清单"""
import sys, io, os, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\\Users\\ericz\\Desktop\\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\\Users\\ericz\\python-sdk\\python3.13.2\\python.exe'
old = os.path.join(D, '06_涉外法律意见委托说明_CFIUS与OIR_v1.0_2026-12-14.md')
new = os.path.join(D, '06_涉外法律意见委托说明_CFIUS与OIR_v1.1_2026-12-14.md')
if os.path.exists(old) and not os.path.exists(new):
    io.open(old, encoding='utf-8').read()
    os.replace(old, new)
    odx = old[:-3] + '.docx'
    ndx = new[:-3] + '.docx'
    if os.path.exists(odx):
        os.replace(odx, ndx)
    print('renamed 06 -> v1.1')
else:
    print('rename skipped', os.path.exists(old), os.path.exists(new))
