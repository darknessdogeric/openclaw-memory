# -*- coding: utf-8 -*-
"""v2.3：尽调清单补两项 P0（自适应列表/表格两种版式）"""
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
src = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
t = io.open(src, encoding='utf-8').read()
lines = t.split('\n')
idx = [i for i, ln in enumerate(lines) if 'P0-' in ln]
print('P0 lines:', len(idx))
for i in idx[:3]:
    print('  SAMPLE:', lines[i][:120])
if not idx:
    print('NO P0 LINES')
else:
    last = idx[-1]
    sample = lines[last]
    if sample.strip().startswith('|'):
        cells = [c.strip() for c in sample.strip().strip('|').split('|')]
        ncol = len(cells)
        def row(no, what, evid):
            base = ['P0-' + no, what, evid, '待补', '平台法务']
            base = (base + [''] * ncol)[:ncol]
            return '| ' + ' | '.join(base) + ' |'
        add = [row('13', '涉外律师就 CFIUS（美方主体＋中资）与 OIR（美资投中国 AI 领域）各出一页书面意见', '律师意见书'),
               row('14', '数据出境路径判定（1 万+亲子私域含不满 14 周岁个人信息，须判定是否触发数据出境安全评估申报）', '律师／网安意见')]
    else:
        add = ['- P0-13 涉外律师就 CFIUS（美方主体＋中资）与 OIR（美资投中国 AI 领域）各出一页书面意见（凭据：律师意见书）',
               '- P0-14 数据出境路径判定（1 万+亲子私域含不满 14 周岁个人信息，须判定是否触发数据出境安全评估申报）（凭据：律师／网安意见）']
    lines[last+1:last+1] = add
    t = '\n'.join(lines)
    io.open(src, 'w', encoding='utf-8').write(t)
    print('ADDED', len(add), 'rows')
