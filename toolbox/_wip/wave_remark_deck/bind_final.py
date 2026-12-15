# -*- coding: utf-8 -*-
"""收尾：修正绑定器（每行需尝试全部 tail 变体），修掉最后 4 处单字行"""
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
HITS = [
 ("付", "连续 3 批稳定交"),
 ("告", "商业频道、不开广"),
 ("万", "单场客流 5–10"),
 ("万", "丝/商单 >10"),
]

def bind(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    n = 0
    for ch, prev in HITS:
        tails = []
        for L in (prev, prev[-12:], prev[-9:], prev[-7:], prev[-6:], prev[-5:], prev[-4:], prev[-3:], prev[-2:]):
            if L and L not in tails:
                tails.append(L)
        for i, ln in enumerate(lines):
            hit_here = False
            for L in tails:
                start = 0
                while True:
                    pos = ln.find(L, start)
                    if pos < 0:
                        break
                    at = pos + len(L)
                    if at < len(ln) and ln[at] == ch and (at == 0 or ln[at-1] != NB):
                        ln = ln[:at] + NB + ln[at:]
                        n += 1
                        hit_here = True
                    start = at + 1
            lines[i] = ln
    io.open(path, "w", encoding="utf-8").write("\n".join(lines))
    return n

p = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
print("bound:", bind(p))
