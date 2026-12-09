# -*- coding: utf-8 -*-
"""内部免费的真实成本与免费配额设计"""
import sys
sys.stdout.reconfigure(encoding='utf-8')

COST_AIP = 0.07
PRICE_INT = 0.15

print('=' * 80)
print('内部免费的真实成本（按年用量万 AIP 计）')
print('=' * 80)
print('%-8s %10s %12s %12s %14s %14s' % ('年份', '免费用量', '变动成本', '内部结算价', '若收费则收入', '净损失'))
INT_FREE = {2027: 400, 2028: 900, 2029: 1400, 2030: 1800, 2031: 2100, 2032: 2400}
for y in sorted(INT_FREE):
    u = INT_FREE[y]
    cost = u * COST_AIP
    at_int = u * PRICE_INT
    print('%-8d %10d %12.1f %12.1f %14.1f %14.1f' % (y, u, cost, at_int, at_int, at_int - cost))
print()
print('  单位：万元。免费用量按 0.07 元/AIP 变动成本计，内部结算价 0.15 元/AIP。')
print('  2027 年免费 400 万 AIP：真实变动成本 28 万元，若收费可得 60 万元。')
print()
print('=' * 80)
print('免费验证期的正确设计：免费定额制，而非免费时间制')
print('=' * 80)
quotas = [
    ('集团总部试用者', 12, 30, 80),
    ('一个业务部门', 6, 15, 40),
    ('单个个人高频使用者', 2, 5, 15),
]
for k, lo, mid, hi in quotas:
    print('  %-20s 月度免费配额 %4d–%4d–%4d 万 AIP，超额转计费' % (k, lo, mid, hi))
print()
print('  每年重新预算配额；配额用完下年自动转计费与下年度预算重新谈定。')
print('  不采用「免费按时间制」：验证期无法定期结束，内部免费会无限累积，且免费期内无法测算真实需求，便于后续收费设价。')