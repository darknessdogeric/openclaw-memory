# -*- coding: utf-8 -*-
import os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
code = [
"import sys",
"from PIL import Image",
"src, dst, w = sys.argv[1], sys.argv[2], int(sys.argv[3])",
"im = Image.open(src)",
"h = int(im.height * w / im.width)",
"im.convert('RGB').resize((w, h)).save(dst)",
"print('ok', dst, w, h)",
]
open(os.path.join(T, 'thumb3.py'), 'w', encoding='utf-8').write(chr(10).join(code))
for name, w in [('09_架构与资产沉淀_信息图_9x16.png', 640), ('09_架构与资产沉淀_信息图_16x9.png', 1200)]:
    src = os.path.join(D, name)
    dst = os.path.join(T, 'th_' + name)
    r = subprocess.run([PY, os.path.join(T, 'thumb3.py'), src, dst, str(w)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '').strip(), (r.stderr or '')[-200:])
