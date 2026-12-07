# -*- coding: utf-8 -*-
"""修复 U+FFFD 坏字符：把"标准??存量改造"还原为"标准化存量改造"；仅动本次新增的两个文件"""
import sys
from pathlib import Path
BAD = "��"
GOOD = "化"   # 化
targets = [
    Path("D:/B166ER-openclaw/workspace/anyi-ops-kb/02_项目/存量改造前期信息搜集/00_存量改造前期信息搜集_文件索引.md"),
    Path("C:/Users/ericz/Desktop/产业发展部/项目/存量改造前期信息搜集/00_存量改造前期信息搜集_文件索引.md"),
]
for p in targets:
    if not p.exists():
        print("SKIP(不存在):", p); continue
    raw = p.read_bytes()
    t = raw.decode("utf-8")
    n = t.count(BAD)
    if n == 0:
        print("OK 无需修:", p.name); continue
    t2 = t.replace(BAD, GOOD)
    left = t2.count("�")
    p.write_bytes(t2.encode("utf-8"))
    # 复核
    chk = p.read_bytes().decode("utf-8")
    print("FIXED %s  替换%d处  残留ufffd=%d" % (p.name, n, chk.count("�")))
    assert left == 0