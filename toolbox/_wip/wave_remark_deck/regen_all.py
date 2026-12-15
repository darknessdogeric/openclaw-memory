# -*- coding: utf-8 -*-
"""① 信息图 HTML 改口径；② 全部受影响 md 重新生成 docx"""
import sys, io, os, glob, subprocess
sys.stdout.reconfigure(encoding='utf-8')
NL = chr(10)
D = r'C:\\Users\\ericz\\Desktop\\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\\Users\\ericz\\python-sdk\\python3.13.2\\python.exe'
MD2DOCX = r'D:\\B166ER-openclaw\\workspace\\toolbox\\md2docx.py'

# 1. HTML
hp = os.path.join(D, '03_文化内容输出平台_信息图_9x16.html')
h = io.open(hp, encoding='utf-8').read()
h = h.replace('<div class="row"><span>里程碑股权</span><b class="num g">≤40%</b></div>',
              '<div class="row"><span>里程碑验收</span><b class="num g">M1–M5</b></div>')
h = h.replace('<div class="gate"><div class="t">证据门 12 项</div><div class="d">60 天交齐才谈股权</div></div>',
              '<div class="gate"><div class="t">证据门 12 项</div><div class="d">60 天交齐才谈结构</div></div>')
h = h.replace('<div class="gate ok"><div class="t">先服务后股权</div><div class="d">里程碑 ≤40%，不预付</div></div>',
              '<div class="gate ok"><div class="t">先服务后结构</div><div class="d">里程碑挂钩验收，不预付</div></div>')
io.open(hp, 'w', encoding='utf-8').write(h)
print('html updated')

# 2. md -> docx
targets = [
 'RemarkAI_波浪新文化_合资商业计划书_v2.4_2026-12-14.md',
 '00_合作速览_RemarkAI与波浪新文化_v2.4_2026-12-14.md',
 '00_给李博士的9个问题_2026-12-13.md',
 '01_供给侧接入规则与标准合同条款框架_v1.0_2026-12-13.md',
 '01b_Supply-Side_Access_Rules_English_v1.0_2026-12-13.md',
 '01_技术资产三类清单_v1.0_2026-12-13.md',
 '02_授权IP合同条款核查清单_提交波浪_v1.0_2026-12-13.md',
 '04_知识库总览一页纸_2026-12-13.md',
 '05_项目前景深度分析_v1.0_2026-12-14.md',
 '06_涉外法律意见委托说明_CFIUS与OIR_v1.0_2026-12-14.md',
 '07_项目真实结构与披露边界_内部备忘_v1.0_2026-12-14.md',
]
for nm in targets:
    md = os.path.join(D, nm)
    if not os.path.exists(md):
        print('SKIP missing', nm); continue
    dx = md[:-3] + '.docx'
    r = subprocess.run([PY, MD2DOCX, md, dx], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(nm, '->', 'OK' if os.path.exists(dx) else 'FAIL', os.path.getsize(dx) if os.path.exists(dx) else 0)
