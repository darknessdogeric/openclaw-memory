# -*- coding: utf-8 -*-
"""07 备忘生成 docx；并扫描计划书 v2.3 里需要更正的表述位置"""
import sys, os, io, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
memo = os.path.join(D, '07_项目真实结构与披露边界_内部备忘_v1.0_2026-12-14.md')
dx = memo[:-3] + '.docx'
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', memo, dx], stdout=subprocess.DEVNULL)
print('07 docx bytes', os.path.getsize(dx))

plan = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.md'))[0]
lines = io.open(plan, encoding='utf-8').read().split('\n')
KEYS = ['40%', '35%', '25%', '三方', '合资', '股权', '股比', '出资', '李源', 'Remark AI', '持股', '三方共建']
hits = []
for i, ln in enumerate(lines, 1):
    if any(k in ln for k in KEYS):
        hits.append((i, ln.strip()))
print('plan lines', len(lines), 'hits', len(hits))
for i, ln in hits:
    print('L%-4d %s' % (i, ln[:190]))
