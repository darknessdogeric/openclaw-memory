import sys
from docx import Document
from docx.oxml.ns import qn
d = Document(sys.argv[1])
import re
CH = re.compile(r"^[一二三四五六七八九十]+、|^（[一二三四五六七八九十]+）|^附件d")
bad = []
n = 0
for p in d.paragraphs:
    t = p.text.strip()
    if not t: continue
    n += 1
    r = p.runs[0] if p.runs else None
    if r is None: continue
    rpr = r._element.find(qn("w:rPr"))
    ea = None
    if rpr is not None:
        rf = rpr.find(qn("w:rFonts"))
        if rf is not None: ea = rf.get(qn("w:eastAsia"))
    sz = r.font.size.pt if r.font.size else None
    is_head = bool(CH.match(t))
    if ea == "楷体" and not is_head:
        bad.append(("楷体误用(正文)", t[:44]))
    if not is_head and ea not in ("仿宋_GB2312",):
        bad.append(("正文字体非仿宋: "+str(ea), t[:40]))
    if sz not in (16, 22):
        bad.append(("字号异常 "+str(sz), t[:30]))
    if "﻿" in t or "锘" in t:
        bad.append(("乱码", t[:30]))
print("段落数:", n, " 问题:", len(bad))
for b in bad[:12]: print("  !!", b)
print("PASS" if not bad else "FAIL")