# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
WS = 'D:/B166ER-openclaw/workspace'
p = KB + '/02_项目/体旅融合/2026-08-07-新中体体旅融合洽谈.md'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')
# 抓 待办事项 段
print('=== 待办事项 ===')
on = False
for l in lines:
    if '待办事项' in l: on = True; print(l); continue
    if on:
        if l.startswith('# '): break
        if l.strip(): print('  ', l.strip()[:220])
print()
print('=== 金句精选 ===')
on = False
for l in lines:
    if '金句精选' in l: on = True; continue
    if on:
        if l.startswith('# '): break
        if l.strip(): print('  ', l.strip()[:220])
print()
print('=== KB 全库搜 新中体（后续文件）===')
hits = []
for root, dirs, fs in os.walk(KB):
    dirs[:] = [d for d in dirs if not d.startswith('_')]
    for f in fs:
        if not f.endswith('.md'): continue
        fp = os.path.join(root, f)
        try: c = io.open(fp, encoding='utf-8').read()
        except Exception: continue
        n = c.count('新中体')
        if n: hits.append((n, fp.replace(KB+'/','')))
for n, f in sorted(hits, reverse=True)[:15]:
    print('  %-78s %d' % (f[:76], n))
print()
print('=== memory 搜 新中体 / 体旅融合 ===')
for f in sorted(os.listdir(WS + '/memory')):
    if not f.endswith('.md'): continue
    c = io.open(WS + '/memory/' + f, encoding='utf-8').read()
    if '新中体' in c or '体旅融合' in c:
        print('  %s: 新中体=%d 体旅融合=%d' % (f, c.count('新中体'), c.count('体旅融合')))
