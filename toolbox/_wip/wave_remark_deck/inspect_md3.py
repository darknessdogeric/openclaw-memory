# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md"
lines = io.open(P, encoding="utf-8").read().split("\n")
for i, L in enumerate(lines):
    if L.startswith("| 4 |") or L.startswith("| 5 |") or "现金需求" in L or "首期" in L:
        print(i, "|", L[:150])
