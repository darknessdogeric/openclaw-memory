import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
print('=== 关键数字自测 ===')
must = [
  ('采用包价含年配额 150 万 AIP', '150 万 AIP'),
  ('包价 9 万元', '9 万元'),
  ('回本 2029', '2029 年回本'),
  ('用量 30% 推至 2030', '2030 年'),
  ('单价 0.15-0.40', '0.15 元到 0.40 元'),
  ('预警 48 万', '48 万元'),
  ('硬退出 72 万', '72 万元'),
  ('单店均间 145', '145 间'),
  ('第三级孵化', '第三级 国家文旅'),
  ('等保云租户分别定级', '作为云租户分别定级'),
  ('内部版不适用', '不适用生成式 AI 服务管理办法'),
  ('硬退出机制', '硬退出机制'),
]
for k, v in must:
    print('  %-30s %s' % (k, 'OK' if v in t else 'MISS'))
print()
print('=== 不应出现的错口径 ===')
bad = ['480 万', '0.66 年', '103 家', '单店均间 132']
for b in bad:
    print('  %-24s %s' % (b, 'FOUND (bad)' if b in t else 'clean'))
print()
print('=== 字数', len(t))