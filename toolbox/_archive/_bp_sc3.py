import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
lines = io.open(md, encoding='utf-8').read().split(chr(10))
for i, l in enumerate(lines):
    if '云租户' in l:
        print('%4d %s' % (i+1, l.strip()[:180]))