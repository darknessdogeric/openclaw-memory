import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
bad = '4e0d等于 2027 年全部投入'
good = '不等于 2027 年全部投入'
if bad in t:
    t = t.replace(bad, good, 1)
    print('fixed escape')
else:
    print('not found')
io.open(md, 'w', encoding='utf-8', newline=chr(10)).write(t)
print()
for i, l in enumerate(t.split(chr(10))):
    if '五个场景应用构成' in l:
        print('%4d %s' % (i+1, l.strip()[:260]))