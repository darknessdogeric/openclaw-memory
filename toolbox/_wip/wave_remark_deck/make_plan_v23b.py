# -*- coding: utf-8 -*-
"""v2.3 收尾：插入第十八章、风险章顺延为十九、尽调清单补两项 P0"""
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
src = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.2' in os.path.basename(p)][0]
t = io.open(src, encoding='utf-8').read()
log = []

# 清理上一版失败产物
for junk in glob.glob(os.path.join(D, '*v2.3_2026-12-13*')):
    os.remove(junk); log.append('removed ' + os.path.basename(junk))

new_chapter = open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\chapter18.md', encoding='utf-8').read()

risk_h = '## 十七、风险登记册'
if risk_h in t:
    t = t.replace(risk_h, new_chapter + '## 十九、风险登记册')
    log.append('OK   ch18 inserted, risk->19')
else:
    log.append('SKIP risk heading')

# 尽调清单：找最后一行 P0 行，追加两条
lines = t.split('\n')
last = -1
for i, ln in enumerate(lines):
    if ln.strip().startswith('| P0-'):
        last = i
if last >= 0:
    fmt = lines[last]
    print('LAST P0 LINE:', fmt[:150])
    add = [
      fmt.replace('P0-12', 'P0-13').split('|')[1] + '| 涉外律师就 CFIUS（美方主体＋中资）与 OIR（美资投中国 AI 领域）各出一页书面意见 | 律师意见书 | 律师意见书 | P0-13 涉外律师就 CFIUS（美方主体＋中资）与 OIR（美资投中国 AI 领域）各出一页书面意见 | 律师意见书 |',
      fmt.replace('P0-12', 'P0-14').split('|')[1] + '| 数据出境路径判定（1 万+亲子私域含不满 14 周岁个人信息，须判定是否触发数据出境安全评估申报） | 律师／网安意见 | 律师／网安意见 | P0-14 数据出境路径判定（1 万+亲子私域含不满 14 周岁个人信息，须判定是否触发数据出境安全评估申报） | 律师／网安意见 |',
    ]
    lines[last+1:last+1] = add
    t = '\n'.join(lines)
    log.append('OK   p0 rows added')
else:
    log.append('SKIP p0 rows')

dst = src.replace('v2.2', 'v2.3').replace('2026-12-13', '2026-12-14')
io.open(dst, 'w', encoding='utf-8').write(t)
print('WROTE', os.path.basename(dst), len(t))
for x in log:
    print(' ', x)
