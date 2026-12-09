import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
p = os.path.join(kb, '2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md')
t = io.open(p, encoding='utf-8').read()
lines = t.split(chr(10))
print('=== 编制与人力口径相关行 ===')
for i, l in enumerate(lines):
    if re.search(r'新增编制|不新增编制|部门人力成本|人力成本', l):
        print('%4d %s' % (i+1, l.strip()[:200]))
print()
print('=== AI-RMS 请示人力口径 ===')
for i, l in enumerate(lines):
    if '126' in l and '人力' in l:
        print('%4d %s' % (i+1, l.strip()[:200]))