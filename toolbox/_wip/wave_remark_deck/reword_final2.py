# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
p = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
t = io.open(p, encoding="utf-8").read()
pairs = [
 ("不开广" + NB + "告", "不投广告"),
 ("单场客流 5–10" + NB + "万", "单场客流 5–10 万人次"),
 ("单场客流 5–10 万", "单场客流 5–10 万人次"),
]
for a, b in pairs:
    c = t.count(a)
    if c:
        t = t.replace(a, b)
        print("replaced %-40s x%d" % (a.replace(NB, "<NBSP>")[:40], c))
io.open(p, "w", encoding="utf-8").write(t)
print("done")
