# -*- coding: utf-8 -*-
"""压缩右栏高度，使内容不越界"""
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.html')
t = io.open(p, encoding='utf-8').read()
PAIRS = [
 ('.card { background:#111C2E; border:1px solid #24384F; border-radius:16px; padding:18px 20px; }',
  '.card { background:#111C2E; border:1px solid #24384F; border-radius:16px; padding:16px 18px; }'),
 ("""    <div style="margin-top:12px;font-size:16px;line-height:1.9;color:#A9BED6;">
      <span style="color:#7FDCC8;">首期 200</span> 证据门 12 项<br>
      <span style="color:#7FDCC8;">二期 250</span> 试点收口<br>
      <span style="color:#7FDCC8;">三期 200</span> 结构确认
    </div>""",
  """    <div style="margin-top:10px;font-size:15px;line-height:1.75;color:#A9BED6;">
      <span style="color:#7FDCC8;">首期 200</span> 证据门　<span style="color:#7FDCC8;">二期 250</span> 试点收口　<span style="color:#7FDCC8;">三期 200</span> 结构确认
    </div>"""),
 ("""    <div style="margin-top:8px;font-size:16px;line-height:1.7;color:#A9BED6;">新创 IP 著作权 · 商标 9/16/28/41/42<br>内容库（成片 · 素材 · 多语言）<br>平台 IP 与规则 · 国内账号与数据</div>""",
  """    <div style="margin-top:8px;font-size:16px;line-height:1.65;color:#A9BED6;">新创 IP 著作权 · 商标 9/16/28/41/42 · 内容库<br>平台 IP 与规则 · 国内账号与数据</div>"""),
 ("""    <div style="margin-top:8px;font-size:16px;line-height:1.7;color:#A9BED6;">海外账号与发行合同<br>海外客户合同 · 资金与结算</div>""",
  """    <div style="margin-top:8px;font-size:16px;line-height:1.65;color:#A9BED6;">海外账号与发行合同 · 海外客户合同<br>资金与结算</div>"""),
 ('<div style="margin-top:16px;font-size:18px;color:#B9CAE0;">资金', '<div style="margin-top:12px;font-size:18px;color:#B9CAE0;">资金'),
 ('<div style="margin-top:14px;font-size:16px;color:#B9CAE0;">三道门', '<div style="margin-top:12px;font-size:15px;color:#B9CAE0;">三道门'),
 ('<div style="display:flex;gap:12px;margin-top:16px;">', '<div style="display:flex;gap:12px;margin-top:12px;">'),
 ('<div style="margin-top:14px;font-size:17px;color:#7FDCC8;font-weight:700;">境内合资公司</div>', '<div style="margin-top:12px;font-size:17px;color:#7FDCC8;font-weight:700;">境内合资公司</div>'),
 ('<div style="margin-top:14px;font-size:17px;color:#F0C98A;font-weight:700;">HKCo（境外）</div>', '<div style="margin-top:12px;font-size:17px;color:#F0C98A;font-weight:700;">HKCo（境外）</div>'),
 ('<div style="margin-top:14px;padding:9px 12px;background:#1B2C48;border-radius:9px;font-size:16px;color:#9FB3CC;">股权在境外', '<div style="margin-top:12px;padding:8px 12px;background:#1B2C48;border-radius:9px;font-size:15px;color:#9FB3CC;">股权在境外'),
 ('<div style="margin-top:14px;padding:9px 12px;background:#1B2C48;border-radius:9px;font-size:16px;color:#E5A34F;">60 天不齐即停', '<div style="margin-top:12px;padding:8px 12px;background:#1B2C48;border-radius:9px;font-size:15px;color:#E5A34F;">60 天不齐即停'),
 ('<div style="margin-top:12px;padding:9px 12px;background:#2A1F17;border:1px solid #6B4A28;border-radius:9px;font-size:16px;color:#E5A34F;">在职身份先处理干净', '<div style="margin-top:10px;padding:8px 12px;background:#2A1F17;border:1px solid #6B4A28;border-radius:9px;font-size:15px;color:#E5A34F;">在职身份先处理干净'),
]
for a, b in PAIRS:
    if a not in t:
        print('MISS:', a[:50])
    t = t.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(t)
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), p, PNG, '--w', '1920', '--h', '1080', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-900:])
