# -*- coding: utf-8 -*-
"""中断后收口：确认英文版口径已拆段 + 复检两份规则文件孤字行"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
en = glob.glob(os.path.join(D, '01b_Supply-Side_Access_Rules_English_v1.0*.md'))[0]
e = io.open(en, encoding='utf-8').read()
print('EN note split:', ('\n>\n' in e) and ('Externally we describe the service layer, not platform opening' in e))
for md in [glob.glob(os.path.join(D, '01_供给侧接入规则与标准合同条款框架_v1.0*.md'))[0], en]:
    dx = md[:-3] + '.docx'
    tmp = tempfile.mkdtemp(prefix='qa_fin_')
    shutil.copy(dx, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    r = subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'd.docx')], capture_output=True, text=True, encoding='utf-8')
    shutil.rmtree(tmp, ignore_errors=True)
    print(os.path.basename(dx), '->', (r.stdout or '').strip().replace(chr(10), ' | ')[:170])
