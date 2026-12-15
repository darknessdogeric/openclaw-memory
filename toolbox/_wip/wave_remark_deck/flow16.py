# -*- coding: utf-8 -*-
"""16:9 改流式布局：卡片自动高度，杜绝遮挡"""
import io, os, re, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.html')
t = io.open(p, encoding='utf-8').read()

# 1) 样式：加列容器
t = t.replace('  .ft { left:60px; top:1036px; font-size:15px; color:#6F86A3; }',
"""  .ft { left:60px; top:1036px; font-size:15px; color:#6F86A3; }
  .colL { position:absolute; left:60px; top:124px; width:1180px; }
  .colR { position:absolute; left:1280px; top:124px; width:580px; display:flex; flex-direction:column; gap:16px; }
  .colL .card { margin-top:18px; }""")

# 2) 去掉三个右栏卡片的绝对定位与固定高度
for old in ['<div class="c card" style="left:1280px; top:124px; width:580px; height:322px;">',
            '<div class="c card" style="left:1280px; top:462px; width:580px; height:314px;">',
            '<div class="c card" style="left:1280px; top:792px; width:580px; height:208px;">']:
    if old in t:
        t = t.replace(old, '<div class="card">')
    else:
        print('MISS card:', old[:56])
# 3) 底部资金走向卡：改成 colL 内的普通卡片
t = t.replace('<div class="c card" style="left:60px; top:740px; width:1180px; height:260px;">', '<div class="card">')
# 4) 把 SVG 容器改为 colL，右栏三卡包进 colR
t = t.replace('<div class="c" style="left:60px; top:124px; width:1180px;">', '<div class="colL">')
t = t.replace('<div class="c card" style="left:1280px; top:124px; width:580px; height:322px;">', '<div class="card">')
io.open(p, 'w', encoding='utf-8').write(t)

# 结构校验：右栏三卡必须连续
i0 = t.index('<div class="colR">') if '<div class="colR">' in t else -1
print('colR present:', i0 >= 0)
