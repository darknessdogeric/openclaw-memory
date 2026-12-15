# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
for f in ['酒店改造项目立项报告标准模板_通用版V1.5_2026-12-11.md',
          '酒店改造项目立项报告标准模板_公文范式_v1.4_2026-12-11.md']:
    p = os.path.join(D, f)
    t = io.open(p, encoding='utf-8').read()
    print('='*70)
    print('=== %s (%d 字符) ===' % (f, len(t)))
    lines = t.split('\n')
    n = 0
    for i, l in enumerate(lines, 1):
        if re.match(r'^#{1,3} ', l):
            print('  L%-4d %s' % (i, l[:120])); n += 1
    print('  --- 标题数 %d ---' % n)
    # 前 40 行正文，看写法风格
    print('  --- 开头 40 行 ---')
    c = 0
    for l in lines:
        if l.strip():
            print('    ', l[:150]); c += 1
            if c >= 40: break
    print()
