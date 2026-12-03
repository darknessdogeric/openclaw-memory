# -*- coding: utf-8 -*-
"""修 9 图浅色页顶部条两处真实重叠：① B 圆标遮住 ERIC 的 E ② P 页码压住 meta 行。"""
import io, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
D = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点",
             "2026国庆酒店行业全景_小红书9图")

# ① .top 左内边距 60 -> 150（让出 bmark-tl 宽度 132 + 间隙）
#    ② .pgnum 上移 top:36 -> 14（避开 .top 行；.meta 在 y=87，P03 原 y=56..104）
OLD_TOP = ".top{padding:36px 60px 0;"
NEW_TOP = ".top{padding:36px 150px 0 60px;"
OLD_PG = ".pgnum{position:absolute;top:36px;right:60px;"
NEW_PG = ".pgnum{position:absolute;top:14px;right:60px;"

changed = []
for f in sorted(os.listdir(D)):
    if not f.endswith(".html"):
        continue
    p = os.path.join(D, f)
    c = io.open(p, encoding="utf-8").read()
    if OLD_TOP not in c:
        continue
    n = c.replace(OLD_TOP, NEW_TOP).replace(OLD_PG, NEW_PG)
    io.open(p, "w", encoding="utf-8", newline="\n").write(n)
    changed.append(f)
print("patched:", len(changed))
for f in changed:
    print("  ", f)