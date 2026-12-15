# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
KB = r"D:\B166ER-openclaw\workspace\kb_wave_platform"
for rel in ["01_行业与市场\\2026-12-13_行业与市场知识底稿_v1.0.md",
            "06_平台与双边市场\\2026-12-13_平台与双边市场知识底稿_v1.0.md"]:
    p = os.path.join(KB, rel)
    t = io.open(p, encoding="utf-8").read()
    lines = t.split("\n")
    print("="*70)
    print(rel, len(t), "chars")
    # 打印"结论先行"区块
    s = t.find("结论先行")
    print(t[s:s+1400] if s >= 0 else "\n".join(lines[:30]))
