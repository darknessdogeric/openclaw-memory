import sys
from docx import Document
from docx.oxml.ns import qn
d = Document(sys.argv[1])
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
    # 楷体只应出现在 (一)(二) 这类二级序号行
    if ea == "楷体" and not (t.startswith("（") or t[:2] in ("1.","2.","3.","4.","5.")):
        bad.append(("楷体误用", t[:40]))
    if sz not in (16, 22) and not (isinstance(sz,float) and sz>=16):
        bad.append(("字号异常", str(sz)+" "+t[:30]))
    if "锘" in t or "﻿" in t:
        bad.append(("乱码", t[:30]))
print("段落数:", n)
print("问题:", len(bad))
for b in bad[:10]: print("  !!", b)
print("PASS" if not bad else "FAIL")
print()
print("=== 前22段字体 ===")
i = 0
for p in d.paragraphs:
    t = p.text.strip()
    if not t: continue
    i += 1
    if i > 22: break
    r = p.runs[0] if p.runs else None
    rpr = r._element.find(qn("w:rPr")) if r is not None else None
    ea = None
    if rpr is not None:
        rf = rpr.find(qn("w:rFonts"))
        if rf is not None: ea = rf.get(qn("w:eastAsia"))
    print("  %-10s %s | %s" % (ea, r.font.size.pt if r.font.size else "-", t[:46]))