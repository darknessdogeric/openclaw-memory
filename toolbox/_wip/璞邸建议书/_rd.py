# -*- coding: utf-8 -*-
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
t = io.open('D:/B166ER-openclaw/workspace/toolbox/_wip/璞邸建议书/璞邸建议书.extract.txt', encoding='utf-8').read()
for i, l in enumerate(t.split('\n'), 1):
    if l.strip():
        print('%03d %s' % (i, l[:250]))
