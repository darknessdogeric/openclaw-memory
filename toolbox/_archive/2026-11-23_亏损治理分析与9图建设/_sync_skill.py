# -*- coding: utf-8 -*-
"""同步 KB + 重建技能注册表 + 取出 selfcheck 断言定义格式"""
import io, os, re, sys, shutil, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SK = os.path.join(WS, 'skills', 'loss-governance-analysis')
KB = os.path.join(WS, 'anyi-ops-kb', '04_方法论')
os.makedirs(KB, exist_ok=True)

# 1) KB 正本
src = os.path.join(SK, 'references', '分析模版.md')
dst = os.path.join(KB, '企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md')
shutil.copy2(src, dst)
print('KB 正本 ->', os.path.basename(dst), os.path.getsize(dst), 'B')

# 2) 重建技能注册表
bld = os.path.join(WS, 'skills', 'skill-registry-builder', 'scripts', 'build_skill_registry.py')
r = subprocess.run([sys.executable, bld], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
print('注册表构建:', (r.stdout or '').strip()[-500:])
if r.stderr:
    print('  STDERR:', r.stderr[-300:])

# 3) 取 selfcheck 断言定义格式（找 C38 / C40 附近）
sc = os.path.join(WS, 'toolbox', 'selfcheck.py')
t = open(sc, encoding='utf-8', errors='replace').read()
L = t.split('\n')
print('')
print('=== selfcheck 断言定义样例 ===')
ids = [i for i, l in enumerate(L) if re.search(r'["\']id["\']\s*:\s*["\']C\d+["\']', l)]
print('断言定义行数:', len(ids))
if ids:
    a = ids[-1]
    for l in L[max(0, a - 6): a + 26]:
        print('  ' + l[:176])
# 找最大编号
allids = re.findall(r'["\']id["\']\s*:\s*["\']C(\d+)["\']', t)
if allids:
    print('')
    print('现有最大断言编号: C' + str(max(int(x) for x in allids)))
