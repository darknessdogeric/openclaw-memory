# -*- coding: utf-8 -*-
"""生成缩略图（省 token 的目视校验用）"""
import os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
script = [
"from PIL import Image",
"import sys",
"src, dst, w = sys.argv[1], sys.argv[2], int(sys.argv[3])",
"im = Image.open(src)",
"h = int(im.height * w / im.width)",
"im.resize((w, h)).save(dst)",
"print(dst, w, h)",
]
open(os.path.join(T, 'thumb.py'), 'w', encoding='utf-8').write(chr(10).join(script))
for name, w in [('09_架构与资产沉淀_信息图_9x16.png', 620), ('09_架构与资产沉淀_信息图_16x9.png', 1100)]:
    src = os.path.join(D, name)
    dst = os.path.join(T, 'th_' + name)
    r = subprocess.run([PYV, os.path.join(T, 'thumb.py'), src, dst, str(w)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '').strip(), (r.stderr or '')[-200:])
