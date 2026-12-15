# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
T = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_wip\\wave_remark_deck'
out = []
for f in sorted(glob.glob(os.path.join(T, '*.py'))):
    t = io.open(f, encoding='utf-8', errors='replace').read()
    if 'playwright' in t or 'screenshot' in t or '9x16' in t or 'make_infographic' in f:
        out.append(f + ' :: ' + str(len(t)))
        for ln in t.split(chr(10))[:14]:
            out.append('   ' + ln.strip()[:120])
io.open(os.path.join(T, 'render_candidates.txt'), 'w', encoding='utf-8').write(chr(10).join(out))
print('candidates written')
