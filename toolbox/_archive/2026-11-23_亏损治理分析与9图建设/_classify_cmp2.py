# -*- coding: utf-8 -*-
"""桌面待删 5 件自动归类：同文件副本→移除（正本留存）；独立件→移入正式归档位；全程留痕"""
import io, os, sys, shutil, hashlib, time, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

D = r'C:\Users\ericz\Desktop'
WS = r'D:\B166ER-openclaw\workspace'
SRC = os.path.join(D, '_桌面待删_2026-11-21')
LOG = os.path.join(SRC, '00_归类记录_2026-11-23.md')


def md5(p):
    if not os.path.exists(p):
        return 'MISSING'
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(65536), b''):
            h.update(b)
    return h.hexdigest()[:12]


GWD = os.path.join(D, '产业发展部', '给董事长的单独汇报')
IMP = os.path.join(D, '产业发展部', '重要文件')
GFH = os.path.join(D, '产业发展部', '旗下酒店', '总府皇冠假日酒店')
GBX = os.path.join(WS, 'anyi-ops-kb', '02_项目', '酒店智能网关项目')

# 追加组：待删件 vs 归档区同名件 vs 意见与依据现有件
EXTRA = [
    ('2026-11-21_发展赛道与存量改造路径_汇报要点一页纸.docx',
     os.path.join(GWD, '_归档_被取代版本', '2026-11-21_发展赛道与存量改造路径_汇报要点一页纸.docx')),
    ('总府皇冠假日酒店重大安全隐患改造项目方案优化意见梳理-2026年11月15日-来自【得到大脑】.md',
     os.path.join(GFH, '意见与依据', '00_依据_方案优化意见梳理_2026-11-15.md')),
]
print('=== 追加比对 ===')
for a, b in EXTRA:
    print('  %-52s 待删 %s | 归档 %s -> %s' % (a[:52], md5(os.path.join(SRC, a)), md5(b),
          '同文件' if md5(os.path.join(SRC, a)) == md5(b) else '不同'))

# 读取两份 md 的正文前 300 字，判断关系
def head(p, n=320):
    if not os.path.exists(p):
        return '（该位无此文件）'
    return open(p, encoding='utf-8', errors='replace').read()[:n].replace('\n', ' ')

print('')
print('=== 正文前 320 字对比（判断是否加工版）===')
for a, b in EXTRA:
    print('■ 待删: ' + head(os.path.join(SRC, a)))
    print('  归档: ' + head(b))
    print('')
