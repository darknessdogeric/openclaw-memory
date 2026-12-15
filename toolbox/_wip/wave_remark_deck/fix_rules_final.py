# -*- coding: utf-8 -*-
"""规则文件口径注：压成单行短句（单行必无孤字），并把对外口径并入下一段开头"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'

cn = glob.glob(os.path.join(D, '01_供给侧接入规则与标准合同条款框架_v1.0*.md'))[0]
t = io.open(cn, encoding='utf-8').read()
old_block = ('> **v2.3 口径（2026-12-14）**：本规则文件现阶段仅用于**试点的服务与结算安排**，平台化开放尚未启动（见商业计划书 v2.3 第十八章）。\n>\n'
             '> 对外只讲服务层能力，不讲平台开放\n')
new_block = '> **v2.3 口径**：本规则仅用于试点的服务与结算安排，平台化开放尚未启动。\n'
assert old_block in t, 'cn block not found'
t = t.replace(old_block, new_block)
t = t.replace('> **这份文件的作用**：', '> **对外只讲服务层能力，不讲平台开放。**\n>\n> **这份文件的作用**：')
io.open(cn, 'w', encoding='utf-8').write(t)

en = glob.glob(os.path.join(D, '01b_Supply-Side_Access_Rules_English_v1.0*.md'))[0]
e = io.open(en, encoding='utf-8').read()
old_en = ('> **v2.3 scope (2026-12-14)**. This rule set currently governs the pilot service and settlement arrangements only; platform opening has not been triggered (see Business Plan v2.3, Ch. 18).\n>\n'
          '> Externally we describe the service layer, not platform opening\n')
new_en = '> **v2.3 scope**: pilot service and settlement only; platform opening not triggered.\n'
assert old_en in e, 'en block not found'
e = e.replace(old_en, new_en)
e = e.replace('> **Why this document exists.**', '> Externally we describe the service layer, not platform opening.\n>\n> **Why this document exists.**')
io.open(en, 'w', encoding='utf-8').write(e)

for md in (cn, en):
    dx = md[:-3] + '.docx'
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
    tmp = tempfile.mkdtemp(prefix='qa_x_')
    shutil.copy(dx, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    r = subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'd.docx')], capture_output=True, text=True, encoding='utf-8')
    shutil.rmtree(tmp, ignore_errors=True)
    print(os.path.basename(dx), '->', (r.stdout or '').strip().replace(chr(10), ' | ')[:200])
