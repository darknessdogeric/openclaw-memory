# -*- coding: utf-8 -*-
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
BASE = 'D:/产业发展部/旗下酒店'
print('=== 旗下酒店 目录 ===')
for d in sorted(os.listdir(BASE)):
    p = os.path.join(BASE, d)
    if os.path.isdir(p):
        n = sum(len(fs) for _,_,fs in os.walk(p))
        print('  %-30s %4d 文件' % (d, n))
print()
for hotel in ['国堰宾馆', '总府皇冠假日酒店']:
    D = os.path.join(BASE, hotel)
    if not os.path.isdir(D):
        print('!! 缺目录', hotel); continue
    print('='*74)
    print('=== %s ===' % hotel)
    for root, dirs, fs in os.walk(D):
        rel = root.replace(D, '')
        depth = rel.count(os.sep)
        if depth > 1:
            dirs[:] = []
            continue
        print('  [%s]' % (rel if rel else '根'))
        for f in sorted(fs):
            fp = os.path.join(root, f)
            print('      %-88s %8d' % (f[:86], os.path.getsize(fp)))
