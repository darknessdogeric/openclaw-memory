import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
t = io.open(md, encoding='utf-8').read()
for i, l in enumerate(t.split(chr(10))):
    if '|人力' in l or '5 个岗位' in l or '岗位缺口' in l:
        print('%4d %s' % (i+1, l.strip()[:230]))