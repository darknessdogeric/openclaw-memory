# -*- coding: utf-8 -*-
"""修补 fix_06.py 中的换行字面量问题并重跑"""
import io, re, os
p = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_06.py'
s = io.open(p, encoding='utf-8').read()
# 把源码里落在单引号字符串中的真实换行改为 \n（仅限两处已知）
s = s.replace("谈而不做审查 → 谈判筹码建立在不可执行的方案上；
- 代理关系授权文件缺位",
              "谈而不做审查 → 谈判筹码建立在不可执行的方案上；' + chr(10) + '- 代理关系授权文件缺位")
s = s.replace("定性（特许权使用费 10% 预提、增值税零税率适用、转让定价文档义务） |',
",
              "定性（特许权使用费 10% 预提、增值税零税率适用、转让定价文档义务） |',
")
io.open(p, 'w', encoding='utf-8').write(s)
print('patched', s.count('chr(10)'))
