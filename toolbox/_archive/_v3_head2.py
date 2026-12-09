import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
p = os.path.join(kb, '2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md')
lines = io.open(p, encoding='utf-8').read().split(chr(10))
print('--- line 68 完整 ---')
print(lines[67])
print()
print('--- 立项报告 v3.0 人力与编制行 ---')
p2 = os.path.join(kb, '2026-11-21_安逸集团企业级AI平台项目立项报告_v3.0.md')
l2 = io.open(p2, encoding='utf-8').read().split(chr(10))
for i in range(178, 200):
    print('%4d %s' % (i+1, l2[i][:210]))
print()
for i, l in enumerate(l2):
    if re.search(r'编制|人力成本 84|4 人小组|4人小组', l):
        print('%4d %s' % (i+1, l.strip()[:190]))