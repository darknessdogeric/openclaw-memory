# -*- coding: utf-8 -*-
"""只修我今天新建的 STR 读数文件里的 3 个 U+FFFD"""
import io, os, sys, re
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
F = os.path.join(WS, 'anyi-ops-kb', '00_全域商业市场认知', '01_酒店行业',
                 'STR西南市场与四川区域读数_2025基准_2026-11-24.md')
BAD = '\ufffd'
t = open(F, encoding='utf-8', errors='replace').read()
print('U+FFFD 数量:', t.count(BAD))

for i, l in enumerate(t.split('\n')):
    if BAD in l:
        print('  L%-4d %s' % (i + 1, l.strip()[:240]))

print('')
print('--- 上下文（每处前后 30 字）---')
for m in re.finditer(BAD + '+', t):
    a = max(0, m.start() - 30)
    b = min(len(t), m.end() + 30)
    print('  pos %-6d ...%s...' % (m.start(), t[a:b].replace('\n', ' ')))
