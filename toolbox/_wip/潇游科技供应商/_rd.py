# -*- coding: utf-8 -*-
import io, sys, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = 'D:/B166ER-openclaw/workspace/toolbox/_wip/潇游科技供应商/潇游科技宣传册.extract.txt'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')
print('总行数', len(lines), '字符', len(t))
print('='*60)
# 打印前 400 行（非空行）
cnt = 0
for i, l in enumerate(lines, 1):
    s = l.strip()
    if not s: continue
    cnt += 1
    if cnt > 420: 
        print('... (截断)')
        break
    print('%04d| %s' % (i, s[:230]))
