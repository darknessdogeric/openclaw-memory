# -*- coding: utf-8 -*-
import io, os, subprocess
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PYV = r'C:\Users\ericz\.agent-reach-venv\Scripts\python.exe'
p = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.html')
t = io.open(p, encoding='utf-8').read()
PAIRS = [
 ('top:1088px; width:984px; height:266px;', 'top:1106px; width:984px; height:266px;'),
 ('top:1380px; width:984px; height:402px;', 'top:1398px; width:984px; height:396px;'),
 ('<div style="margin-top:22px;font-size:19px;color:#B9CAE0;">资金', '<div style="margin-top:14px;font-size:19px;color:#B9CAE0;">资金'),
 ('<div style="margin-top:14px;font-size:18px;line-height:1.9;color:#A9BED6;">', '<div style="margin-top:10px;font-size:18px;line-height:1.8;color:#A9BED6;">'),
 ('<div style="margin-top:16px;padding:10px 14px;background:#1B2C48;border-radius:10px;font-size:17px;color:#E5A34F;">60 天不齐即停', '<div style="margin-top:12px;padding:8px 14px;background:#1B2C48;border-radius:10px;font-size:17px;color:#E5A34F;">60 天不齐即停'),
]
for a, b in PAIRS:
    print('replaced', t.count(a), a[:34])
    t = t.replace(a, b)
io.open(p, 'w', encoding='utf-8').write(t)
PNG = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.png')
r = subprocess.run([PYV, os.path.join(T, 'make_infographic.py'), p, PNG, '--w', '1080', '--h', '1920', '--scale', '2'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print((r.stdout or '')[-1400:])
print('ERR:', (r.stderr or '')[-600:])
