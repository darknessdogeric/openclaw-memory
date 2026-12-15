# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
G = 'D:/产业发展部/旗下酒店/国堰宾馆/改造报告交付'
Z = 'D:/产业发展部/旗下酒店/总府皇冠假日酒店/改造报告交付'

def sk(path, label, maxlen=110):
    print('='*72)
    print('=== %s ===' % label)
    if not os.path.exists(path):
        print('  缺:', path); return
    t = io.open(path, encoding='utf-8').read()
    print('  (%d 字符)' % len(t))
    n = 0
    for i, l in enumerate(t.split('\n'), 1):
        s = l.strip()
        if not s: continue
        if re.match(r'^#{1,3} ', s):
            print('  L%-5d %s' % (i, s[:maxlen])); n += 1
    print('  --- 标题 %d ---' % n)

sk(G + '/都江堰国堰宾馆文创改造项目立项报告_v3.10_2026-11-08.md', '国堰 · 立项报告 v3.10')
sk(Z + '/总府皇冠假日改造方案_v32.0_2026-11-29.md', '总府 · 改造方案 v32.0')
sk(Z + '/总府皇冠改造_可行性研究报告_v31.0_2026-11-29.md', '总府 · 可研报告 v31.0')
