# -*- coding: utf-8 -*-
"""读 40 店经营看板原表全行（L78-L100），用收入构成交叉验证出租率口径（百分点 vs 相对 %）"""
import io, os, sys, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
F = glob.glob(os.path.join(KB, '**', '_归档_口径纠正_2026-11-21', '*AI与数据中台*总体建设方案*.md'))[0]
L = open(F, encoding='utf-8', errors='replace').read().split('\n')

print('=== 原表逐行 L76-L100 ===')
for i in range(75, 101):
    if i < len(L):
        print('L%-4d %s' % (i + 1, L[i]))

# ---------- 解析 ----------
rows = {}
for i in range(75, 105):
    if i >= len(L):
        break
    s = L[i].strip()
    if s.startswith('|') and s.count('|') >= 3:
        c = [x.strip().replace('**', '') for x in s.strip('|').split('|')]
        if c and c[0] and not set(c[0]) <= set('-: '):
            rows.setdefault(c[0], c)

print('')
print('=== 解析出的行 ===')
for k, v in rows.items():
    print('  %-14s %s' % (k[:14], ' | '.join(v[1:])))


def num(s):
    s = s.replace(',', '').replace('%', '').replace(' 元', '').replace(' 元/间', '')
    try:
        return float(s)
    except Exception:
        return None


def pct(s):
    s = s.replace('+', '').replace('%', '').replace(',', '')
    try:
        return float(s) / 100
    except Exception:
        return None


room_rev = num(rows['客房收入'][1])
room_rev_yoy = pct(rows['客房收入'][2])
sold = num(rows['出租间夜'][1])
sold_yoy = pct(rows['出租间夜'][2])
occ = pct(rows['出租率'][1])
occ_chg = pct(rows['出租率'][2])
tot_revpar = num(rows['总额 RevPAR'][1])
tot_revpar_yoy = pct(rows['总额 RevPAR'][2])
days, stores = 334, 40
ANN = 365 / days

print('')
print('=== 读数 ===')
print('  客房收入 %.2f 元 (%+.2f%%)' % (room_rev, room_rev_yoy * 100))
print('  出租间夜 %.2f (%+.2f%%)' % (sold, sold_yoy * 100))
print('  出租率 %.4f (变化 %+.4f，原文 %s)' % (occ, occ_chg, rows['出租率'][2]))
print('  总额 RevPAR %.2f 元 (%+.2f%%)' % (tot_revpar, tot_revpar_yoy * 100))
print('  其他收入行：%s' % [k for k in rows if k not in ('客房收入', '出租间夜', '出租率', '客房 RevPAR', '总额 RevPAR')])

sold_25 = sold / (1 + sold_yoy)
room_rev_25 = room_rev / (1 + room_rev_yoy)
avail_26 = sold / occ
total_rev_26 = tot_revpar * avail_26

print('')
print('=== 2026 侧 ===')
print('  可售间夜 %.0f｜房量 %.1f 间/店' % (avail_26, avail_26 / stores / days))
print('  总收入(由 总额RevPAR×可售间夜) %.2f 元 = %.4f 亿' % (total_rev_26, total_rev_26 / 1e8))
print('  年化总营收 %.4f 亿（原文写 5.09 亿）' % (total_rev_26 * ANN / 1e8))
print('  客房收入占比 %.2f%%' % (room_rev / total_rev_26 * 100))
print('  客房 RevPAR %.2f 元' % (room_rev / avail_26))

for tag, occ_25 in [('A 百分点 (2025=%.2f%%)' % ((occ - occ_chg) * 100), occ - occ_chg),
                     ('B 相对%% (2025=%.2f%%)' % (occ / (1 + occ_chg) * 100), occ / (1 + occ_chg))]:
    avail_25 = sold_25 / occ_25
    total_25 = (tot_revpar / (1 + tot_revpar_yoy)) * avail_25
    rp25 = room_rev_25 / avail_25
    rp26 = room_rev / avail_26
    print('')
    print('── 读法%s' % tag)
    print('   2025 可售间夜 %.0f｜房量 %.1f 间/店｜可售间夜同比 %+.2f%%' % (avail_25, avail_25 / stores / days, (avail_26 / avail_25 - 1) * 100))
    print('   2025 总收入 %.4f 亿｜总营收同比 %+.2f%%' % (total_25 / 1e8, (total_rev_26 / total_25 - 1) * 100))
    print('   2025 客房占比 %.2f%% → 2026 %.2f%%' % (room_rev_25 / total_25 * 100, room_rev / total_rev_26 * 100))
    print('   客房 RevPAR %.2f → %.2f 元｜同比 %+.2f%%' % (rp25, rp26, (rp26 / rp25 - 1) * 100))
    print('   ★ 客房占比 2025→2026 变动 %+.2f pp' % (room_rev / total_rev_26 * 100 - room_rev_25 / total_25 * 100))

print('')
print('=== 关键判据：会议收入同比 与 客房占比 关系 ===')
for k, v in rows.items():
    if k in ('客房收入', '出租间夜', '出租率', '客房 RevPAR', '总额 RevPAR'):
        continue
    a = num(v[1]) if len(v) > 1 else None
    b = pct(v[2]) if len(v) > 2 else None
    print('  %-12s 值 %s｜同比 %s' % (k[:12], v[1] if len(v) > 1 else '?', v[2] if len(v) > 2 else '?'))
