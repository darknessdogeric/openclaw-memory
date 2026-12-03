# -*- coding: utf-8 -*-
"""定向检索：安逸集团/连锁 2025 与 2026 两期可算 RevPAR 的底数"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_anyi_rev2.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


files = [os.path.join(r, f) for r, d, fs in os.walk(KB) for f in fs if f.endswith('.md')]

# ---------- 1. 安逸集团家底：分企业财务表 ----------
P('=' * 92)
P('【1】《安逸集团家底》分企业财务与房量')
for md in files:
    if '安逸集团家底' in os.path.basename(md):
        P('')
        P('--- ' + os.path.relpath(md, KB) + '  (%d B)' % os.path.getsize(md))
        t = open(md, encoding='utf-8', errors='replace').read().split('\n')
        for i, l in enumerate(t):
            s = l.strip()
            if re.search(r'(营业收入|客房收入|房量|客房数|间数|自营|连锁|RevPAR|入住率|平均房价)', s) and re.search(r'\d', s):
                P('   L%-4d %s' % (i, s[:200]))
        break

# ---------- 2. 安逸连锁 6 家门店具体名单与房量 ----------
P('')
P('=' * 92)
P('【2】安逸连锁 6 家门店名单与房量（含"锦著"、连锁品牌）')
for md in files:
    t = None
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '安逸连锁' not in t:
        continue
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if re.search(r'(锦著|安逸连锁|连锁)', s) and re.search(r'(间|家|店)', s) and re.search(r'\d', s) and len(s) < 240:
            P('  [%s L%d] %s' % (os.path.basename(md)[:36], i, s[:205]))

# ---------- 3. 2026 年 1-10 月 / 前三季度 经营数据（有"预计完成-8500"等）----------
P('')
P('=' * 92)
P('【3】2026 年安逸经营数据（含预计完成数、GOP 2171/3059、营收下降 7%）')
for md in files:
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if not re.search(r'(2171|3059|8500|7600|4987|5,063|11,668|6,605)', t):
        continue
    P('')
    P('--- ' + os.path.relpath(md, KB))
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if re.search(r'(2171|3059|8500|7600|营业收入|客房收入|GOP|RevPAR|出租率|入住率|房量|客房数|可售)', s) and re.search(r'\d', s) and len(s) < 250:
            P('   L%-4d %s' % (i, s[:215]))

# ---------- 4. 32 家自营酒店房量明细（可加总得可售房数基数）----------
P('')
P('=' * 92)
P('【4】自营酒店房量明细（用于可售房数基数）')
for md in files:
    if '安逸集团现状诊断' in os.path.basename(md):
        t = open(md, encoding='utf-8', errors='replace').read().split('\n')
        for i, l in enumerate(t):
            s = l.strip()
            if re.search(r'间', s) and re.search(r'\d', s) and len(s) < 260:
                P('   L%-4d %s' % (i, s[:215]))
        break

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
