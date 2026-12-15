# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
p = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
lines = io.open(p, encoding="utf-8").read().split("\n")
out = []
for i, L in enumerate(lines):
    if "5–10" in L or "不投广" in L or "不开广" in L:
        out.append("%d :: %s" % (i + 1, L[:150].replace(NB, "<NB>")))
open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\md_lines.txt", "w", encoding="utf-8").write("\n".join(out))
print("lines written", len(out))
