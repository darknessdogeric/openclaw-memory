# -*- coding: utf-8 -*-
import docx, io
p = "D:/B166ER-openclaw/workspace/toolbox/_list.docx"
d = docx.Document(p)
out = io.open('D:/B166ER-openclaw/workspace/toolbox/_list_check.txt','w',encoding='utf-8')
out.write("段落=%d 表格=%d" % (len(d.paragraphs), len(d.tables)) + chr(10))
tot = 0
for ti, tb in enumerate(d.tables):
    out.write(chr(10) + "== 表%d  %d行 x %d列" % (ti, len(tb.rows), len(tb.columns)) + chr(10))
    hdr = [c.text.strip() for c in tb.rows[0].cells]
    out.write("  表头: " + " | ".join(hdr) + chr(10))
    for r in tb.rows[1:4]:
        out.write("   " + " | ".join(c.text.strip()[:26] for c in r.cells) + chr(10))
    if len(tb.rows) > 4:
        out.write("   ..." + " | ".join(c.text.strip()[:26] for c in tb.rows[-1].cells) + chr(10))
    if ti > 0:
        tot += len(tb.rows) - 1
out.write(chr(10) + "授权事项总数(表2-9): %d" % tot + chr(10))
out.write(chr(10) + "=== 前 20 段 ===" + chr(10))
for i, para in enumerate(d.paragraphs[:20]):
    t = para.text.strip()
    if t:
        out.write("[%d] %s" % (i, t[:100]) + chr(10))
out.close()
print('ok')