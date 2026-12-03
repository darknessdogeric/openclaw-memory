import re, io
from docx import Document
from docx.oxml.ns import qn

SRC = r"D:\产业发展部\考核与工作计划\安逸酒店集团产业发展部2026年工作总结及2027年工作计划_2026-12-01.docx"
OUT = r"D:\B166ER-openclaw\workspace\toolbox\gongwen_src\产发部2026年工作总结及2027年工作计划.md"

def font_of(par):
    if not par.runs:
        return None, None
    r = par.runs[0]
    rf = r._element.rPr.rFonts if (r._element.rPr is not None and r._element.rPr.rFonts is not None) else None
    ea = rf.get(qn("w:eastAsia")) if rf is not None else None
    return ea, (r.font.size.pt if r.font.size else None)

d = Document(SRC)
body = d.element.body
lines = []
from docx.table import Table
from docx.text.paragraph import Paragraph

def para_text(p):
    return p.text.strip()

for child in body.iterchildren():
    if child.tag == qn("w:p"):
        par = Paragraph(child, d)
        t = para_text(par)
        if not t:
            continue
        ea, sz = font_of(par)
        if ea and "方正小标宋" in ea:
            lines.append(t)
        elif ea and "黑体" in ea:
            lines.append("")
            lines.append(t)
        elif ea and "楷体" in ea and re.match(r"^（[一二三四五六七八九十]+）", t):
            lines.append("")
            lines.append(t)
        elif ea and "楷体" in ea and re.match(r"^\d+[、.]\s*", t):
            lines.append("")
            lines.append(t)
        else:
            lines.append(t)
    elif child.tag == qn("w:tbl"):
        tb = Table(child, d)
        rows = []
        for row in tb.rows:
            rows.append([c.text.strip().replace("\n", " ") for c in row.cells])
        if not rows:
            continue
        lines.append("")
        lines.append("| " + " | ".join(rows[0]) + " |")
        lines.append("| " + " | ".join(["---"] * len(rows[0])) + " |")
        for r in rows[1:]:
            lines.append("| " + " | ".join(r) + " |")

out = []
for l in lines:
    if l == "" and out and out[-1] == "":
        continue
    out.append(l)
io.open(OUT, "w", encoding="utf-8").write("\n".join(out) + "\n")
print("MD REBUILT", len(out), "lines")
