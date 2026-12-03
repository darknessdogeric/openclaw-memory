# -*- coding: utf-8 -*-
"""查 STR 2026 四川地区同比：KB + 11-19 seminar 讲义全文"""
import io, os, re, glob
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_str_sichuan.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


# ---------- 1. seminar 讲义全文：找四川相关 ----------
TXT = os.path.join(KB, '04_情报', '2026-11-19_STR成都研讨会_全文抽取.txt')
P('=' * 88)
P('【1】11-19 STR 讲义全文抽取 · 四川相关行')
if os.path.exists(TXT):
    t = open(TXT, encoding='utf-8', errors='replace').read()
    P('  全文 %d 字符' % len(t))
    for i, l in enumerate(t.split('\n')):
        s = l.strip()
        if any(k in s for k in ('四川', '川', '西南', '九寨', '峨眉', '乐山', '成都')):
            P('  L%-4d %s' % (i, s[:210]))
else:
    P('  !! 缺失')

# ---------- 2. KB 中含四川 + 数字的段落 ----------
P('')
P('=' * 88)
P('【2】KB 全库：四川／西南 段落中的 RevPAR/OCC/ADR 读数')
CAND = []
for md in glob.glob(os.path.join(KB, '**', '*.md'), recursive=True):
    if '培训手册' in md and '复苏' not in md:
        continue
    try:
        t = open(md, encoding='utf-8', errors='replace').read()
    except Exception:
        continue
    if '四川' not in t and '西南' not in t:
        continue
    lines = t.split('\n')
    for i, l in enumerate(lines):
        s = l.strip()
        if ('四川' in s or '西南' in s) and re.search(r'(RevPAR|每间可售房|入住率|出租率|OCC|ADR|房价)', s) and re.search(r'\d', s):
            CAND.append((os.path.relpath(md, KB), i, s))
for rel, i, s in CAND[:40]:
    P('  [%s L%d] %s' % (rel.split('\\')[-1][:34], i, s[:200]))
P('  命中 %d 行' % len(CAND))

# ---------- 3. 关键文件：复苏判断 v4.1 与 西南专题 的四川段 ----------
P('')
P('=' * 88)
P('【3】关键文件中的四川/西南层级读数')
KEY = [
    os.path.join(KB, '00_全域商业市场认知', '01_酒店行业', '酒店行业复苏时点判断_v4.1_含西南维度_2026-11-10.md'),
    os.path.join(KB, '00_全域商业市场认知', '01_酒店行业', '西南四川成渝_酒店市场与复苏专题_v1.0_2026-11-10.md'),
    os.path.join(KB, '00_全域商业市场认知', '01_酒店行业', 'STR中国酒店月度RevPAR跟踪表_v1.2_2026-11-10.md'),
]
for p in KEY:
    P('')
    P('--- ' + os.path.basename(p))
    if not os.path.exists(p):
        P('  !! 缺失'); continue
    t = open(p, encoding='utf-8', errors='replace').read()
    lines = t.split('\n')
    for i, l in enumerate(lines):
        s = l.strip()
        if re.search(r'(四川|西南|川)', s) and re.search(r'(RevPAR|OCC|ADR|入住率|出租率|每间)', s):
            P('  L%-4d %s' % (i, s[:200]))

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
