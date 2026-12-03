# -*- coding: utf-8 -*-
import io, os, sys, json, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
os.chdir(WS)

sk = os.path.join('skills', 'xhs-budget-template-9', 'SKILL.md')
t = open(sk, encoding='utf-8').read()
print('=== SKILL.md 路径行核对 ===')
for l in t.split('\n'):
    if '产出' in l:
        print('  ' + l.strip()[:140])
        if '\t' in l or '\n' in l:
            print('  !! 含被转义破坏的制表/换行符')
print('  制表符全文命中:', t.count('\t'))

print('')
print('=== 技能层文件 ===')
for d in ('skills/loss-governance-analysis', 'skills/xhs-budget-template-9'):
    for root, ds, fs in os.walk(d):
        print('  ' + root.replace('\\', '/') + ' :: ' + ', '.join(sorted(fs)))

print('')
print('=== 注册表 ===')
rows = json.load(open(os.path.join('output', 'audit_skills', 'SKILL_REGISTRY.json'), encoding='utf-8'))
for n in ('loss-governance-analysis', 'xhs-budget-template-9'):
    e = [x for x in rows if x.get('name') == n]
    if e:
        print('  %-28s OK  desc %d 字  scripts %s' % (n, len(e[0].get('desc', '')), e[0].get('scripts')))
    else:
        print('  %-28s 缺失' % n)

print('')
print('=== 自检 ===')
r = subprocess.run([sys.executable, os.path.join('toolbox', 'selfcheck.py')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print('\n'.join((r.stdout or '').split('\n')[-5:]))
