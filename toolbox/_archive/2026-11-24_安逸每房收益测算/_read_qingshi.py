# -*- coding: utf-8 -*-
"""读 AI 平台立项请示公文稿 v2.0（主目录）的经营基线表，并与归档 v1.0 逐行比对"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')

FILES = [
    ('主目录 公文稿v2.0', glob.glob(os.path.join(KB, '07_战略与改革', '*AI与数据中台*项目立项的请示_公文稿_v2.0.md'))),
    ('归档区 请示v1.0', glob.glob(os.path.join(KB, '**', '_归档_口径纠正_2026-11-21', '*AI与数据中台*项目立项的请示_公文稿_v1.0.md'))),
    ('归档区 立项报告v2.0', glob.glob(os.path.join(KB, '**', '_归档_口径纠正_2026-11-21', '*AI与数据中台*项目立项报告_v2.0.md'))),
]

for tag, lst in FILES:
    if not lst:
        print('=== %s: 未找到' % tag)
        continue
    p = lst[0]
    L = open(p, encoding='utf-8', errors='replace').read().split('\n')
    print('')
    print('=' * 96)
    print('=== %s  (%s, %d 行)' % (tag, os.path.basename(p)[:70], len(L)))
    print('    ' + os.path.relpath(p, KB))
    for i, l in enumerate(L):
        s = l.strip()
        if (s.startswith('|') and re.search(r'(出租率|出租间夜|RevPAR|平均房价|ADR|总营收|客房收入|餐饮|会议|间夜)', s)) \
           or re.search(r'(经营看板|103 家|103家|40 家|40家)', s):
            print('   L%-4d %s' % (i + 1, s[:230]))
