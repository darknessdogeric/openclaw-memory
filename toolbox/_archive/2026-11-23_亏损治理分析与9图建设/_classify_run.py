# -*- coding: utf-8 -*-
"""桌面待删 5 件归类执行：副本移除（正本 md5 已确认在位）＋ 归类记录留痕"""
import io, os, sys, shutil, hashlib, time
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

D = r'C:\Users\ericz\Desktop'
WS = r'D:\B166ER-openclaw\workspace'
SRC = os.path.join(D, '_桌面待删_2026-11-21')
GWD = os.path.join(D, '产业发展部', '给董事长的单独汇报')
IMP = os.path.join(D, '产业发展部', '重要文件')
GFH = os.path.join(D, '产业发展部', '旗下酒店', '总府皇冠假日酒店')
GBX = os.path.join(WS, 'anyi-ops-kb', '02_项目', '酒店智能网关项目')


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(65536), b''):
            h.update(b)
    return h.hexdigest()


PLAN = [
 ('2026-11-21_发展赛道与存量改造路径_汇报要点一页纸.docx',
  os.path.join(GWD, '_归档_被取代版本', '2026-11-21_发展赛道与存量改造路径_汇报要点一页纸.docx'),
  '给董事长的单独汇报／被取代版本'),
 ('2026-11-21_对大运营体系建设实施方案草案的意见建议_一页纸.docx',
  os.path.join(IMP, '2026-11-21_对大运营体系建设实施方案草案的意见建议_一页纸.docx'),
  '重要文件'),
 ('审议《关于集团酒店智能网关项目立项》的议案_2026-11-16.docx',
  os.path.join(GBX, '审议《关于集团酒店智能网关项目立项》的议案_2026-11-16.docx'),
  '知识库／酒店智能网关项目（正本）'),
 ('附件1_集团酒店智能网关项目方案_2026-11-16.docx',
  os.path.join(GBX, '附件1_集团酒店智能网关项目方案_2026-11-16.docx'),
  '知识库／酒店智能网关项目（正本）'),
 ('总府皇冠假日酒店重大安全隐患改造项目方案优化意见梳理-2026年11月15日-来自【得到大脑】.md',
  os.path.join(GFH, '意见与依据', '00_依据_方案优化意见梳理_2026-11-15.md'),
  '总府皇冠假日酒店／意见与依据'),
]

rows = []
print('=== 执行前核验（正本必须在位且一致）===')
ok_all = True
for fn, dst, where in PLAN:
    s = os.path.join(SRC, fn)
    if not os.path.exists(s):
        print('  待删件缺失:', fn); ok_all = False; continue
    if not os.path.exists(dst):
        print('  正本缺失，不执行:', fn); ok_all = False; continue
    m1, m2 = md5(s), md5(dst)
    same = (m1 == m2)
    if not same:
        ok_all = False
    print('  %-46s %s  正本 %s  %s' % (fn[:46], m1, m2, '一致' if same else '★不一致'))
    rows.append({
        '文件': fn,
        '桌面副本md5': m1,
        '字节': os.path.getsize(s),
        '正本位置': dst.replace(D, '桌面').replace(WS, '工作区'),
        '正本md5': m2,
        '归位': where,
        '一致': same,
    })

if not ok_all:
    print('')
    print('核验未全部通过，不执行移除。')
    sys.exit(1)

print('')
print('=== 执行：移除桌面副本（正本留存）===')
for fn, dst, where in PLAN:
    s = os.path.join(SRC, fn)
    os.remove(s)
    print('  移除副本 -> %s' % fn[:62])
    print('        正本在位: %s' % dst.replace(D, '桌面').replace(WS, '工作区'))

# 归类记录
L = ['# 桌面待删目录归类记录', '',
     '> **执行时间**：2026-11-23｜**执行方式**：逐件 md5 比对，正本确认在位且内容一致后移除桌面副本；正本全部保留，桌面归零。',
     '> **可回滚**：按下列"正本位置"路径取回即可，正本 md5 已记录。', '',
     '| 文件 | 桌面副本 md5 | 字节 | 正本位置 | 正本 md5 | 归位 | 判定 |', '|---|---|---|---|---|---|---|']
for r in rows:
    L.append('| `%s` | %s | %d B | `%s` | %s | %s | 一致，副本移除 |'
             % (r['文件'], r['桌面副本md5'], r['字节'], r['正本位置'], r['正本md5'], r['归位']))
L += ['', '## 剩余项', '']
rest = [f for f in sorted(os.listdir(SRC)) if f != '00_归类记录_2026-11-23.md']
L.append('- 桌面待删目录剩余文件：%s' % ('无' if not rest else '、'.join(rest)))
L.append('- 桌面待删目录自身可自行删除。')
L.append('')
content = '\n'.join(L)
open(os.path.join(SRC, '00_归类记录_2026-11-23.md'), 'w', encoding='utf-8').write(content)
open(os.path.join(IMP, '00_桌面归类记录_2026-11-23.md'), 'w', encoding='utf-8').write(content)
print('')
print('  归类记录已写: 待删目录 + 重要文件（双份留存）')

print('')
print('=== 执行后复核 ===')
for fn, dst, where in PLAN:
    s = os.path.join(SRC, fn)
    d = os.path.exists(dst)
    print('  桌面副本已清: %-5s | 正本在位: %-5s  %s' % (not os.path.exists(s), d, fn[:48]))
print('  待删目录剩余:', [f for f in sorted(os.listdir(SRC))])
