# -*- coding: utf-8 -*-
"""快速复检：两份规则文件 + 写文件输出（不依赖 bridge 缓冲）"""
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck')
from scan_all_final import scan_doc, PY  # 复用修正后的扫描器
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
out = []
for pat in ['01_供给侧接入规则与标准合同条款框架_v1.0*.docx', '01b_Supply-Side_Access_Rules_English_v1.0*.docx']:
    f = glob.glob(os.path.join(D, pat))[0]
    tmp = tempfile.mkdtemp(prefix='q_')
    shutil.copy(f, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    res = scan_doc(os.path.join(tmp, 'd.docx'))
    shutil.rmtree(tmp, ignore_errors=True)
    if res:
        pages, singles = res
        line = '%s -> pages=%d 真孤字行=%d %s' % (os.path.basename(f), pages, len(singles), [s[1] for s in singles[:5]])
    else:
        line = os.path.basename(f) + ' -> RENDER FAIL'
    out.append(line)
    print(line)
open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\rules_qa.txt', 'w', encoding='utf-8').write('\n'.join(out))
