# -*- coding: utf-8 -*-
"""定位并修复 KB 内 U+FFFD 损坏字符（含上下文还原）"""
import io, os, sys, glob, re
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
BAD = '\ufffd'

hits = []
for md in glob.glob(os.path.join(KB, '**', '*.md'), recursive=True):
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if BAD in t:
        n = t.count(BAD)
        hits.append((md, n, t))
        for m in re.finditer(BAD + '+', t):
            a = max(0, m.start() - 40)
            b = min(len(t), m.end() + 40)
            print('  %-70s ×%d  ...%s...' % (os.path.basename(md)[:70], n, t[a:b].replace('\n', ' ')))
        # 打印行号
        for i, l in enumerate(t.split('\n')):
            if BAD in l:
                print('     L%-4d %s' % (i + 1, l.strip()[:180]))

print('\n命中文件 %d 个' % len(hits))
