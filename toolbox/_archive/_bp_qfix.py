import io, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\'
for fn in ['_bp_p2.py','_bp_p3.py','_bp_p4.py','_bp_p5.py','_bp_p6.py','_bp_p7.py','_bp_p8.py','_bp_p9.py','build_bp_model_v1.py']:
    p = base + fn
    lines = io.open(p, encoding='utf-8').read().split(chr(10))
    hit = 0
    for i, l in enumerate(lines):
        if chr(0x201C) in l or chr(0x201D) in l:
            lines[i] = l.replace(chr(0x201C), chr(39)).replace(chr(0x201D), chr(39))
            hit += 1
            print('  %s line %d fixed' % (fn, i+1))
    if hit:
        io.open(p, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))