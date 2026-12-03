# -*- coding: utf-8 -*-
"""修正：.top 左内边距 60 -> 90，让 brand 文字避开左上 B 圆标（圆标 x=80..152，brand 原 x=140）。"""
import io, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
D = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点",
             "2026国庆酒店行业全景_小红书9图")
OLD = ".top{padding:36px 150px 0 60px;"
NEW = ".top{padding:36px 60px 0 90px;"
n = 0
for f in sorted(os.listdir(D)):
    if not f.endswith(".html"):
        continue
    p = os.path.join(D, f)
    c = io.open(p, encoding="utf-8").read()
    if OLD not in c:
        continue
    io.open(p, "w", encoding="utf-8", newline="\n").write(c.replace(OLD, NEW))
    n += 1
print("patched:", n)