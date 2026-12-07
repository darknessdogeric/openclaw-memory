import sys, re
from docx import Document
from docx.oxml.ns import qn
d = Document(sys.argv[1])
CH  = re.compile(r"^[一二三四五六七八九十]+、|^（[一二三四五六七八九十]+）|^附件d")
APP = re.compile(r"^d+.s|^[一二三四五六七八九十]+、")   # 附件著录项
bad = []; n = 0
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
    if n == 1:
        if ea != "方正小标宋简体" or sz != 22: bad.append(("大标题字体", str(ea)+str(sz)))
        continue
    if CH.match(t) or APP.match(t):
        if sz != 16: bad.append(("标题字号 "+str(sz), t[:34]))
        continue
    if ea != "仿宋_GB2312": bad.append(("正文字体非仿宋: "+str(ea), t[:40]))
    if sz != 16: bad.append(("正文字号 "+str(sz), t[:34]))
    if "﻿" in t or "锘" in t: bad.append(("乱码", t[:30]))
print("段落数:", n, "  问题:", len(bad))
for b in bad[:12]: print("  !!", b)
print("版式校验:", "PASS" if not bad else "FAIL")
sec = d.sections[0]
print("页边距 上%.2f下%.2f左%.2f右%.2f cm" % (sec.top_margin.cm, sec.bottom_margin.cm, sec.left_margin.cm, sec.right_margin.cm))
print("表格数:", len(d.tables))