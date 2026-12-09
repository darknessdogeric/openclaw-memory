# -*- coding: utf-8 -*-
"""回本周期敏感性：对用量与定价参数做敏感性测算"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

PRICE_PARTNER = 0.30
PRICE_INT = 0.15

def ext_rev(u, base=9.0, quota=150.0, price=PRICE_PARTNER):
    return base + max(0.0, u - quota) * price

def int_rev(u):
    return u * PRICE_INT

def run(ext_scale=1.0, int_scale=1.0, price=PRICE_PARTNER, base=9.0, quota=150.0, start=2027, end=2032, verbose=False):
    CAPEX = {2027: 80}
    OPEX = {2027: 43, 2028: 45, 2029: 47, 2030: 49, 2031: 51, 2032: 53}
    INT_FREE = {2027: 400, 2028: 900, 2029: 1400, 2030: 1800, 2031: 2100, 2032: 2400}
    INT_PAID = {2027: 0, 2028: 200, 2029: 600, 2030: 1100, 2031: 1600, 2032: 2100}
    EXT_PAID = {2027: 0, 2028: 300, 2029: 1200, 2030: 2600, 2031: 4200, 2032: 6000}
    cum = 0.0
    pb = None
    rows = []
    for y in range(start, end + 1):
        invest = CAPEX.get(y, 0) + OPEX[y]
        ext = ext_rev(EXT_PAID[y] * ext_scale, base, quota, price)
        intc = int_rev(INT_PAID[y] * int_scale)
        net = ext + intc - invest
        cum += net
        rows.append((y, invest, ext, intc, net, cum))
        if cum >= 0 and pb is None:
            pb = y
    return pb, rows, cum

print('=' * 84)
print('回本周期敏感性（基准情景：用量与价格按测算表取值）')
print('=' * 84)
pb, rows, cum = run()
for y, invest, ext, intc, net, c in rows:
    print('  %d  投入累计 %6.1f  对外 %7.1f  内部计费 %6.1f  净 %7.1f  累计 %8.1f' % (y, invest, ext, intc, net, c))
print('  回本：', pb)
print()

print('=' * 84)
print('敏感性矩阵：对外用量与单价下行时的回本年份')
print('=' * 84)
print('%-22s' % '对外用量×', end='')
for s in [0.3, 0.5, 0.7, 0.85, 1.0, 1.3, 1.6, 2.0]:
    print('%6.0f%%' % (s * 100), end='')
print()
for price in [0.15, 0.20, 0.25, 0.30, 0.40]:
    print('%-16s单价 %.2f ' % ('合作方价', price), end='')
    for s in [0.3, 0.5, 0.7, 0.85, 1.0, 1.3, 1.6, 2.0]:
        pb, _, _ = run(ext_scale=s, price=price)
        print('%7s' % (pb if pb else '未达'), end='')
    print()
print()
print('=' * 84)
print('关键结论：')
print('=' * 84)
pb_lo, _, _ = run(ext_scale=0.3)
pb_hi, _, _ = run(ext_scale=2.0)
print('  1. 对外用量只达基准 30% 时，回本彬延到', pb_lo if pb_lo else '2032 之后', '（或不回本）')
print('  2. 对外用量达基准 200% 时，回本提前到', pb_hi, '（少于三年）')
print('  3. 因此回本周期不能只给一个数字，必须给区间与触发条件')

print()
print('=' * 84)
print('触发条件（回本的前提条件）')
print('=' * 84)
triggers = [
  ('2027 年末底座五项能力可用且评测集达标', '若底座未达标，对外收入不启动，回本顿延'),
  ('2028 年直营店内部计费启动（0.1 万 AIP）', '内部免费会吞掉外部价格的低价基础，先计费再对外'),
  ('2029 年对外收入 ≥ 300 万元', '对外收入不达时需重新考虑包价配额与客户价值'),
  ('外部客户数 ≥ 5 个在服项目', '客户基数不足时单客户贡献不足以覆盖共享成本'),
  ('集团专项资金继续下达', '超预算时运营成本上升会压缩回本，需重跑测算'),
]
for t, imp in triggers:
    print('  · ' + t)
    print('      → ' + imp)