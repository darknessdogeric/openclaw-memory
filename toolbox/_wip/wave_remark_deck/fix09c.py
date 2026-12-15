# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'

# ---- 9x16 ----
p9 = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.html')
t = io.open(p9, encoding='utf-8').read()
PAIRS9 = [
 # 箭头绕开 HKCo 盒：HKCo 收窄到 250-870，箭头走 x=150 / x=900
 ('<rect x="10" y="130" width="964" height="104"', '<rect x="250" y="130" width="620" height="104"'),
 ('<text x="30" y="164" font-size="23" font-weight="800" fill="#F0C98A">HKCo（境外控股）</text>',
  '<text x="270" y="164" font-size="23" font-weight="800" fill="#F0C98A">HKCo（境外控股）</text>'),
 ('<text x="30" y="192" font-size="17" fill="#C9D8EC">海外账号（YouTube / TikTok / IG）· 海外发行与广告合同 · 海外客户 · 资金与结算</text>',
  '<text x="270" y="192" font-size="15" fill="#C9D8EC">海外账号（YouTube / TikTok / IG）</text>'),
 ('<text x="30" y="216" font-size="17" fill="#C9D8EC">股东：美方 60–70% ｜ Eric 20–25% ｜ 波浪或 ESOP 10–15%</text>',
  '<text x="270" y="214" font-size="15" fill="#C9D8EC">海外发行与广告合同 · 海外客户 · 资金与结算</text>'),
 ('<line x1="230" y1="106" x2="230" y2="322" stroke="#7FA8D8" stroke-width="2" marker-end="url(#ar)"></line>',
  '<line x1="150" y1="106" x2="150" y2="322" stroke="#7FA8D8" stroke-width="2" marker-end="url(#ar)"></line>'),
 ('<line x1="754" y1="106" x2="754" y2="322" stroke="#7FA8D8" stroke-width="2" marker-end="url(#ar)"></line>',
  '<line x1="900" y1="106" x2="900" y2="322" stroke="#7FA8D8" stroke-width="2" marker-end="url(#ar)"></line>'),
 ('<line x1="360" y1="234" x2="360" y2="322" stroke="#E5A34F" stroke-width="2" marker-end="url(#ar2)"></line>',
  '<line x1="470" y1="234" x2="470" y2="322" stroke="#E5A34F" stroke-width="2" marker-end="url(#ar2)"></line>'),
 ('<line x1="624" y1="322" x2="624" y2="234" stroke="#4FBFA8" stroke-width="2" marker-end="url(#ar3)"></line>',
  '<line x1="700" y1="322" x2="700" y2="234" stroke="#4FBFA8" stroke-width="2" marker-end="url(#ar3)"></line>'),
 ('<text x="374" y="262" font-size="17" fill="#F0C98A">① 授权 IP 做海外发行</text>',
  '<text x="484" y="266" font-size="16" fill="#F0C98A">① 授权 IP 做海外发行</text>'),
 ('<text x="374" y="288" font-size="17" fill="#7FDCC8">② 授权费 ← ③ 制作服务费 →</text>',
  '<text x="484" y="292" font-size="16" fill="#7FDCC8">② 授权费 ← ③ 制作服务费 →</text>'),
 # 股权条形图标签不换行
 ('<div style="display:flex;margin-top:10px;font-size:18px;color:#C9D8EC;">',
  '<div style="display:flex;margin-top:10px;font-size:16px;color:#C9D8EC;white-space:nowrap;">'),
]
for a, b in PAIRS9:
    if a not in t:
        print('MISS9:', a[:44])
    t = t.replace(a, b)
io.open(p9, 'w', encoding='utf-8').write(t)

# ---- 16x9 ----
p16 = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.html')
t = io.open(p16, encoding='utf-8').read()
PAIRS16 = [
 ('<rect x="10" y="132" width="1160" height="96"', '<rect x="250" y="132" width="700" height="96"'),
 ('<text x="30" y="166" font-size="22" font-weight="800" fill="#F0C98A">HKCo（境外控股）</text>',
  '<text x="270" y="166" font-size="22" font-weight="800" fill="#F0C98A">HKCo（境外控股）</text>'),
 ('<text x="30" y="194" font-size="16" fill="#C9D8EC">海外账号（YouTube / TikTok / IG）· 海外发行与广告合同 · 海外客户 · 资金与结算</text>',
  '<text x="270" y="194" font-size="15" fill="#C9D8EC">海外账号 · 海外发行与广告合同 · 海外客户 · 资金与结算</text>'),
 ('<text x="30" y="216" font-size="16" fill="#C9D8EC">股东：美方 60–70% ｜ Eric 20–25% ｜ 波浪或 ESOP 10–15%</text>',
  '<text x="270" y="216" font-size="15" fill="#C9D8EC">股东：美方 60–70% ｜ Eric 20–25% ｜ 波浪或 ESOP 10–15%</text>'),
 ('<line x1="290" y1="100" x2="290" y2="330"', '<line x1="150" y1="100" x2="150" y2="330"'),
 ('<line x1="890" y1="100" x2="890" y2="330"', '<line x1="1030" y1="100" x2="1030" y2="330"'),
 ('<line x1="440" y1="230" x2="440" y2="330"', '<line x1="520" y1="230" x2="520" y2="330"'),
 ('<line x1="740" y1="330" x2="740" y2="230"', '<line x1="760" y1="330" x2="760" y2="230"'),
 ('<text x="454" y="262" font-size="16" fill="#F0C98A">① 授权 IP 做海外发行</text>',
  '<text x="534" y="266" font-size="15" fill="#F0C98A">① 授权 IP 做海外发行</text>'),
 ('<text x="454" y="288" font-size="16" fill="#7FDCC8">② 授权费 ← ③ 制作服务费 →</text>',
  '<text x="534" y="292" font-size="15" fill="#7FDCC8">② 授权费 ← ③ 制作服务费 →</text>'),
 ('<div style="display:flex;margin-top:8px;font-size:17px;color:#C9D8EC;">',
  '<div style="display:flex;margin-top:8px;font-size:16px;color:#C9D8EC;white-space:nowrap;">'),
]
for a, b in PAIRS16:
    if a not in t:
        print('MISS16:', a[:44])
    t = t.replace(a, b)
io.open(p16, 'w', encoding='utf-8').write(t)

for html, png, w, h in [(p9, os.path.join(D, '09_架构与资产沉淀_信息图_9x16.png'), '1080', '1920'),
                        (p16, os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png'), '1920', '1080')]:
    r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), html, png, '--w', w, '--h', h, '--scale', '2'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print((r.stdout or '')[-900:])
