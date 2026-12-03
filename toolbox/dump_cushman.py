import io, sys
import pdfplumber
src = r"D:\产业发展部\外部相关资料\OUT-戴德梁行-商业不动产REITs估值-杨枝.pdf"
out = []
with pdfplumber.open(src) as pdf:
    out.append("PAGES: %d" % len(pdf.pages))
    for i, page in enumerate(pdf.pages, 1):
        out.append("")
        out.append("=" * 88)
        out.append("PAGE %d  %s" % (i, page.width))
        out.append("=" * 88)
        t = page.extract_text() or ""
        out.append(t)
        for ti, tb in enumerate(page.extract_tables(), 1):
            out.append("[TABLE %d]" % ti)
            for row in tb:
                cells = ["" if c is None else str(c).replace("\n", " ") for c in row]
                if any(c.strip() for c in cells):
                    out.append(" | ".join(cells))
io.open(r"D:\B166ER-openclaw\workspace\toolbox\_extract_fazhan\cushman_reits.txt", "w", encoding="utf-8").write("\n".join(out))
print("OK chars=%d" % sum(len(x) for x in out))
