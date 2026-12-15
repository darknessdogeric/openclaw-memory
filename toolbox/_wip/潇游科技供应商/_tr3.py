# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
D = KB + '/02_项目/闲置资产盘活_可合作酒店'
for f in sorted(os.listdir(D)):
    p = os.path.join(D, f)
    if not os.path.isfile(p) or not f.endswith('.md'): continue
    t = io.open(p, encoding='utf-8').read()
    print('=== %s (%d 字符) ===' % (f, len(t)))
    lines = t.split('\n')
    print('--- 目录 ---')
    n=0
    for l in lines:
        if re.match(r'^#{1,3} ', l):
            print('  ', l[:100]); n+=1
            if n>26: break
    print('--- 含 新中体 的行 ---')
    for i,l in enumerate(lines,1):
        if '新中体' in l:
            print('  L%d %s' % (i, l.strip()[:230]))
    print()
