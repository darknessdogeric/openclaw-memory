import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
bp = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
v3 = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
b = io.open(bp, encoding='utf-8').read()
v = io.open(v3, encoding='utf-8').read()
print('=== 范围一致性核对 ===')
print('商业计划书 5 场景：内部办公/数据分析/经营分析/收益管理/获客雷达')
print('建设规划 v3.0 场景：收益管理 + 内部办公（获客雷达不投入）')
print()
print('商业计划书是否声明与 v3.0 的范围关系：')
for k in ['获客雷达', '不投入', '2027 年', '80 万']:
    print('  %-14s 商计: %s | v3.0: %s' % (k, k in b, k in v))
print()
print('=== 冲突检查：商计是否把获客雷达写成首年必投 ===')
for i, l in enumerate(b.split(chr(10))):
    if '获客雷达' in l:
        print('  %4d %s' % (i+1, l.strip()[:150]))