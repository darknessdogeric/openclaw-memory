# -*- coding: utf-8 -*-
import io, sys, os, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/供应商/潇游科技'
F = '潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14'
p = os.path.join(D, F + '.md')
lines = io.open(p, encoding='utf-8').read().split('\n')
out = []
added = 0
for l in lines:
    out.append(l)
    if l.startswith('| **金牛区营门口华龙酒店**'):
        out.append('| 熊猫专列锦绣天府号沿线目的地 | 对外承运，客流动线与时刻受中铁成都局主导 | 「文化 IP ＋ 运动场景」模型与专列文化 IP 运营同构；可做「车上内容—目的地场景」组合 | 中（机制约束强，须先划清结算主体） |')
        added += 1
io.open(p, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('候选池插入行数:', added)

# 重出 DOCX
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
r = subprocess.run([PY, 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py',
                    os.path.join(D, F + '.md'), os.path.join(D, F + '.docx')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()[:200])

# 索引同步补熊猫专列行
IP = os.path.join(D, '00_潇游科技_文件索引.md')
it = io.open(IP, encoding='utf-8').read()
if '熊猫专列' not in it:
    OLD = '| 金牛区营门口华龙酒店 | 室内嵌小体量可行，但客流基数薄，宜作「场景促客房」 | 中低 |'
    NEW = OLD + '\n| 熊猫专列锦绣天府号沿线目的地 | 「文化 IP ＋ 运动场景」与专列文化 IP 运营同构；机制约束强 | 中 |'
    if OLD in it:
        it = it.replace(OLD, NEW)
        io.open(IP, 'w', encoding='utf-8', newline='\n').write(it)
        print('索引已补熊猫专列')
    else:
        print('索引未命中锚点')
else:
    print('索引已含熊猫专列')
