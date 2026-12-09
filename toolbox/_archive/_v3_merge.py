import io, sys, ast
sys.stdout.reconfigure(encoding='utf-8')
base = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\'
parts = ['build_ahl_2027_model_v3.py', '_v3_p2.py', '_v3_p3.py', '_v3_p4.py']
out = []
for i, p in enumerate(parts, 1):
    t = io.open(base + p, encoding='utf-8').read()
    if i < len(parts):
        t = t.replace('# __P%d__' % i, '')
    out.append(t)
code = chr(10).join(out)
io.open(base + 'build_ahl_2027_model_v3.py', 'w', encoding='utf-8', newline=chr(10)).write(code)
ast.parse(code)
print('merged lines', len(code.split(chr(10))))