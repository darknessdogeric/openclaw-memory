import sys
from pathlib import Path
from docx import Document
d = Document(sys.argv[1])
print("段落数:", len(d.paragraphs), " 表格数:", len(d.tables))
sec = d.sections[0]
print("页边距 上%.2f 下%.2f 左%.2f 右%.2f cm" % (sec.top_margin.cm, sec.bottom_margin.cm, sec.left_margin.cm, sec.right_margin.cm))
n = 0
for p in d.paragraphs:
    t = p.text.strip()
    if not t: continue
    n += 1
    if n <= 26:
        rs = p.runs[0] if p.runs else None
        fn = rs.font.name if rs else "-"
        sz = rs.font.size.pt if rs and rs.font.size else "-"
        ls = p.paragraph_format.line_spacing
        print("[%s %s %s] %s" % (fn, sz, ls, t[:52]))