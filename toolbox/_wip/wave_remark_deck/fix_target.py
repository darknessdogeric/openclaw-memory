# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
# 1) 清理上次误产的文件
bad = glob.glob(os.path.join(D, '00_合作速览*v2.3*.md')) + glob.glob(os.path.join(D, '00_合作速览*v2.3*.docx'))
for b in bad:
    os.remove(b); print('removed accidental', os.path.basename(b))
# 2) 正确定位计划书 v2.2
cands = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.2' in os.path.basename(p)]
assert len(cands) == 1, cands
src = cands[0]
print('src', os.path.basename(src))
