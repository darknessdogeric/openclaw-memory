# -*- coding: utf-8 -*-
"""v2.3 收尾：14.3 补两项 P0 → 生成 docx → 写排版属性 → 渲染复检"""
import sys, io, os, glob, re, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
md = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
dx = md[:-3] + '.docx'
t = io.open(md, encoding='utf-8').read()
lines = t.split('\n')

h = [i for i, ln in enumerate(lines) if ln.startswith('### 14.3')]
if h:
    start = h[0]
    nums = [i for i, ln in enumerate(lines) if i > start and re.match(r'^\d+\. ', ln)]
    if nums:
        last = nums[-1]
        print('last 14.3 item:', lines[last][:90])
        add = ['24. 涉外律师就 CFIUS（美方主体＋中资）与 OIR（美资投中国 AI 领域）各出一页书面意见——**不解决则交易结构本身可能违法**（P0）',
               '25. 数据出境路径判定：1 万+亲子私域含不满 14 周岁个人信息，须判定是否触发数据出境安全评估申报（法定动作不是签标准合同）（P0）']
        lines[last+1:last+1] = add
        t = '\n'.join(lines)
        io.open(md, 'w', encoding='utf-8').write(t)
        print('ADDED 2 items')
    else:
        print('no numbered items after 14.3')
else:
    print('14.3 heading not found')

subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
print('docx', os.path.getsize(dx))
tmp = tempfile.mkdtemp(prefix='qa23_')
shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py', os.path.join(tmp, 'plan.docx')])
shutil.rmtree(tmp, ignore_errors=True)
