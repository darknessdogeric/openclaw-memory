# -*- coding: utf-8 -*-
import sys, io, re
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.1_2026-12-13.md"
lines = io.open(P, encoding="utf-8").read().split("\n")
for i, L in enumerate(lines):
    if L.startswith("#"):
        print(i, L[:70])
print("--- lines with 定位 or WAVE MOON（暂定名） ---")
for i, L in enumerate(lines):
    if "定位" in L or "WAVE MOON（暂定名）" in L:
        print(i, L[:100])
