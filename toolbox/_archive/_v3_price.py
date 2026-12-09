import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
p = os.path.join(kb, '2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md')
lines = io.open(p, encoding='utf-8').read().split(chr(10))
for i in range(222, 262):
    if i < len(lines):
        print('%4d %s' % (i+1, lines[i][:215]))
print()
print('=== §十一 预算口径 ===')
for i in range(399, 425):
    if i < len(lines):
        print('%4d %s' % (i+1, lines[i][:215]))