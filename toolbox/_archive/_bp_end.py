import os, io, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
folder = r'D:\\产业发展部\\项目\\集团企业级AI平台'
print('=== 主件 ===')
for f in sorted(os.listdir(folder)):
    p = os.path.join(folder, f)
    if os.path.isfile(p) and ('商业计划书' in f or '建设规划' in f):
        print('  %7d  %s' % (os.path.getsize(p), f))
print()
print('=== 归档目录 ===')
for d in sorted(os.listdir(folder)):
    p = os.path.join(folder, d)
    if os.path.isdir(p) and d.startswith('_归档'):
        print('  %s (%d 份)' % (d, len(os.listdir(p))))
print()
print('=== KB 工作源 ===')
kb = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革')
for f in sorted(os.listdir(kb)):
    if '2026-12-08' in f:
        p = os.path.join(kb, f)
        print('  %7d  %s' % (os.path.getsize(p), f))
print()
print('=== 日记 ===')
for d in ['2026-12-07','2026-12-08']:
    p = os.path.join(ROOT, 'memory', d + '.md')
    if os.path.exists(p):
        t = io.open(p, encoding='utf-8').read()
        print('  %s: %d 字, 含商业计划书=%s' % (d, len(t), '商业计划书' in t))