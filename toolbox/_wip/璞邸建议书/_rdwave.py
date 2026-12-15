# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
D = 'D:/产业发展部/供应商/波浪新文化'
F = '波浪新文化纳入新零售_定位与切入方案_v1.1_2026-12-14.md'
t = io.open(os.path.join(D, F), encoding='utf-8').read()
print('=== 波浪方案全文 %d 字符 ===' % len(t))
print(t)
