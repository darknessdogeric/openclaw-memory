import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
lines = io.open(md, encoding='utf-8').read().split(chr(10))
start = None
for i, l in enumerate(lines):
    if l.startswith('九、风险与应对'):
        start = i
        break
for i in range(start, min(start + 22, len(lines))):
    print('%4d %s' % (i+1, lines[i][:170]))