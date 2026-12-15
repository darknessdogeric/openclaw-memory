# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
Z = 'D:/产业发展部/旗下酒店/总府皇冠假日酒店'
t = io.open(Z + '/00_总府皇冠改造项目_文件索引.md', encoding='utf-8').read()
print('(%d 字符)' % len(t))
for i, l in enumerate(t.split('\n'), 1):
    s = l.strip()
    if not s: continue
    print('  L%-4d %s' % (i, s[:240]))
