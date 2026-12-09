import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
t = io.open(md, encoding='utf-8').read()
print('=== 正文关键数字自测 ===')
nums = [
    ('底座一次性建设 26 万', '26 万元'),
    ('肠一期建设 34 万', '34 万元'),
    ('运行类 20 万', '20 万元'),
    ('合计 80 万', '合计 80 万元'),
    ('口径一 0/44/237', '0 万元，2028 年 44 万元，2029 年 237 万元'),
    ('口径二 34.4/266.4/602.8', '34.4 万元，2028 年 266.4 万元，2029 年 602.8 万元'),
    ('覆盖倍数', '0.43、3.33、7.54'),
    ('三年累计', '903.6 万元对 240 万元，覆盖 3.77 倍'),
]
for k, v in nums:
    print('  %-26s %s' % (k, 'OK' if v in t else 'MISS'))
print()
print('=== 不应出现的错误口径 ===')
bad = ['不重复列支本地大模型', '由集团 AI 与数据中台模块建设与列支，不在本项目']
for b in bad:
    print('  %-42s %s' % (b[:40], 'FOUND (bad)' if b in t else 'clean'))
print()
print('=== 关键语句 ===')
must = ['没有一套自持', '从零建设', '不训通用大模型', '不自持服务器', '最小可用底座', '当前无人运营', '新增编制']
for m in must:
    print('  %-22s %s' % (m, 'OK' if m in t else 'MISS'))