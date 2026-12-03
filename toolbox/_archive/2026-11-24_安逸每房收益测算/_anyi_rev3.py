# -*- coding: utf-8 -*-
"""核 40 店 RevPAR 原文自洽性 ＋ 安逸连锁 6 店名单 ＋ 古尔沟 RevPAR 同比测算"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_anyi_rev3.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


# ---------- 1. AI 平台文件原文 ----------
P('=' * 92)
P('【1】40 店经营数据原文（含前后文，判断是否被归档）')
for md in glob.glob(os.path.join(KB, '**', '*AI与数据中台*总体建设方案*.md'), recursive=True):
    P('')
    P('--- ' + os.path.relpath(md, KB))
    t = open(md, encoding='utf-8', errors='replace').read().split('\n')
    for i in range(60, min(len(t), 115)):
        P('  L%-4d %s' % (i + 1, t[i][:210]))
    break

# ---------- 2. 安逸连锁 6 家门店 ----------
P('')
P('=' * 92)
P('【2】安逸连锁 6 家门店名单（含房量）')
for md in glob.glob(os.path.join(KB, '**', '*.md'), recursive=True):
    b = os.path.basename(md)
    if '安逸集团家底' not in b and '现状诊断' not in b and '重大事项请示' not in b:
        continue
    try:
        t = open(md, encoding='utf-8', errors='replace').read().split('\n')
    except Exception:
        continue
    hits = []
    for i, l in enumerate(t):
        s = l.strip()
        if re.search(r'(锦著|连锁)', s) and re.search(r'\d', s) and len(s) < 230:
            hits.append((i, s))
    if hits:
        P('')
        P('--- ' + os.path.relpath(md, KB))
        for i, s in hits[:16]:
            P('  L%-4d %s' % (i, s[:210]))

# ---------- 3. 古尔沟 RevPAR 同比测算 ----------
P('')
P('=' * 92)
P('【3】古尔沟 2026H1 实测：RevPAR 同比测算')
occ_up = 15.79   # 出租率提升（百分点）
adr_dn = 25.84   # 均价跌幅（%）
occ26, adr26 = 0.5213, 754.11   # 华美达 2026H1
print_ = []
P('  华美达（花田）2026H1：出租率 %.2f%%、ADR %.2f 元、RevPAR %.2f 元' % (occ26 * 100, adr26, occ26 * adr26))
P('  请示附件1：出租率提升 %.2f（百分点）、均价跌幅 %.2f%%' % (occ_up, adr_dn))
occ25 = occ26 - occ_up / 100
adr25 = adr26 / (1 - adr_dn / 100)
P('  反推 2025H1：出租率 %.2f%%、ADR %.2f 元、RevPAR %.2f 元' % (occ25 * 100, adr25, occ25 * adr25))
rp26 = occ26 * adr26
rp25 = occ25 * adr25
P('  RevPAR 同比 = (%.4f × %.2f) / (%.4f × %.2f) − 1 = %+.2f%%' % (occ26, adr26, occ25, adr25, (rp26 / rp25 - 1) * 100))
P('  交叉验算：(1+%.4f) × (1−%.4f) − 1 = %+.2f%%' % (occ_up / 100, adr_dn / 100, (1 + occ_up / 100) * (1 - adr_dn / 100) * 100 - 100))

# ---------- 4. 集团 40 店自洽性测算 ----------
P('')
P('=' * 92)
P('【4】40 店口径自洽性反算')
sold = 960107.50
occ = 0.5213
rev = 158345063.65
avail = sold / occ
P('  已售间夜 %.0f ÷ 出租率 %.4f = 可售间夜 %.0f' % (sold, occ, avail))
P('  反推房量：%.0f ÷ 40 店 ÷ 334 天 = %.1f 间/店' % (avail, avail / 40 / 334))
P('  客房收入 %.2f 元 ÷ 可售间夜 %.0f = 客房 RevPAR **%.2f 元**' % (rev, avail, rev / avail))
P('  但文件写「客房 RevPAR 150 元」「总额 RevPAR 253 元」')
P('  -> 150 元对应可售间夜 %.0f（与上述 %.0f 差 %.1f%%）' % (rev / 150, avail, (rev / 150) / avail * 100 - 100))
P('  -> 253 元对应总收入 %.0f 元（客房占比 %.1f%%）' % (avail * 253, rev / (avail * 253) * 100))
P('  => 文中 RevPAR 150/253 与其自身的间夜数、出租率、客房收入互不自洽')

P('')
P('  [若房量不变] 客房 RevPAR 同比 = 客房收入同比 = +12.37%')
P('  [若 RevPAR 仅 +4.00%] 则房量同比 = 1.1237 / 1.0400 - 1 = {:+.2f}%'.format((1.1237 / 1.0400 - 1) * 100))
P('  => 集团客房 RevPAR 同比落在 +4.00% ~ +12.37%，取决于房量同比（KB 无两期房量）')

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
