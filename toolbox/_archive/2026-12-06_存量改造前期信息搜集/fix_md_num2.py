# -*- coding: utf-8 -*-
import sys
from pathlib import Path
p = Path(sys.argv[1])
txt = p.read_bytes().decode("utf-8-sig")
pairs = [
 ("1. 统一口径。同类信息", "（一）统一口径。同类信息"),
 ("2. 业态适配。通用项", "（二）业态适配。通用项"),
 ("3. 属地填报。酒店方", "（三）属地填报。酒店方"),
 ("4. 一次成库。资料按", "（四）一次成库。资料按"),
 ("## 附件", "## 附件说明"),
]
cnt = 0
for a,b in pairs:
    if a in txt:
        cnt += txt.count(a); txt = txt.replace(a,b)
p.write_text(txt, encoding="utf-8")
print("替换:", cnt)