# -*- coding: utf-8 -*-
import sys, io, os, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8')
DL = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
MD2DOCX = r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py'
NB = chr(160)
JOBS = [
 ('RemarkAI_波浪新文化_合资商业计划书_v2.4*.md', ['入股', '主体', '评估', '身份', '广告', '定稿', '新规', '书面化', '质疑']),
 ('07_项目真实结构*.md', ['评估', '不可逆', '使用']),
 ('01_技术资产三类清单*.md', ['混用', '权益']),
 ('01_供给侧接入规则与标准合同条款框架_v1.0*.md', ['授权', '权利', '权益']),
]
for pat, words in JOBS:
    f = glob.glob(os.path.join(DL, pat))[0]
    t = io.open(f, encoding='utf-8').read()
    n = 0
    for w in words:
        if w[0] + NB + w[1] in t:
            continue
        cnt = t.count(w)
        if cnt:
            t = t.replace(w, w[0] + NB + w[1])
            n += cnt
    io.open(f, 'w', encoding='utf-8').write(t)
    dx = f[:-3] + '.docx'
    subprocess.run([PY, MD2DOCX, f, dx], stdout=subprocess.DEVNULL)
    print(os.path.basename(f), 'binds', n, 'docx', os.path.getsize(dx))
