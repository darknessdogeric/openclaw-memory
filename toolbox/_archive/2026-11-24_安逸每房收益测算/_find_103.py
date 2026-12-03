# -*- coding: utf-8 -*-
"""找 AI-RMS 请示等含 103 店经营基线的文件；抽出所有经营看板表并交叉校验"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')

cands = []
for dp, dn, fn in os.walk(KB):
    for f in fn:
        if not f.endswith('.md'):
            continue
        p = os.path.join(dp, f)
        if any(k in f for k in ('AI-RMS', 'RMS', '收益管理')):
            cands.append(p)
print('AI-RMS 相关文件 %d 个：' % len(cands))
for p in cands:
    print('  %-84s %d B' % (os.path.relpath(p, KB)[:84], os.path.getsize(p)))

# 全库找含"103 家"或"经营看板"或"出租率"表头的文件
print('')
print('=== 含"经营看板"或"103 家"的文件 ===')
for dp, dn, fn in os.walk(KB):
    for f in fn:
        if not f.endswith('.md'):
            continue
        p = os.path.join(dp, f)
        try:
            t = open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if '经营看板' in t or '103 家' in t or '103家' in t:
            n1 = t.count('经营看板')
            n2 = t.count('103 家') + t.count('103家')
            print('  %-80s 看板×%d 103家×%d' % (os.path.relpath(p, KB)[:80], n1, n2))

# 逐个读 AI-RMS 文件，找经营基线表
print('')
print('=' * 92)
print('AI-RMS 文件中的经营基线段落')
for p in cands:
    t = open(p, encoding='utf-8', errors='replace').read().split('\n')
    hits = []
    for i, l in enumerate(t):
        s = l.strip()
        if re.search(r'(出租率|出租间夜|RevPAR|平均房价|ADR|总营收|客房收入)', s) and re.search(r'\d', s) and len(s) < 260:
            hits.append((i, s))
    if hits:
        print('')
        print('--- ' + os.path.relpath(p, KB))
        for i, s in hits[:26]:
            print('   L%-4d %s' % (i + 1, s[:230]))
