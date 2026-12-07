# -*- coding: utf-8 -*-
import sys
from pathlib import Path
p = Path(sys.argv[1])
txt = p.read_bytes().decode("utf-8-sig")
txt = txt.replace("1. 酒店存量改造前期信息搜集表（Excel，可直接下发填报）",
                  "附件一　酒店存量改造前期信息搜集表（Excel，可直接下发填报）")
txt = txt.replace("2. 致各酒店的通知（建议稿）",
                  "附件二　致各酒店的通知（建议稿）")
p.write_text(txt, encoding="utf-8")
print("ok")