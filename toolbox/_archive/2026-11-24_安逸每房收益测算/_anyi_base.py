# -*- coding: utf-8 -*-
"""找安逸集团/安逸连锁 2025 vs 2026 的 RevPAR 可算底数：客房收入、可售房数、直营门店房量"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_anyi_base.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


files = [os.path.join(r, f) for r, d, fs in os.walk(KB) for f in fs if f.endswith('.md')]

# ---------- 1. 新良 PMS 表后半段（方法模板 + 是否有 2026）----------
P('=' * 92)
P('【1】新良大酒店 PMS 序列（L124 起）')
for md in files:
    if '原始数据归档_财务楼层房型' in os.path.basename(md):
        t = open(md, encoding='utf-8', errors='replace').read().split('\n')
        for i in range(123, min(len(t), 200)):
            P('  L%-4d %s' % (i + 1, t[i][:210]))
        break

# ---------- 2. 全库：出现"可售房"/"间夜"/"房晚"且带数字的行 ----------
P('')
P('=' * 92)
P('【2】全库 可售房数／间夜／房晚 关键行')
n = 0
for md in files:
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if not re.search(r'(可售房|间夜|房晚)', t):
        continue
    rel = os.path.relpath(md, KB)
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if re.search(r'(可售房数|间夜|房晚)', s) and re.search(r'\d', s):
            P('  [%s L%d] %s' % (rel[:46], i, s[:200]))
            n += 1
            if n > 45:
                break
    if n > 45:
        break
P('  命中 %d' % n)

# ---------- 3. 安逸连锁 6 家直营门店 与 房量 ----------
P('')
P('=' * 92)
P('【3】安逸连锁 直营 6 家门店：名称与房量')
KEY = re.compile(r'(直营|自营|关停|闭店|遣散|人房比|房量|间)')
for md in files:
    b = os.path.basename(md)
    if not any(k in b for k in ('安逸连锁', '重大事项请示', '比选分析', '经营治理', '资产优化', '现状诊断')):
        continue
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    hits = []
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if KEY.search(s) and re.search(r'\d', s) and len(s) < 260:
            hits.append((i, s))
    if hits:
        P('')
        P('--- ' + os.path.relpath(md, KB))
        for i, s in hits[:22]:
            P('   L%-4d %s' % (i, s[:215]))

# ---------- 4. 全库：安逸 2025 / 2026 的营业收入与客房收入（成对年份）----------
P('')
P('=' * 92)
P('【4】含"营业收入"且同时出现 2025 与 2026 的文件（找两期可算口径）')
for md in files:
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '营业收入' not in t:
        continue
    if '2025' not in t or '2026' not in t:
        continue
    if '安逸' not in t:
        continue
    rel = os.path.relpath(md, KB)
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if re.search(r'(营业收入|客房收入|收入合计|营业总成本|利润总额)', s) and re.search(r'\d', s) and len(s) < 250:
            P('  [%s L%d] %s' % (rel[:44], i, s[:205]))

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
