import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
gen = os.path.join(ROOT, 'toolbox', '_archive', 'build_ahl_2027_model_v3.py')
t = io.open(gen, encoding='utf-8').read()
for i, l in enumerate(t.split(chr(10))):
    if '人力' in l and ('核心小组' in l or '平台架构' in l):
        print('%4d %s' % (i+1, l.strip()[:250]))