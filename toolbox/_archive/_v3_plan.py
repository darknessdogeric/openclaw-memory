import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
files = ['2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md']
for f in files:
    p = os.path.join(kb, f)
    print('exists', f, os.path.exists(p))
    if os.path.exists(p):
        t = io.open(p, encoding='utf-8').read()
        print('len', len(t))
        lines = t.split(chr(10))
        for i, l in enumerate(lines):
            if re.search(r'算力|微调|基座|模型|推理|万元|预算|总额|人力', l):
                print('%4d %s' % (i+1, l.strip()[:180]))