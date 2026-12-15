# -*- coding: utf-8 -*-
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
print('=== 02_项目 下含 场景营造 的目录 ===')
for d in os.listdir(KB + '/02_项目'):
    if '场景' in d or '供应商' in d or '网关' in d:
        print('  [%s]' % d)
print()
print('=== 02_项目 全部子目录 ===')
for d in sorted(os.listdir(KB + '/02_项目')):
    print('  ', d)
print()
print('=== 找 候选供应商实力排序 ===')
for root, dirs, fs in os.walk(KB):
    for f in fs:
        if '候选供应商' in f:
            print('  ', os.path.join(root, f).replace(KB+'/',''))
