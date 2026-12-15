# -*- coding: utf-8 -*-
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
P = 'D:/产业发展部/供应商/潇游科技/00_潇游科技_文件索引.md'
t = io.open(P, encoding='utf-8').read()
print('字符', len(t), '字节', len(t.encode('utf-8')))
bad = t.count('\\' + chr(96))
print('含反斜杠+反引号 的异常处数:', bad)
print('正常反引号数:', t.count(chr(96)))
print()
print('=== 检查 4 处替换是否生效 ===')
for k in ['14.2 KB','44.0 KB','新中体供赛事 IP 与客群','商务边界（承接新中体先例）','三方拼图的另一环','知识库落点']:
    print('  %-28s %s' % (k, 'YES' if k in t else '*** MISSING ***'))
