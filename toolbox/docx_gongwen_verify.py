# -*- coding: utf-8 -*-
"""Public-doc format verifier (single canon). ASCII-only source; CJK via escapes."""
import sys, re
from docx import Document
from docx.oxml.ns import qn

TITLE_FONT = "方正小标宋简体"   # 方正小标宋简体
BODY_FONT  = "仿宋_GB2312"                          # 仿宋_GB2312
H1_FONT    = "黑体"                                # 黑体
H2_FONT    = "楷体"                                # 楷体

CH  = re.compile(r"^[一二三四五六七八九十]+、|^（[一二三四五六七八九十]+）|^附件\d")
APP = re.compile(r"^d+.s|^[一二三四五六七八九十]+、")

def main(path):
    d = Document(path)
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
            if ea != TITLE_FONT or sz != 22: bad.append(("title", str(ea)+"/"+str(sz), t[:30]))
            continue
        if CH.match(t) or APP.match(t):
            if sz != 16: bad.append(("head-size", str(sz), t[:30]))
            continue
        if ea != BODY_FONT: bad.append(("body-font", str(ea), t[:36]))
        if sz != 16: bad.append(("body-size", str(sz), t[:32]))
        if chr(0xFFFD) in t: bad.append(("mojibake", "", t[:30]))
    sec = d.sections[0]
    print("paragraphs=%d  problems=%d  tables=%d" % (n, len(bad), len(d.tables)))
    print("margins T%.2f B%.2f L%.2f R%.2f cm" % (sec.top_margin.cm, sec.bottom_margin.cm, sec.left_margin.cm, sec.right_margin.cm))
    for b in bad[:15]: print("  !!", b)
    print("FORMAT:", "PASS" if not bad else "FAIL")
    return 0 if not bad else 1

if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))