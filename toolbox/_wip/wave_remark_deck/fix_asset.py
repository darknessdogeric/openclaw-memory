# -*- coding: utf-8 -*-
import sys, io, os, glob, re
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
p = glob.glob(os.path.join(D, '01_技术资产三类清单_v1.0*.md'))[0]
t = io.open(p, encoding='utf-8').read()
# 剩余“合资体”统一替换为“项目公司”，但“合资”品牌/谈判等语境保留
t = t.replace('合资体白拿', '项目公司白拿')
t = t.replace('| 合资体自建', '| 项目公司自建')
t = t.replace('| 合资体 |', '| 项目公司 |')
t = t.replace('归合资体', '归项目公司')
t = t.replace('不得进入合资体', '不得进入项目公司')
io.open(p, 'w', encoding='utf-8').write(t)
left = [ln.strip()[:120] for ln in t.split('\n') if '合资体' in ln]
io.open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\asset_left.txt', 'w', encoding='utf-8').write('\n'.join(left))
print('remaining 合资体 lines:', len(left))
