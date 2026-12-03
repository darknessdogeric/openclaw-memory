# -*- coding: utf-8 -*-
"""1) 修 selfcheck.py 缩进  2) 模版补方法出处  3) 跑自检"""
import io, os, sys, py_compile, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SC = os.path.join(WS, 'toolbox', 'selfcheck.py')
SK = os.path.join(WS, 'skills', 'loss-governance-analysis')
KBF = os.path.join(WS, 'anyi-ops-kb', '04_方法论', '企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md')

# ---------- 1) 修 run() 函数体缩进 ----------
L = open(SC, encoding='utf-8').read().split('\n')
i = next((k for k, l in enumerate(L) if l.startswith('  for c in CHECKS:')), None)
print('run() 体起始行:', i)
if i is None:
    print('!! 未找到 for c in CHECKS')
else:
    for k in range(i, len(L)):
        if L[k].strip():
            L[k] = '  ' + L[k]
    open(SC, 'w', encoding='utf-8').write('\n'.join(L))
    print('run() 体已整体右移 2 空格')
try:
    py_compile.compile(SC, doraise=True)
    print('语法检查: OK')
except Exception as e:
    print('语法检查失败:', str(e)[:200])

# ---------- 2) 模版补方法出处 ----------
SRC = '''
---

## 九、方法出处

| 本办法的做法 | 行业通用口径 | 用途 |
|---|---|---|
| 第五段"资不抵债先止血、不进改造讨论" | 战略亏损治理的通行次序：**先止血、再造血、后上位**；资不抵债主体以止血与处置为先 | 决定处置方向与投入次序 |
| 第三段五杠杆 | 杜邦式分解的酒店版：**量（OCC）× 价（ADR）→ 收入 → 成本 → 利润 → 资产效率**，本表按集团管理需要拆为收入／成本／资产效率／现金／杠杆五组 | 定位亏损落在哪一层 |
| 第三段 L1 量价判读 | 收益管理的量价分解：**OCC 反映需求、ADR 反映价格**，两者同降才是市场性下滑 | 区分需求问题与价格问题 |
| 第四段第二层 | 竞争群对标法（同一市场的同档次样本均值），以 RGI 类相对指标衡量 | 区分周期亏与能力亏 |
| 第四段第三层第三条 | 资源禀赋可逆性：位置、资源、品牌、客源四项 | 区分可逆亏与结构性亏 |
| 第五段 S01–S12 | 存量资产处置的轻重分离路径：出租、盘活转让、关停清算、破产重整、人资分离 | 决定退出还是保留 |
| 第三段 L2 人工成本占比 | 单店经营诊断指标体系：RevPAR、GOP 率、人工成本占收入比、人效 | 识别结构性人工问题 |
'''
for p in (os.path.join(SK, 'references', '分析模版.md'), KBF):
    t = open(p, encoding='utf-8').read()
    if '## 九、方法出处' not in t:
        t = t.rstrip() + '\n' + SRC
        open(p, 'w', encoding='utf-8').write(t)
        print('方法出处已补:', os.path.basename(p))

# ---------- 3) 跑自检 ----------
r = subprocess.run([sys.executable, SC], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
out = r.stdout or ''
print('')
print('\n'.join(out.split('\n')[-14:]))
if r.stderr:
    print('STDERR:', r.stderr[-400:])
