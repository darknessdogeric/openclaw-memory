# -*- coding: utf-8 -*-
"""定向：近 4 天内修改的 docx/doc/md，按 mtime 倒序，含 8500/7600/差距/GOP 等关键锚点"""
import io, os, sys, re, time, zipfile
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
HOME = os.path.expanduser('~')
ROOTS = [os.path.join(HOME, 'Desktop'), os.path.join(HOME, 'Documents'),
         os.path.join(HOME, 'Downloads'), WS]
CUT = time.time() - 4 * 86400
ANCHOR = ['8500', '7600', '3059', '2171', '差距具体原因', '下一步整改措施', '不存在差距']


def docx_text(p):
    try:
        with zipfile.ZipFile(p) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
    except Exception:
        return ''
    xml = re.sub(r'</w:p>', '\n', xml)
    return re.sub(r'<[^>]+>', '', xml)


def plain(p):
    try:
        b = open(p, 'rb').read()
    except Exception:
        return ''
    for e in ('utf-8', 'gbk', 'utf-16'):
        try:
            return b.decode(e)
        except Exception:
            continue
    return ''


rows = []
for root in ROOTS:
    if not os.path.isdir(root):
        continue
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in ('node_modules', '.git', '__pycache__', '.chroma_db')]
        for f in fn:
            if f.startswith('~$'):
                continue
            low = f.lower()
            if not low.endswith(('.docx', '.doc', '.md', '.txt', '.wps')):
                continue
            p = os.path.join(dp, f)
            try:
                mt = os.path.getmtime(p)
                sz = os.path.getsize(p)
            except Exception:
                continue
            if mt < CUT or sz > 12 * 1024 * 1024:
                continue
            t = docx_text(p) if low.endswith('.docx') else plain(p)
            if not t:
                continue
            hits = [a for a in ANCHOR if a in t]
            if hits:
                rows.append((mt, p, hits, t))

rows.sort(reverse=True)
print('近 4 天内命中 %d 个文件\n' % len(rows))
for mt, p, hits, t in rows[:14]:
    print('=' * 92)
    print('%s  [%s]' % (time.strftime('%m-%d %H:%M', time.localtime(mt)), p))
    print('  锚点: ' + ', '.join(hits))
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if any(a in s for a in ANCHOR) and len(s) < 400:
            print('   L%-4d %s' % (i, s[:300]))
