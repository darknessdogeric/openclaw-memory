# -*- coding: utf-8 -*-
import sys
from pathlib import Path
p = Path(sys.argv[1])
txt = p.read_bytes().decode("utf-8-sig")
txt = txt.replace("## 附件说明", "本方案附件如下：")
txt = txt.replace("**附件2 致各酒店的通知（建议稿）**", "附件2  致各酒店的通知（建议稿）")
p.write_text(txt, encoding="utf-8")
print("ok")