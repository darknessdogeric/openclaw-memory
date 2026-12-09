import io, sys, ast
sys.stdout.reconfigure(encoding='utf-8')
base = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\'
parts = ['_bp_p1.py', '_bp_p2.py', '_bp_p3.py', '_bp_p4.py', '_bp_p5.py', '_bp_p6.py', '_bp_p7.py', '_bp_p8.py', '_bp_p9.py']
out = []
for i, p in enumerate(parts, 1):
    t = io.open(base + p, encoding='utf-8').read()
    t = t.replace(chr(0x201C), chr(39)).replace(chr(0x201D), chr(39))
    if i < len(parts):
        t = t.replace('# __P%d__' % i, '')
    out.append(t)
code = chr(10).join(out)
ast.parse(code)
print('merged lines', len(code.split(chr(10))))
io.open(base + 'build_bp_model_v1.py', 'w', encoding='utf-8', newline=chr(10)).write(code)
print('written')