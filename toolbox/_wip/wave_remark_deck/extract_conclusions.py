# -*- coding: utf-8 -*-
import sys, io, os, re, glob
sys.stdout.reconfigure(encoding="utf-8")
KB = r"D:\B166ER-openclaw\workspace\kb_wave_platform"
targets = ["02_法律与合规", "03_财务与税务", "05_跨境与出海", "06_平台与双边市场", "07_AI与内容生产", "08_标杆案例", "09_风险与尽调"]
out = []
for d in targets:
    fs = glob.glob(os.path.join(KB, d, "*.md"))
    if not fs:
        continue
    t = io.open(fs[0], encoding="utf-8").read()
    m = re.search(r"^##\s*0\.?\s*[^\n]*", t, re.M)
    start = m.start() if m else 0
    seg = t[start:start+2600]
    out.append("=" * 80)
    out.append("### " + d)
    out.append(seg)
open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\kb_conclusions.txt", "w", encoding="utf-8").write("\n".join(out))
print("written", sum(len(x) for x in out))
