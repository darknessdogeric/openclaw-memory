# -*- coding: utf-8 -*-
"""绑定所有出现位置的断点词（修正版：同一 tail 可能出现在多行，需全部绑定）"""
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
HITS = [
 ("径", ["2026-10 / 2026-01 同上；媒体访谈口", "媒体访谈口"]),
 ("成", ["商品毛利 + 授权分", "授权分"]),
 ("容", ["为授权 IP 方产内", "方产内"]),
 ("创", ["主题策展与征集共", "征集共"]),
 ("品", ["盲盒、谷子、收藏", "谷子、收藏"]),
 ("产", ["为企业客户批量生", "批量生"]),
 ("告", ["商业频道、不开广", "不开广"]),
 ("比", ["第三方内容供给占", "供给占"]),
 ("流", ["线下场次与单场客", "单场客"]),
 ("方", ["防止自己降级为纯出资", "纯出资"]),
 ("证", ["成本模型的基石，须自", "须自"]),
 ("道", ["潮玩品牌与零售渠", "零售渠"]),
 ("任", ["To B 保险与赔偿责", "赔偿责"]),
 ("询", ["汇款延迟、税务问", "税务问"]),
 ("万", ["丝/商单 >10", "商单 >10"]),
 ("科", ["中新网/百度百", "百度百"]),
 ("经", ["投资界/新浪财", "新浪财"]),
 ("果", ["公开检索无结", "无结"]),
]

def patch(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    n = 0
    for ch, tails in HITS:
        for i, ln in enumerate(lines):
            if NB in ln and ln.count(ch) == 0:
                continue
            done = False
            for L in tails:
                if not L:
                    continue
                start = 0
                while True:
                    pos = ln.find(L, start)
                    if pos < 0:
                        break
                    at = pos + len(L)
                    if at < len(ln) and ln[at] == ch and (at == 0 or ln[at-1] != NB):
                        ln = ln[:at] + NB + ln[at:]
                        n += 1
                        done = True
                    start = at + 1
                if done:
                    break
            lines[i] = ln
    io.open(path, "w", encoding="utf-8").write("\n".join(lines))
    return n

for f in sys.argv[1:]:
    p = os.path.join(D, f)
    print("%-58s bound=%d" % (f[:58], patch(p)))
