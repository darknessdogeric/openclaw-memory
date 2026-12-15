# -*- coding: utf-8 -*-
"""对外口径统一（v2.3）：接入规则中英版 + 9 问，加「服务层优先、平台为期权」的范围说明"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
NB = '\u00a0'
log = []

def edit_md(name, pairs):
    p = glob.glob(os.path.join(D, name))[0]
    t = io.open(p, encoding='utf-8').read()
    for a, b in pairs:
        n = t.count(a)
        t = t.replace(a, b)
        log.append('%s :: %s x%d' % (name[:28], a[:22], n))
    io.open(p, 'w', encoding='utf-8').write(t)
    return p

cn = edit_md('01_供给侧接入规则与标准合同条款框架_v1.0*.md', [
    ('> **这份文件的作用**：平台开放前，先把',
     '> **v2.3 口径（2026-12-14）**：本规则文件现阶段仅用于**试点的服务与结算安排**，平台化开放尚未启动（见商业计划书 v2.3 第十八章）；对外只讲服务层能力，不讲「平台开放」。\n>\n> **这份文件的作用**：平台化开放前（服务层跑通、证据门通过后），先把'),
])
en = edit_md('01b_Supply-Side_Access_Rules_English*.md', [
    ('> **What this document is for**: before the platform opens, settle who comes in',
     '> **v2.3 scope (2026-12-14)**: this rule set currently governs the pilot service and settlement arrangements only. Platform opening has not been triggered (see Chapter 18 of Business Plan v2.3); externally we describe the service layer, not platform opening.\n>\n> **What this document is for**: before the platform opens (after the service layer proves out and the evidence gate clears), settle who comes in'),
])
q = edit_md('00_给李博士的9个问题*.md', [
    ('**发出方**：ERIC & B166ER',
     '**当前阶段口径（v2.3，2026-12-14）**：**不谈股权、不谈平台化**，以服务采购与里程碑验收推进；证据门与法务意见（见 06 号件委托说明）通过后，再谈股权。\n\n**发出方**：ERIC & B166ER'),
])

for md in (cn, en, q):
    dx = md[:-3] + '.docx'
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
    tmp = tempfile.mkdtemp(prefix='qa_out_')
    shutil.copy(dx, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    r = subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'd.docx')], capture_output=True, text=True, encoding='utf-8')
    shutil.rmtree(tmp, ignore_errors=True)
    print(os.path.basename(dx), '->', (r.stdout or '').strip().replace(chr(10), ' | ')[:160])
for x in log:
    print(' ', x)
