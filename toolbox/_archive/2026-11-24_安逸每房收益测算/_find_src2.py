# -*- coding: utf-8 -*-
"""扩大搜索：单查 3059/2171/GOP 关键词，覆盖 docx/doc/wps/pdf/txt，范围 Desktop/Documents/Downloads/工作区"""
import io, os, sys, re, glob, zipfile
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
HOME = os.path.expanduser('~')
ROOTS = [os.path.join(HOME, 'Desktop'), os.path.join(HOME, 'Documents'),
         os.path.join(HOME, 'Downloads'), WS]
EXT = ('.docx', '.doc', '.wps', '.txt', '.md', '.rtf')
KEYS = ['3059', '2171']


def docx_text(p):
    try:
        with zipfile.ZipFile(p) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
    except Exception:
        return ''
    xml = re.sub(r'</w:p>', '\n', xml)
    return re.sub(r'<[^>]+>', '', xml)


def plain_text(p):
    try:
        b = open(p, 'rb').read()
    except Exception:
        return ''
    for enc in ('utf-8', 'gbk', 'utf-16'):
        try:
            return b.decode(enc)
        except Exception:
            continue
    return b.decode('utf-8', 'replace')


hits = []
scanned = 0
for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dp, dn, fn in os.walk(root):
        # 跳过明显无关目录
        dn[:] = [d for d in dn if d not in ('node_modules', '.git', '__pycache__', '.chroma_db', '_archive')]
        for f in fn:
            if f.startswith('~$'):
                continue
            low = f.lower()
            if not low.endswith(EXT):
                continue
            p = os.path.join(dp, f)
            scanned += 1
            if low.endswith('.docx'):
                t = docx_text(p)
            else:
                t = plain_text(p)
            if not t:
                continue
            if any(k in t for k in KEYS):
                hits.append((p, t, low.endswith('.docx')))

print('扫描 %d 个候选文件，命中 %d 个' % (scanned, len(hits)))
for p, t, isx in hits:
    print('')
    print('=' * 92)
    print('FILE: %s' % p)
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if any(k in s for k in ('3059', '2171', '8500', '7600', '4987', '差距', 'GOP')) and len(s) < 300:
            print('   L%-4d %s' % (i, s[:250]))
