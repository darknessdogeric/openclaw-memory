# -*- coding: utf-8 -*-
"""Strip BOM from deliverable md files; report script-level damage. ASCII-only."""
import os
BOM = bytes([0xEF, 0xBB, 0xBF])
clean = [
 "D:/B166ER-openclaw/workspace/anyi-ops-kb/02_项目/存量改造前期信息搜集/00_存量改造前期信息搜集_文件索引.md",
 "D:/B166ER-openclaw/workspace/anyi-ops-kb/07_战略与改革/00_AI与数据中台_文件索引.md",
 "D:/B166ER-openclaw/workspace/anyi-ops-kb/07_战略与改革/2027年预算表_编制说明_2026-12-06.md",
 "C:/Users/ericz/Desktop/产业发展部/重要文件/2027年预算表_编制说明_2026-12-06.md",
 "C:/Users/ericz/Desktop/产业发展部/项目/存量改造前期信息搜集/00_存量改造前期信息搜集_文件索引.md",
]
for p in clean:
    if not os.path.exists(p):
        print("SKIP", p); continue
    raw = open(p, "rb").read()
    if raw.startswith(BOM):
        open(p, "wb").write(raw[len(BOM):])
        print("BOM stripped:", p.split("/")[-1])
    else:
        print("no BOM:", p.split("/")[-1])
print()
scripts = [
 "D:/B166ER-openclaw/workspace/toolbox/_c01scan.py",
 "D:/B166ER-openclaw/workspace/toolbox/_findbad.py",
 "D:/B166ER-openclaw/workspace/toolbox/_findbad2.py",
 "D:/B166ER-openclaw/workspace/toolbox/_fixbadchar.py",
]
for p in scripts:
    if not os.path.exists(p): continue
    t = open(p, "rb").read().decode("utf-8")
    n = t.count(chr(0xFFFD))
    print("%-22s ufffd=%d" % (p.split("/")[-1], n))