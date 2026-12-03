# -*- coding: utf-8 -*-
"""从 STR 讲义 PDF 原文抽 西南/四川 相关页数值"""
import io, os, re, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb', '04_情报')
PDF = os.path.join(KB, '2026-11-19_STR成都研讨会_数据解码成都酒店市场_讲义.pdf')
OUT = os.path.join(WS, 'tmp', '_mandai_str.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


P('PDF:', PDF)
P('存在:', os.path.exists(PDF), '大小 %.1f MB' % (os.path.getsize(PDF) / 1048576 if os.path.exists(PDF) else 0))

try:
    import pypdf
    r = pypdf.PdfReader(PDF)
    P('页数:', len(r.pages))
    pages = []
    for i, pg in enumerate(r.pages):
        try:
            t = pg.extract_text() or ''
        except Exception:
            t = ''
        pages.append(t)
    P('提取总字符:', sum(len(x) for x in pages))
    P('')
    P('=== 含四川/西南/九寨/乐山/峨眉/绵阳 的页 ===')
    for i, t in enumerate(pages):
        if any(k in t for k in ('四川', '西南', '九寨', '乐山', '峨眉', '绵阳')):
            P('--- PAGE %d ---' % (i + 1))
            for line in t.split('\n'):
                s = line.strip()
                if s:
                    P('   ' + s[:190])
    P('')
    P('=== 全部页里出现的“指数=数字”类读数（用于回溯成都口径）===')
    for i, t in enumerate(pages):
        if 'RevPAR' in t and ('指数' in t or '同比' in t):
            hits = [l.strip()[:190] for l in t.split('\n') if ('RevPAR' in l or '入住率' in l or '平均房价' in l) and re.search(r'\d', l)]
            if hits:
                P('--- PAGE %d ---' % (i + 1))
                for h in hits[:14]:
                    P('   ' + h)
except Exception as e:
    P('PDF 提取失败:', str(e)[:200])

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
