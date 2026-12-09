import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
p = os.path.join(kb, '2026-11-21_安逸集团企业级AI平台项目立项报告_v3.0.md')
lines = io.open(p, encoding='utf-8').read().split(chr(10))
print('--- 风险表 ---')
for i in range(298, 316):
    if i < len(lines):
        print('%4d %s' % (i+1, lines[i][:200]))