# -*- coding: utf-8 -*-
import sys, pypdf
sys.stdout.reconfigure(encoding="utf-8")
f = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.1_演示版_2026-12-13.pdf"
r = pypdf.PdfReader(f)
print("pages", len(r.pages))
allt = []
for i, p in enumerate(r.pages, 1):
    t = (p.extract_text() or "").replace("\n", " ")
    allt.append(t)
    print("p%-3d chars %5d  %s" % (i, len(t), t[:58]))
joined = " ".join(allt)
for k in ["v2.1", "v1.1", "证据分级", "里程碑", "防火墙", "每被采纳秒成本", "核查"]:
    print(k, joined.count(k))
