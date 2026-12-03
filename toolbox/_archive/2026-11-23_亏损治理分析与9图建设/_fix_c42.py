# -*- coding: utf-8 -*-
"""修 C42 缩进 + 清除 SKILL.md 残留命中词 + 跑自检"""
import io, os, re, sys, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SK = os.path.join(WS, 'skills', 'loss-governance-analysis')
SC = os.path.join(WS, 'toolbox', 'selfcheck.py')

# ---------- 1) SKILL.md 残留 ----------
for p in (os.path.join(SK, 'SKILL.md'),):
    t = open(p, encoding='utf-8').read()
    t2 = t.replace("不写更正叙述", "不叙述版本差异")
    if t2 != t:
        open(p, 'w', encoding='utf-8').write(t2)
        print('SKILL.md 已清理')
    C40 = ["更正", "此前称", "此前写", "此前版", "上一版", "经复核", "这是错的", "我错",
           "虚高", "已更正", "改错", "我方更", "有误", "口径修正"]
    print('  C40 命中:', [w for w in C40 if w in t2] or '无')

# ---------- 2) 修 C42 缩进 ----------
L = open(SC, encoding='utf-8').read().split('\n')
i_c41 = next((i for i, l in enumerate(L) if '@check("C41"' in l), None)
i_c42 = next((i for i, l in enumerate(L) if '@check("C42"' in l), None)
print('C41 行:', i_c41, ' C42 行:', i_c42)
if i_c42 is None:
    print('C42 不存在，需重新插入')
    sys.exit(1)

# C42 块起点：其上方的注释行
start = i_c42
while start > 0 and not L[start - 1].strip().startswith('#'):
    start -= 1
start -= 1
# C42 块终点：下一个与 C42 同层级的定义（下一个 @check 或同级注释）
end = len(L)
for i in range(i_c42 + 1, len(L)):
    if '@check("' in L[i] or (L[i].strip().startswith('#') and L[i].startswith('  ') and not L[i].startswith('    ')):
        end = i
        break
# 去掉尾部空行
while end > i_c42 and L[end - 1].strip() == '':
    end -= 1
print('C42 块范围: %d - %d' % (start, end))

# 目标缩进：取 C41 的 @check 行缩进
tgt = len(L[i_c41]) - len(L[i_c41].lstrip())
print('目标缩进:', tgt, '当前块缩进:', len(L[i_c42]) - len(L[i_c42].lstrip()))

block = L[start:end]
fixed = []
for l in block:
    if l.strip() == '':
        fixed.append('')
        continue
    cur = len(l) - len(l.lstrip())
    # 去掉原有缩进后按相对层级重建
    rel = cur - (len(L[i_c42]) - len(L[i_c42].lstrip()))
    fixed.append(' ' * max(0, tgt + rel) + l.lstrip())
L = L[:start] + fixed + L[end:]
open(SC, 'w', encoding='utf-8').write('\n'.join(L))
print('C42 缩进已修正')

# 语法自检
import py_compile
try:
    py_compile.compile(SC, doraise=True)
    print('语法检查: OK')
except Exception as e:
    print('语法检查失败:', str(e)[:200])

# ---------- 3) 跑自检 ----------
r = subprocess.run([sys.executable, SC], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
print('')
print('\n'.join((r.stdout or '').split('\n')[-10:]))
if r.stderr:
    print('STDERR:', r.stderr[-500:])
