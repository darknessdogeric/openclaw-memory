# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md"
lines = io.open(P, encoding="utf-8").read().split("\n")
s = next(i for i, L in enumerate(lines) if "路线图与决策门" in L)
for i in range(s, min(s + 16, len(lines))):
    print(i, "|", lines[i][:170])
