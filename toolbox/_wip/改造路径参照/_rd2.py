# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
G = 'D:/产业发展部/旗下酒店/国堰宾馆'
Z = 'D:/产业发展部/旗下酒店/总府皇冠假日酒店'

def lines_between(path, start_pat, end_pat, maxline=260):
    t = io.open(path, encoding='utf-8').read().split('\n')
    on = False
    for i, l in enumerate(t, 1):
        if re.search(start_pat, l):
            on = True
            print('  L%-4d %s' % (i, l.strip()[:maxline]))
            continue
        if on:
            if re.search(end_pat, l):
                break
            if l.strip():
                print('  L%-4d %s' % (i, l.strip()[:maxline]))

print('=== 国堰复盘：工作历程（五阶段） ===')
lines_between(G + '/改造报告交付/2026-11-22_国堰项目全面工作复盘_v1.0.md',
               r'^二、工作历程', r'^三、口径与数据')
print()
print('=== 国堰复盘：失误与根因（八条） ===')
lines_between(G + '/改造报告交付/2026-11-22_国堰项目全面工作复盘_v1.0.md',
               r'^四、失误与根因', r'^五、已形成')
print()
print('=== 国堰复盘：成果体系 ===')
lines_between(G + '/改造报告交付/2026-11-22_国堰项目全面工作复盘_v1.0.md',
               r'^五、已形成', r'^六、待决')
