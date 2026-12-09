import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
gen = os.path.join(ROOT, 'toolbox', '_archive', 'build_ahl_2027_model_v3.py')
t = io.open(gen, encoding='utf-8').read()
old = '["人力安排", "核心小组 6 人全部转岗、兼岗与内部培养，人力成本走部门人力口径，不占 80 万；平台架构与算力运维 2 个岗位目前无来源，须另行报编"],'
new = '["人力安排", "核心小组 6 人：微调工程师与收益算法专家为新增编制（依 AI-RMS 请示口径已定），其余 4 人为内部转岗与内部培养；人力成本走部门人力口径，不占 80 万；平台架构与算力运维 2 个岗位目前无来源，须另行报编"],'
if old in t:
    t = t.replace(old, new, 1)
    print('xlsx 人力行已改')
else:
    print('WARN xlsx')
old2 = '["人力安排", "核心小组 6 人由现有人员转岗、兼岗与内部培养；平台架构与算力运维 2 个岗位目前无来源，须另行报编", "人力成本走部门人力口径，不占 80 万；缺口另行报编"],'
new2 = '["人力安排", "核心小组 6 人：微调工程师与收益算法专家为新增编制（AI-RMS 请示口径已定），其余 4 人为内部转岗与内部培养；平台架构与算力运维 2 个岗位目前无来源", "人力成本走部门人力口径，不占 80 万；平台与运维缺口另行报编"],'
if old2 in t:
    t = t.replace(old2, new2, 1)
    print('xlsx 00 页已改')
else:
    print('WARN xlsx 00')
io.open(gen, 'w', encoding='utf-8', newline=chr(10)).write(t)