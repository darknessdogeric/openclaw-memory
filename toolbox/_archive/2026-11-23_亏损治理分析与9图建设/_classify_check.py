# -*- coding: utf-8 -*-
"""比对：待删 5 件 vs 各正式归档位正本（md5）"""
import io, os, sys, hashlib, time
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
D = r'C:\Users\ericz\Desktop'
SRC = os.path.join(D, '_桌面待删_2026-11-21')

CAND = [
    (os.path.join(SRC, '2026-11-21_发展赛道与存量改造路径_汇报要点一页纸.docx'),
     [os.path.join(D, '产业发展部', '给董事长的单独汇报', '2026-11-21_发展赛道与存量改造路径_汇报要点.docx')]),
    (os.path.join(SRC, '2026-11-21_对大运营体系建设实施方案草案的意见建议_一页纸.docx'),
     [os.path.join(D, '产业发展部', '重要文件', '2026-11-21_对大运营体系建设实施方案草案的意见建议_一页纸.docx')]),
    (os.path.join(SRC, '审议《关于集团酒店智能网关项目立项》的议案_2026-11-16.docx'),
     [os.path.join(WS, 'anyi-ops-kb', '02_项目', '酒店智能网关项目', '审议《关于集团酒店智能网关项目立项》的议案_2026-11-16.docx')]),
    (os.path.join(SRC, '附件1_集团酒店智能网关项目方案_2026-11-16.docx'),
     [os.path.join(WS, 'anyi-ops-kb', '02_项目', '酒店智能网关项目', '附件1_集团酒店智能网关项目方案_2026-11-16.docx')]),
    (os.path.join(SRC, '总府皇冠假日酒店重大安全隐患改造项目方案优化意见梳理-2026年11月15日-来自【得到大脑】.md'),
     [os.path.join(D, '产业发展部', '旗下酒店', '总府皇冠假日酒店', '意见与依据',
                   '总府皇冠假日酒店重大安全隐患改造项目方案优化意见梳理-2026年11月15日-来自【得到大脑】.md')]),
]


def md5(p):
    if not os.path.exists(p):
        return 'MISSING'
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(65536), b''):
            h.update(b)
    return h.hexdigest()[:12]


print('=== 待删 5 件 × 正式位比对 ===')
for src, dsts in CAND:
    m = md5(src)
    print('\n■ ' + os.path.basename(src)[:60])
    print('   待删 md5:', m, ' %.1f KB' % (os.path.getsize(src) / 1024 if os.path.exists(src) else 0))
    for d in dsts:
        tag = '同文件' if md5(d) == m else ('不同内容' if os.path.exists(d) else '该位无此文件')
        print('   正式位 %-26s %s' % (os.path.basename(d)[:26], tag))
        print('        ' + os.path.join(D, '产业发展部', '旗下酒店', '总府皇冠假日酒店', '意见与依据') if False else '        ' + d.replace(D, '桌面').replace(WS, 'WS'))

print('')
print('=== 候选归位目录现状 ===')
for p in [os.path.join(D, '产业发展部', '给董事长的单独汇报', '_归档_被取代版本'),
          os.path.join(D, '产业发展部', '旗下酒店', '总府皇冠假日酒店', '意见与依据'),
          os.path.join(D, '产业发展部', '重要文件')]:
    print('--- ' + p.replace(D, '桌面') + ' ---')
    if os.path.isdir(p):
        for f in sorted(os.listdir(p))[:14]:
            print('    ' + f[:76])
    else:
        print('    不存在')
