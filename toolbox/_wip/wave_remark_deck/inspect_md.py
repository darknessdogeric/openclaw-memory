# -*- coding: utf-8 -*-
import sys, io
sys.stdout.reconfigure(encoding="utf-8")
P = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.1_2026-12-13.md"
t = io.open(P, encoding="utf-8").read()
print("CRLF:", t.count("\r\n"), "LF:", t.count("\n"))
i = t.find("3.1 定位陈述")
print("---- 3.1 region ----")
print(repr(t[i-10:i+320]))
j = t.find("结论先行")
print("---- exec summary region ----")
print(repr(t[j-6:j+300]))
