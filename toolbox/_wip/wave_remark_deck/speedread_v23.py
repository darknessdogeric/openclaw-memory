# -*- coding: utf-8 -*-
"""v2.3 收口：速览同步 v2.3 口径 + 一页纸补口径 + 生成 docx"""
import sys, io, os, glob, shutil, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
ARC = os.path.join(D, '版本归档')

note = ('\n\n> **v2.3 口径（2026-12-14）**：主线为「**服务层打底、平台为期权**」。'
        '平台成立概率自评 15–20%、服务层 45%；**对外只讲服务层能力，不讲「平台开放」**。'
        '三条结构性约束（牌照与外资准入／地缘审查 CFIUS-OIR／产业链利润在两端）'
        '与路径 A/B/C 对照，见商业计划书 v2.3 第十八章。\n')

# 1) 速览 v2.3
src = glob.glob(os.path.join(ARC, '00_合作速览*v2.2*.md'))[0]
t = io.open(src, encoding='utf-8').read()
t = t.replace('**成文 2026-12-13**', '**成文 2026-12-14**')
t = t.replace('## 结论先行', '## 结论先行（v2.3 口径）')
t = t.replace('\n---\n\n**编制**：ERIC & B166ER', note + '\n---\n\n**编制**：ERIC & B166ER')
out = os.path.join(D, '00_合作速览_RemarkAI与波浪新文化_v2.3_2026-12-14.md')
io.open(out, 'w', encoding='utf-8').write(t)
print('speed read written', os.path.basename(out))

# 2) 一页纸补口径
op = glob.glob(os.path.join(D, '04_知识库总览一页纸*.md'))[0]
o = io.open(op, encoding='utf-8').read()
if 'v2.3 口径' not in o:
    o = o.replace('**一句话结论**', '**v2.3 口径（2026-12-14）**：主线为「服务层打底、平台为期权」——对外只讲服务层能力，不讲「平台开放」。\n\n**一句话结论**')
    io.open(op, 'w', encoding='utf-8').write(o)
    print('overview updated')

# 3) 生成 docx + 排版属性
for md in [out, op]:
    dx = md[:-3] + '.docx'
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
    print('docx', os.path.basename(dx), os.path.getsize(dx))
