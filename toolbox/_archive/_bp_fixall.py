import io, sys, re
sys.stdout.reconfigure(encoding='utf-8')
base = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\'
files = ['_bp_p1.py','_bp_p2.py','_bp_p3.py','_bp_p4.py','_bp_p5.py','_bp_p6.py','_bp_p7.py','_bp_p8.py','_bp_p9.py']
fixed = 0
for fn in files:
    p = base + fn
    lines = io.open(p, encoding='utf-8').read().split(chr(10))
    ch = False
    for i, l in enumerate(lines):
        s = l.strip()
        if s.startswith('r = note(ws, r, "') and not s.endswith('")'):
            # 取开头引号之后、最后台括号之前的内容
            k0 = s.index('"')
            k1 = s.rindex(')')
            inner = s[k0+1:k1].strip()
            if inner.endswith(chr(39)):
                inner = inner[:-1]
            lines[i] = 'r = note(ws, r, "' + inner + '")'
            ch = True
            fixed += 1
            print('  fixed %s line %d' % (fn, i+1))
    if ch:
        io.open(p, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))
print('total fixed', fixed)