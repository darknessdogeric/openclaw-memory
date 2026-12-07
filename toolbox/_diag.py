# -*- coding: utf-8 -*-
import os, hashlib
p = "D:/B166ER-openclaw/workspace/toolbox/selfcheck.py"
print('exists', os.path.exists(p))
raw = open(p,'rb').read()
print('size', len(raw), 'sha1', hashlib.sha1(raw).hexdigest()[:12])
t = raw.decode('utf-8')
lines = t.split(chr(10))
print('lines', len(lines))
for i in range(2600, min(2620, len(lines))):
    print('L%d: %s' % (i+1, lines[i][:130]))
print('--- search mangled bytes literal ---
for i, line in enumerate(lines, 1):
    if 'startswith(b' in line:
        print('L%d: %s' % (i, line.strip()[:120]))