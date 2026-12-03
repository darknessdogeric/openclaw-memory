# -*- coding: utf-8 -*-
"""修复星级符号损坏 ＋ 校验今日新建文件全部清零 ＋ 复跑自检"""
import io, os, sys, re, glob, subprocess, time
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
BAD = '\ufffd'
F = os.path.join(KB, '00_全域商业市场认知', '01_酒店行业',
                 'STR西南市场与四川区域读数_2025基准_2026-11-24.md')

# ---------- 1. 修复 ----------
t = open(F, encoding='utf-8', errors='replace').read()
before = t.count(BAD)
t2 = re.sub(BAD + '+', '\u2605', t)          # 连续损坏块 -> 单颗星
open(F, 'w', encoding='utf-8').write(t2)
after = open(F, encoding='utf-8', errors='replace').read().count(BAD)
print('修复: %s  U+FFFD %d -> %d' % (os.path.basename(F), before, after))
for i, l in enumerate(open(F, encoding='utf-8').read().split('\n')):
    if '\u2605' in l:
        print('  L%-4d %s' % (i + 1, l.strip()[:200]))

# ---------- 2. 校验今日新建文件 ----------
print('')
print('今日（11-24）新建文件 U+FFFD 校验：')
CUT = time.time() - 36 * 3600
bad = []
for md in glob.glob(os.path.join(KB, '**', '*.md'), recursive=True):
    try:
        if os.path.getmtime(md) < CUT:
            continue
        s = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    n = s.count(BAD)
    if n:
        bad.append((md, n))
for md, n in bad:
    print('  !! %s  x%d' % (os.path.relpath(md, KB), n))
print('  命中 %d 个' % len(bad))

# ---------- 3. 归档本次脚本 ----------
import shutil
ARC = os.path.join(WS, 'toolbox', '_archive', '2026-11-24_安逸每房收益测算')
os.makedirs(ARC, exist_ok=True)
for f in ('_find_fffd.py', '_fffd_mine.py'):
    p = os.path.join(WS, 'toolbox', f)
    if os.path.exists(p):
        shutil.move(p, ARC)
print('\n脚本已归档')

# ---------- 4. 复跑自检 ----------
r = subprocess.run([sys.executable, os.path.join(WS, 'toolbox', 'selfcheck.py')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
lines = (r.stdout or '').split('\n')
print('\n'.join(lines[-4:]))
fails = [l for l in lines if 'FAIL' in l]
for l in fails:
    print('  ' + l.strip()[:150])
