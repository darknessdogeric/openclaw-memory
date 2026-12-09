# -*- coding: utf-8 -*-
import io, json, sys
cats = json.load(open(sys.argv[1], encoding='utf-8'))
front = io.open(sys.argv[2], encoding='utf-8').read()
back = io.open(sys.argv[3], encoding='utf-8').read()
L = []
n = 0
for c in cats:
    L.append('### ' + c['name'] + '（' + str(len(c['items'])) + ' 项）')
    L.append('')
    L.append('| 序号 | 授权事项 | 金额门槛／标准 | 酒店项目总经理 | 大运营中心 | 业主代表／资管公司 |')
    L.append('|---|---|---|---|---|---|')
    for it in c['items']:
        n += 1
        L.append('| %d | %s：%s | %s | %s | %s | %s |' % (n, it[0], it[1], it[2], it[3], it[4], it[5]))
    L.append('')
txt = front + chr(10).join(L) + back
io.open(sys.argv[4], 'w', encoding='utf-8', newline='\n').write(txt)
print('items', n, 'chars', len(txt))