# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
D = KB + '/02_项目/体旅融合'
for f in sorted(os.listdir(D)):
    p = os.path.join(D, f)
    if not os.path.isfile(p): continue
    t = io.open(p, encoding='utf-8').read()
    print('=== %s (%d 字符) ===' % (f, len(t)))
    lines = t.split('\n')
    print('--- 目录 ---')
    n = 0
    for l in lines:
        if re.match(r'^#{1,3} ', l):
            print('  ', l[:100]); n += 1
            if n > 40: break
    print('--- 前 26 行 ---')
    c = 0
    for l in lines:
        if l.strip():
            print('  ', l.strip()[:190]); c += 1
            if c >= 26: break
    print()
