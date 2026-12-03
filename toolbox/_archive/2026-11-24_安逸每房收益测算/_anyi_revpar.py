# -*- coding: utf-8 -*-
"""挖安逸集团/安逸连锁自身经营底数：RevPAR、ADR、入住率、客房收入、房量"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_anyi_revpar.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


KEYS = ['RevPAR', 'revpar', '每间可售房', '每房收益', '房均', 'ADR', '出租率', '入住率', '客房收入',
        '客房部', '经营数据', 'GOP', '自营', '直营', '6 家', '六家']
HIT = re.compile(r'(RevPAR|每间可售房|每房收益|房均收入|出租率|入住率|客房收入|GOP)')

files = []
for root, ds, fs in os.walk(KB):
    for f in fs:
        if f.endswith('.md'):
            files.append(os.path.join(root, f))

P('KB 文件总数: %d' % len(files))
P('')

# ---- 1. 强命中：含 RevPAR 或 每间可售房 的行 ----
P('=' * 90)
P('【1】全库含 RevPAR／每间可售房／房均 的行')
n = 0
for md in files:
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if 'RevPAR' not in t and '每间可售房' not in t and '房均' not in t:
        continue
    rel = os.path.relpath(md, KB)
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if HIT.search(s) and re.search(r'\d', s):
            P('  [%s L%d]' % (rel[:52], i))
            P('      ' + s[:230])
            n += 1
            if n > 60:
                break
    if n > 60:
        break
P('  命中 %d 行' % n)

# ---- 2. 安逸连锁 6 家直营门店 清单 ----
P('')
P('=' * 90)
P('【2】安逸连锁 直营门店 6 家 清单与房量')
for md in files:
    b = os.path.basename(md)
    if any(k in b for k in ('安逸连锁', '关停', '闭店', '遣散', '连锁门店', '直营门店')):
        P('')
        P('--- ' + os.path.relpath(md, KB))
        t = open(md, encoding='utf-8', errors='replace').read()
        for i, l in enumerate(t.split('\n')):
            s = l.strip()
            if re.search(r'(直营|关停|闭店|房|员工|名单)', s) and re.search(r'\d', s):
                P('   L%-4d %s' % (i, s[:210]))

# ---- 3. 安逸集团 2026 财务与经营数据 ----
P('')
P('=' * 90)
P('【3】安逸 2026 财务/经营数据（营收、客房收入、房量）')
for md in files:
    b = os.path.basename(md)
    if not any(k in b for k in ('财务', '经营数据', '经营分析', '审计', '亏损', '2026年', '半年', '三季度')):
        continue
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '安逸' not in t:
        continue
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if re.search(r'(营业收入|客房收入|GOP|房量|可售房|出租率|入住率|RevPAR)', s) and re.search(r'\d', s):
            P('  [%s L%d] %s' % (os.path.basename(md)[:40], i, s[:210]))

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
