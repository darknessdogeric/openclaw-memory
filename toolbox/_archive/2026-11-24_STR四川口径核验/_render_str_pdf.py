# -*- coding: utf-8 -*-
"""渲染 STR 讲义 PDF 关键页为 PNG：第14页（西南市场）、第34页（五个核心结论）"""
import io, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb', '04_情报')
PDF = os.path.join(KB, '2026-11-19_STR成都研讨会_数据解码成都酒店市场_讲义.pdf')
OUTD = os.path.join(WS, 'tmp')
PAGES = [14, 34]

ok = False
try:
    import fitz
    doc = fitz.open(PDF)
    print('pymupdf OK, 页数', doc.page_count)
    for pno in PAGES:
        pg = doc[pno - 1]
        pix = pg.get_pixmap(matrix=fitz.Matrix(2.2, 2.2))
        out = os.path.join(OUTD, '_str_p%d.png' % pno)
        pix.save(out)
        print('  渲染 P%d -> %s  %dx%d  %d KB' % (pno, os.path.basename(out), pix.width, pix.height, os.path.getsize(out) // 1024))
    ok = True
except Exception as e:
    print('pymupdf 不可用:', str(e)[:160])

if not ok:
    try:
        import pdf2image
        print('pdf2image 可用，尝试渲染')
    except Exception as e2:
        print('pdf2image 亦不可用:', str(e2)[:120])
