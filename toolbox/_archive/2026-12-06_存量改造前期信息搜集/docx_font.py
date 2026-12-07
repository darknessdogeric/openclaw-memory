import sys
from docx import Document
from docx.oxml.ns import qn
d = Document(sys.argv[1])
print("=== 字体(eastAsia)核验 ===")
for i,p in enumerate(d.paragraphs):
    t = p.text.strip()
    if not t: continue
    if i > 14: break
    r = p.runs[0] if p.runs else None
    if r is None: continue
    rpr = r._element.find(qn("w:rPr"))
    ea = None
    if rpr is not None:
        rf = rpr.find(qn("w:rFonts"))
        if rf is not None: ea = rf.get(qn("w:eastAsia"))
    print("  %-10s %-5s align=%-8s | %s" % (ea, r.font.size.pt if r.font.size else "-", str(p.alignment)[:8], t[:34]))
print()
print("=== 表格 ===")
for i,tb in enumerate(d.tables):
    print("表%d: %d行 x %d列  表头=%s" % (i+1, len(tb.rows), len(tb.columns), [c.text for c in tb.rows[0].cells]))
    print("   首行数据:", [c.text for c in tb.rows[1].cells] if len(tb.rows)>1 else "-")