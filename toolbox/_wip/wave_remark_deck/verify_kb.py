# -*- coding: utf-8 -*-
import sys, os, io, glob
sys.stdout.reconfigure(encoding="utf-8")
KB = r"D:\B166ER-openclaw\workspace\kb_wave_platform"
rows = []
for p in sorted(glob.glob(os.path.join(KB, "*", "*.md"))):
    t = io.open(p, encoding="utf-8").read()
    rel = p.replace(KB + "\\", "")
    rows.append((rel, len(t), t.count("as-of"), t.count("数据新鲜度"), t.count("http"), "结论先行" in t or "核心结论" in t))
print("%-56s %7s %6s %5s %5s %s" % ("file", "chars", "as-of", "登记", "urls", "结论?"))
for r in rows:
    print("%-56s %7d %6d %5d %5d %s" % r)
print("TOTAL chars", sum(r[1] for r in rows))
