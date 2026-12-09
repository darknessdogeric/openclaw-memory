import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
t = io.open(md, encoding='utf-8').read()
old = '含人力则底座无人运营，五个岗位缺口叠加，试点无法落地'
new = '含人力则底座无人运营；三个已定编制与两个无来源岗位的缺口叠加，试点无法落地'
if old in t:
    t = t.replace(old, new, 1)
    print('表一已改')
else:
    print('WARN')
old2 = '| 5 | 平台架构与算力运维 2 个岗位无来源 | 核心小组 6 人中这 2 岗无内部转岗来源 | 底座从零建必须有平台运维责任方，否则建完无人维护 | 集团人力、产业发展部 | 报审前 |'
new2 = '| 5 | 平台架构与算力运维 2 个岗位无来源 | 核心小组 6 人中这 2 岗无内部转岗来源，也不在已定新增编制中 | 底座从零建必须有平台运维责任方，否则建完无人维护 | 集团人力、产业发展部 | 报审前 |'
if old2 in t:
    t = t.replace(old2, new2, 1)
    print('表一第 5 行已改')
else:
    print('WARN2')
io.open(md, 'w', encoding='utf-8', newline=chr(10)).write(t)