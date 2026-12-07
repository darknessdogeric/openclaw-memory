# -*- coding: utf-8 -*-
import sys, re
from pathlib import Path
p = Path(sys.argv[1])
raw = p.read_bytes()
txt = raw.decode("utf-8-sig")   # 去掉可能存在的 BOM
pairs = [
 ("1. **统一口径。**", "（一）**统一口径。**"),
 ("2. **业态适配。**", "（二）**业态适配。**"),
 ("3. **属地填报。**", "（三）**属地填报。**"),
 ("4. **一次成库。**", "（四）**一次成库。**"),
 ("1. **数值口径四要素。**", "（一）**数值口径四要素。**"),
 ("2. **计量单位。**", "（二）**计量单位。**"),
 ("3. **统计周期。**", "（三）**统计周期。**"),
 ("4. **不留空。**", "（四）**不留空。**"),
 ("5. **图纸要求。**", "（五）**图纸要求。**"),
 ("1. 不得改动信息搜集表", "（一）不得改动信息搜集表"),
 ("2. 不得以估算、推算数据", "（二）不得以估算、推算数据"),
 ("3. 同一数据在不同信息组", "（三）同一数据在不同信息组"),
 ("4. 未提供的信息项不得视为", "（四）未提供的信息项不得视为"),
]
cnt = 0
for a,b in pairs:
    if a in txt:
        cnt += txt.count(a)
        txt = txt.replace(a,b)
p.write_text(txt, encoding="utf-8")
print("替换:", cnt)
assert "锘" not in txt, "仍有BOM残留"
for a,_ in pairs:
    assert a not in txt, "未替换: "+a
print("校验 PASS")