# -*- coding: utf-8 -*-
"""核对规则类文件的当前状态（中断后检查）"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
for pat in ['01_供给侧接入规则与标准合同条款框架_v1.0*.md', '01b_Supply-Side_Access_Rules_English_v1.0*.md']:
    md = glob.glob(os.path.join(D, pat))[0]
    dx = md[:-3] + '.docx'
    t = io.open(md, encoding='utf-8').read()
    has2 = ('对外只讲服务层能力，不讲平台开放' in t) and ('\n>\n' in t)
    print(os.path.basename(md))
    print('   two-paragraph note:', has2, '| md bytes', os.path.getsize(md), '| docx exists', os.path.exists(dx), '| docx bytes', os.path.getsize(dx) if os.path.exists(dx) else 0)
    for i, ln in enumerate(t.split('\n')[:12], 1):
        if 'v2.3' in ln or '口径' in ln or 'scope' in ln:
            print('   L%-3d %s' % (i, ln[:170]))
