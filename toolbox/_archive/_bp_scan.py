import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
print('=== 残留的转义残留检查 ===')
bad = re.findall(r'\\u[0-9a-fA-F]{4}', t)
print('\\uXXXX 存在 =', len(bad), bad[:10])
odd = re.findall(r'[一-鿿][0-9]{1,2}[一-鿿]', t)
print('中文中的数字乱入 =', len(odd), odd[:10])
print()
for i, l in enumerate(t.split(chr(10))):
    if '五个场景应用构成' in l:
        print('%4d %s' % (i+1, l.strip()[:300]))
        break