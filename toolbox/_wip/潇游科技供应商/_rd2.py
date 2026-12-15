# -*- coding: utf-8 -*-
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
p = 'D:/B166ER-openclaw/workspace/toolbox/_wip/潇游科技供应商/潇游科技宣传册.extract.txt'
t = io.open(p, encoding='utf-8').read()
lines = t.split('\n')
cnt = 0
for i, l in enumerate(lines, 1):
    s = l.strip()
    if not s: continue
    cnt += 1
    if cnt <= 420: continue
    print('%04d| %s' % (i, s[:240]))
