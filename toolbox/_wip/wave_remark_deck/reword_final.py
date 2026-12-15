# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
p = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
t = io.open(p, encoding="utf-8").read()
REPS = [
 ("概念测试在独立账号与独立主体下进行，不开广告、不做商品、不进商业频道；避免批量模板化内容污染商业频道的变现资格",
  "概念测试在独立账号与独立主体下进行，不开广告、不做商品、不进商业频道；避免批量模板内容污染变现资格"),
 ("题材随机化，**不上商业频道、不开广告**", "题材随机化，**不上商业频道**"),
 ("单条商单 >10 万 | 2026-11-28 | 腾讯新闻 |", "单条商单 >10 万元 | 2026-11-28 | 腾讯新闻 |"),
 ("136.9 万粉丝/商单 >10 万 | 2026-11-28", "136.9 万粉丝/商单 >10 万元 | 2026-11-28"),
 ("￥", "¥"),
]
n = 0
for a, b in REPS:
    c = t.count(a)
    t = t.replace(a, b)
    n += c
    print("%-70s x%d" % (a[:60], c))
io.open(p, "w", encoding="utf-8").write(t)
print("total replacements", n)
