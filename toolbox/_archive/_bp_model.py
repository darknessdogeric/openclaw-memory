# -*- coding: utf-8 -*-
"""安逸集团 TOKEN 经济：定价模式与回本测算源脚本"""
import io, sys
sys.stdout.reconfigure(encoding='utf-8')

AIP_PER_TOKEN = 10000.0
COST_AIP = 0.07
PRICE_INT = 0.15
PRICE_PARTNER = 0.30
PRICE_ECO = 0.25
COMMISSION = 0.15

print('=' * 78)
print('一、单位经济：单位价格低到无法支付人工')
print('=' * 78)
for p, label in [(COST_AIP, '变动成本'), (PRICE_INT, '内部结算价'), (PRICE_PARTNER, '合作方价'), (PRICE_ECO, '生态价')]:
    per_wan_token = p / AIP_PER_TOKEN * 100000
    print('  %-10s %.3f 元/AIP = %.6f 元/1万token = %.2f 元/100万token' % (label, p, per_wan_token / 10, per_wan_token))
print()
print('  结论：按 token 收钱在商业上不成立（价每万 token 不到 4 分钱），单位必须是「能力包」。')
print()

print('=' * 78)
print('二、四种定价模式比较（单位：万元/年）')
print('=' * 78)
USAGE = [
  ('轻资产门店（5万门店、低用量）', 120),
  ('自有直营店（单店中等用量）', 300),
  ('外部客户（业务量大）', 800),
]

def rev_pure(u):
    return u * PRICE_PARTNER

def rev_flat(u):
    quota, base = 200.0, 12.0
    return base + max(0.0, u - quota) * (PRICE_PARTNER * 0.6)

def rev_hybrid(u):
    quota, base = 150.0, 9.0
    return base + max(0.0, u - quota) * PRICE_PARTNER

def rev_cap(u):
    return 12.0

print('%-34s %8s %9s %9s %9s %9s' % ('客户分类', '用量', '纯计量', '包价', '混合', '夹四头'))
for name, u in USAGE:
    print('%-34s %8d %9.1f %9.1f %9.1f %9.1f' % (name, u, rev_pure(u), rev_flat(u), rev_hybrid(u), rev_cap(u)))
print()
print('混合方案：包价含 150 万 AIP/年配额（9 万元），超量按 0.30 元/AIP 计量；包价方案含 200 万配额且超量单价下派 40%。')
print('夹四头方案：客户只付 12 万，超出部分由平台承抵不收费——平台承抵的部分就是成本。')
print()

print('=' * 78)
print('三、六年回本测算')
print('=' * 78)
CAPEX = {2027: 80}
OPEX = {2027: 43, 2028: 45, 2029: 47, 2030: 49, 2031: 51, 2032: 53}
INT_FREE = {2027: 400, 2028: 900, 2029: 1400, 2030: 1800, 2031: 2100, 2032: 2400}
INT_PAID = {2027: 0, 2028: 200, 2029: 600, 2030: 1100, 2031: 1600, 2032: 2100}
EXT_PAID = {2027: 0, 2028: 300, 2029: 1200, 2030: 2600, 2031: 4200, 2032: 6000}

def ext_rev(u):
    return 9.0 + max(0.0, u - 150.0) * PRICE_PARTNER

def int_rev(u):
    return u * PRICE_INT

print('%-6s %7s %7s %9s %10s %10s %10s %11s' % ('年份', '建设', '运营', '内部免费', '内部计费', '对外收入', '合计', '累计净珐金'))
cum = 0.0
payback = None
for y in range(2027, 2033):
    cap = CAPEX.get(y, 0)
    op = OPEX[y]
    invest = cap + op
    ext = ext_rev(EXT_PAID[y])
    intc = int_rev(INT_PAID[y])
    tot = ext + intc
    net = tot - invest
    cum += net
    print('%-6d %7.1f %7.1f %9d %10.1f %10.1f %10.1f %11.1f' % (y, cap, op, INT_FREE[y], intc, ext, tot, cum))
    if cum >= 0 and payback is None:
        payback = y
print()
print('回本年份：', payback if payback else '未达到')