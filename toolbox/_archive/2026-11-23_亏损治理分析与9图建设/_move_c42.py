# -*- coding: utf-8 -*-
"""把 C42 块移出 run()，放到 C41 之后、def run() 之前（模块级，缩进 0）"""
import io, os, sys, py_compile, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SC = os.path.join(WS, 'toolbox', 'selfcheck.py')
L = open(SC, encoding='utf-8').read().split('\n')

i_c42 = next((i for i, l in enumerate(L) if l.startswith('# ---------------- C42')), None)
i_run = next((i for i, l in enumerate(L) if l.startswith('def run(as_json=False):')), None)
print('C42 起始行:', i_c42, ' def run 行:', i_run)
if i_c42 is None or i_run is None:
    print('!! 定位失败'); sys.exit(1)

# C42 块终点：块内最后一个 return 行
i_end = i_c42
for i in range(i_c42, len(L)):
    if L[i].startswith('    return True, "亏损治理与经营综合分析能力完整'):
        i_end = i
        break
print('C42 块范围:', i_c42, '-', i_end)
block = L[i_c42:i_end + 1]

# 从原位移除（含其后紧跟的空行）
rest = L[:i_c42] + L[i_end + 1:]
while len(rest) > i_c42 and rest[i_c42].strip() == '' and i_c42 < len(rest) and rest[i_c42].strip() == '':
    break

# 找到新插入点（def run 之前）
i_run2 = next((i for i, l in enumerate(rest) if l.startswith('def run(as_json=False):')), None)
new = rest[:i_run2] + block + ['', ''] + rest[i_run2:]
open(SC, 'w', encoding='utf-8').write('\n'.join(new))
print('C42 已移至模块级，插入行:', i_run2)

try:
    py_compile.compile(SC, doraise=True)
    print('语法检查: OK')
except Exception as e:
    print('语法检查失败:', str(e)[:200])
    sys.exit(1)

r = subprocess.run([sys.executable, SC], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
print('')
print('\n'.join((r.stdout or '').split('\n')[-12:]))
if r.stderr:
    print('STDERR:', r.stderr[-400:])
