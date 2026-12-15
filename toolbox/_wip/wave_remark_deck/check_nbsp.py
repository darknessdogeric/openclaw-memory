# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
NB = "\u00a0"
for f in sorted(os.listdir(D)):
    if not f.endswith(".md"):
        continue
    t = io.open(os.path.join(D, f), encoding="utf-8").read()
    n = t.count(NB)
    if n:
        print("%-62s NBSP=%d" % (f[:62], n))
        idx = 0
        shown = 0
        while shown < 3:
            i = t.find(NB, idx)
            if i < 0:
                break
            print("    ...", t[max(0, i-26):i].replace("\n", " "), "【NBSP】", t[i+1:i+14].replace("\n", " "), "...")
            idx = i + 1
            shown += 1
