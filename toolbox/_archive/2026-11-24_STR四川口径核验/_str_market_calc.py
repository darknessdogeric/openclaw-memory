# -*- coding: utf-8 -*-
"""① 安逸门店市场分布核对 ② 西南各市场 RevPAR 指数换算"""
import io, os, sys, re
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
L = []
P = L.append

# ---------- ① 门店清单 ----------
CL = os.path.join(KB, '00_全域商业市场认知', '03_酒店集团', '202609_安逸集团在营酒店清单_自有资产加轻资产_v1.0_2026-09-10.md')
if not os.path.exists(CL):
    for root, ds, fs in os.walk(KB):
        for f in fs:
            if '在营酒店清单' in f:
                CL = os.path.join(root, f)
P('清单文件: ' + CL.replace(WS, 'WS'))
if os.path.exists(CL):
    t = open(CL, encoding='utf-8', errors='replace').read()
    lines = t.split('\n')
    # 抽取表格行
    rows = []
    for l in lines:
        s = l.strip()
        if s.startswith('|') and s.count('|') >= 4 and re.search(r'\|\s*\d+\s*\|', s):
            cells = [c.strip() for c in s.strip('|').split('|')]
            rows.append(cells)
    CITY = re.compile(r'(成都|绵阳|乐山|峨眉|南充|西昌|都江堰|彭州|九寨|阿坝|甘孜|雅安|德阳|自贡|泸州|宜宾|内江|广元|遂宁|眉山|资阳|广安|达州|巴中|攀枝花|凉山|阿坝州|甘孜州)')
    P('')
    P('=== 门店表：名称｜星级｜房数｜地址（市场归类）===')
    mkt = {}
    for c in rows:
        name = c[1] if len(c) > 1 else ''
        addr = c[-1] if len(c) > 1 else ''
        if not name or name in ('酒店名称', '名称'):
            continue
        mm = CITY.search(addr) or CITY.search(name)
        city = mm.group(0) if mm else '（未识别）'
        mkt[city] = mkt.get(city, 0) + 1
        P('  %-38s %-4s %-5s %s' % (name[:38], (c[2] if len(c) > 2 else '')[:4],
                                   (c[3] if len(c) > 3 else '')[:5], city))
    P('')
    P('=== 市场分布（按条目计）===')
    for k, v in sorted(mkt.items(), key=lambda x: -x[1]):
        P('  %-12s %d 家' % (k, v))
    P('')
    P('★ 关键核查：是否含九寨沟／资源型目的地')
    for kw in ('九寨', '稻城', '亚丁', '康定', '泸沽湖', '峨眉山', '青城山', '西昌', '邛海', '乐山', '九寨沟'):
        hit = [c[1][:30] for c in rows if len(c) > 1 and (kw in c[1] or (len(c) > 0 and kw in ' '.join(c)))]
        P('  %-8s : %s' % (kw, '、'.join(hit) if hit else '无'))

# ---------- ② RevPAR 指数换算 ----------
P('')
P('=' * 78)
P('西南主要市场 RevPAR 指数换算（2025=100，年累计至 2026-10）')
P('  OCC/ADR 取自 STR 讲义 P14 矢量标定（成都经官方 P34 值校准，误差 ±1-2 点）')
P('')
M = [
    ('成都',        98.0, 96.0, 'P34 官方'),
    ('乐山&峨眉山', 90.6, 98.1, 'P14 标定'),
    ('绵阳',        98.6, 102.5, 'P14 标定'),
    ('九寨沟',      86.1, 110.2, 'P14 标定'),
    ('四川区域',    101.1, 101.3, 'P14 标定（汇总点）'),
    ('重庆',        95.2, 96.4, 'P14 标定'),
    ('昆明',        97.9, 96.4, 'P14 标定'),
    ('丽江',        99.4, 89.6, 'P14 标定'),
    ('西双版纳',    111.3, 94.5, 'P14 标定'),
    ('云南区域',    99.8, 103.4, 'P14 标定（汇总点）'),
]
P('%-14s %8s %8s %12s %10s %s' % ('市场', 'OCC指数', 'ADR指数', 'RevPAR指数', '同比', '口径'))
res = []
for name, occ, adr, src in M:
    rp = occ * adr / 100.0
    res.append((name, occ, adr, rp, rp - 100))
    P('%-14s %8.1f %8.1f %12.1f %9.1f%% %s' % (name, occ, adr, rp, rp - 100, src))

P('')
P('★ 剔除资源型目的地后的四川口径（安逸门店不涉九寨沟）')
P('  四川区域汇总（含九寨沟 ADR 110.2 拉动）→ RevPAR 指数 %.1f（同比 %+.1f%%）' % (101.1 * 101.3 / 100, 101.1 * 101.3 / 100 - 100))
P('  四川区域剔除九寨沟（成都＋乐山&峨眉山＋绵阳，简单均值）:')
sub = [x for x in res if x[0] in ('成都', '乐山&峨眉山', '绵阳')]
m_occ = sum(x[1] for x in sub) / len(sub)
m_adr = sum(x[2] for x in sub) / len(sub)
m_rp = m_occ * m_adr / 100
P('    OCC 均值 %.1f ／ ADR 均值 %.1f → RevPAR 指数 %.1f（同比 %+.1f%%）' % (m_occ, m_adr, m_rp, m_rp - 100))
P('  乐山&峨眉山单市场 → RevPAR 指数 %.1f（同比 %+.1f%%）' % (90.6 * 98.1 / 100, 90.6 * 98.1 / 100 - 100))

P('')
P('★ 安逸同期营收同比 -7%% 与市场对标区间')
P('  成都 -6.0% ｜ 乐山&峨眉山 -11.1% ｜ 绵阳 +1.1% ｜ 四川全省 +2.4%（含九寨沟）')
P('  → 若以「成都＋乐山&峨眉山＋绵阳」为门店对标市场，-7%% 落在 -6%% 与 -11%% 之间')

out = os.path.join(WS, 'tmp', '_str_market_calc.txt')
open(out, 'w', encoding='utf-8').write('\n'.join(L))
print('written ' + out + ' (%d B)' % os.path.getsize(out))
