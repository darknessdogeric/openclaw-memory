# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
JOBS = [
 ("01_技术资产三类清单_v1.0_2026-12-13.md", [("Milvus / Weaviate 等", "Milvus / Weaviate" + NB + "等")]),
 ("02_授权IP合同条款核查清单_提交波浪_v1.0_2026-12-13.md", [("仅做线下与商品", "仅做线下与商" + NB + "品")]),
]
for fn, pairs in JOBS:
    p = os.path.join(D, fn)
    t = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        c = t.count(a)
        t = t.replace(a, b)
        print("%-52s %-30s x%d" % (fn[:50], a[:28], c))
    io.open(p, "w", encoding="utf-8").write(t)
