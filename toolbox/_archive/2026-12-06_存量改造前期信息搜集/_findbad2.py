# -*- coding: utf-8 -*-
import sys, glob, os
targets = []
for base in ["D:/B166ER-openclaw/workspace/anyi-ops-kb", "D:/B166ER-openclaw/workspace/memory",
             "C:/Users/ericz/Desktop/产业发展部/项目/存量改造前期信息搜集"]:
    for dp, dn, fn in os.walk(base):
        for f in fn:
            if f.lower().endswith((".md", ".txt")):
                targets.append(os.path.join(dp, f))
bad = []
for p in targets:
    try:
        t = open(p, "rb").read().decode("utf-8")
    except UnicodeDecodeError:
        bad.append((p, "解码失败")); continue
    n = t.count("�")
    if n:
        bad.append((p, "ufffd=%d" % n))
print("本次相关目录内受损文件:", len(bad))
for p, why in bad:
    print("  ", p, why)