# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
def skeleton(f):
    p = os.path.join(D, f)
    t = io.open(p, encoding='utf-8').read()
    print('='*72)
    print('=== %s (%d 字符) 骨架 ===' % (f, len(t)))
    for i, l in enumerate(t.split('\n'), 1):
        s = l.strip()
        if not s or s.startswith('|') or s.startswith('---'):
            continue
        # 判定是否为标题行：短、无句号、以中文序号或括号序号开头、或含"篇"
        if re.match(r'^([一二三四五六七八九十]+、|（[一二三四五六七八九十]+）|\d+\.|[0-9]+、)', s) or (len(s) < 40 and not s.endswith(('。','；','：'))):
            print('  L%-4d %s' % (i, s[:120]))
    print()
skeleton('酒店改造项目立项报告标准模板_通用版V1.5_2026-12-11.md')
skeleton('酒店改造项目立项报告标准模板_公文范式_v1.4_2026-12-11.md')
print('='*72)
print('=== 现有索引 00_酒店改造标准模板_文件索引.md 结构 ===')
p = os.path.join(D, '00_酒店改造标准模板_文件索引.md')
t = io.open(p, encoding='utf-8').read()
print('字符', len(t))
for i, l in enumerate(t.split('\n'), 1):
    s = l.strip()
    if not s: continue
    if s.startswith('|'):
        continue
    if re.match(r'^#{1,4} ', s) or re.match(r'^([一二三四五六七八九十]+、|（[一二三四五六七八九十]+）)', s):
        print('  L%-4d %s' % (i, s[:120]))
