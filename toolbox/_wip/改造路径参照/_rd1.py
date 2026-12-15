# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
G = 'D:/产业发展部/旗下酒店/国堰宾馆'
Z = 'D:/产业发展部/旗下酒店/总府皇冠假日酒店'

def skeleton(path, label, maxline=200, only_head=False):
    print('='*74)
    print('=== %s ===' % label)
    if not os.path.exists(path):
        print('  缺失:', path); return
    t = io.open(path, encoding='utf-8').read()
    print('  (%d 字符)' % len(t))
    if only_head:
        for i, l in enumerate(t.split('\n'), 1):
            s = l.strip()
            if not s or s.startswith('|'): continue
            print('  L%-4d %s' % (i, s[:maxline]))
    else:
        for i, l in enumerate(t.split('\n'), 1):
            s = l.strip()
            if not s: continue
            if s.startswith('|'):
                continue
            print('  L%-4d %s' % (i, s[:maxline]))

skeleton(G + '/改造报告交付/2026-11-22_国堰项目全面工作复盘_v1.0.md', '国堰 · 全面工作复盘 v1.0')
skeleton(Z + '/00_总府皇冠改造项目_续接说明.md', '总府皇冠 · 续接说明')
