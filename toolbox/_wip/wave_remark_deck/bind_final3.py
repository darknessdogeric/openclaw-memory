# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
p = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
t = io.open(p, encoding="utf-8").read()
pairs = [
 ("不投广告", "不投广" + NB + "告"),
 ("单场客" + NB + "流 5–10 万", "单场客流 5–10" + NB + "万"),
]
for a, b in pairs:
    c = t.count(a)
    t = t.replace(a, b)
    print("%-46s x%d" % (a.replace(NB, "<NB>")[:44], c))
io.open(p, "w", encoding="utf-8").write(t)
print("NBSP total:", t.count(NB))
