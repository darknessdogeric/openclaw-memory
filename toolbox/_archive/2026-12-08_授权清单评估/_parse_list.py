# -*- coding: utf-8 -*-
import io, json, sys
raw = io.open(sys.argv[1], encoding='utf-8').read()
cats = []
cur = None
for ln in raw.split(chr(10)):
    ln = ln.strip()
    if not ln:
        continue
    if '|' not in ln:
        cur = {'name': ln, 'items': []}
        cats.append(cur)
        continue
    parts = ln.split('|')
    assert len(parts) == 6, (ln, len(parts))
    assert cur is not None
    cur['items'].append(parts)
out = []
out.append('# 安逸酒店集团大运营体系下的运营授权清单')
out.append('')
total = 0
for c in cats:
    total += len(c['items'])
print('categories', len(cats), 'items', total)
for c in cats:
    print('  %-14s %d' % (c['name'], len(c['items'])))
json.dump(cats, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)