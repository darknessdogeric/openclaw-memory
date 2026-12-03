# -*- coding: utf-8 -*-
from docx import Document
from docx.oxml.ns import qn
import sys, collections
d = Document(sys.argv[1])
c = collections.Counter()
for p in d.paragraphs:
    if not p.text.strip():
        continue
    for r in p.runs:
        rf = r._element.rPr.rFonts if (r._element.rPr is not None and r._element.rPr.rFonts is not None) else None
        ea = rf.get(qn('w:eastAsia')) if rf is not None else None
        c[(ea, r.font.size.pt if r.font.size else None)] += 1
        break
for k, v in c.most_common(6):
    print('eastAsia/size', k, '->', v)

