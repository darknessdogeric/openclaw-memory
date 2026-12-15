# -*- coding: utf-8 -*-
"""v2.3 终检 + v2.2 归档 + 速览同步"""
import sys, os, io, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
ARC = os.path.join(D, '版本归档')

# 1) 终检
dx = [p for p in glob.glob(os.path.join(D, '*.docx')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
tmp = tempfile.mkdtemp(prefix='fin_')
shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'plan.docx')])
shutil.rmtree(tmp, ignore_errors=True)

# 2) v2.2 归档
moved = []
for p in glob.glob(os.path.join(D, '*v2.2*')):
    dst = os.path.join(ARC, os.path.basename(p))
    shutil.move(p, dst)
    moved.append(os.path.basename(p))
print('archived:', moved)

# 3) 速览同步到 v2.3（口径：服务层优先、不讲平台开放）
sp = [p for p in glob.glob(os.path.join(D, '00_合作速览*v2.2*.md'))]
if sp:
    t = io.open(sp[0], encoding='utf-8').read()
    t = t.replace('## 结论先行', '## 结论先行（v2.3 口径）')
    t = t.replace('**这个问题需要澄清**', '')
    add = ('\n\n> **v2.3 口径（2026-12-14）**：主线为「**服务层打底、平台为期权**」。'
           '平台成立概率自评 15–20%、服务层 45%；**对外只讲服务层能力，不讲「平台开放」**；'
           '结构性约束见计划书第十八章（牌照与外资准入／地缘审查 CFIUS-OIR／产业链利润在两端）。\n')
    t = t.replace('\n---\n\n**编制**：ERIC & B166ER', add + '\n---\n\n**编制**：ERIC & B166ER')
    out = sp[0].replace('v2.2', 'v2.3').replace('2026-12-13', '2026-12-14')
    io.open(out, 'w', encoding='utf-8').write(t)
    print('speed read ->', os.path.basename(out))
