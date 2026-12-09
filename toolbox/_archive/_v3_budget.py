import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
p = os.path.join(kb, '2026-11-21_安逸集团企业级AI平台项目立项报告_v3.0.md')
print('exists', os.path.exists(p))
t = io.open(p, encoding='utf-8').read()
lines = t.split(chr(10))
print('len', len(lines))
for i, l in enumerate(lines):
    if re.search(r'43\.5|151|277|914|万元|预算|算力|微调|底座|模块', l):
        print('%4d %s' % (i+1, l.strip()[:200]))