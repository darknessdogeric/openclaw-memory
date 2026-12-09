import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
gen = os.path.join(ROOT, 'toolbox', '_archive', 'build_ahl_2027_model_v3.py')
t = io.open(gen, encoding='utf-8').read()

reps = [
    ('核心小组 6 人由现有人员转岗、兼岗与内部培养；平台架构与算力运维 2 个岗位目前无来源',
     '核心小组 6 人：微调工程师与收益算法专家为新增编制（AI-RMS 请示口径已定），其余 4 人为内部转岗与内部培养；平台架构与算力运维 2 个岗位目前无来源'),
    ('全部转岗、兼岗与内部培养，成本走部门人力口径，不占 80 万；平台架构与算力运维 2 个岗位目前无来源，须另行报编',
     '两个岗位为新增编制（依 AI-RMS 请示口径已定），其余 4 人为内部转岗与内部培养，成本走部门人力口径，不占 80 万；平台与运维岗位缺口须另行报编'),
]
n = 0
for o, w in reps:
    if o in t:
        t = t.replace(o, w, 1)
        n += 1
print('replaced', n, 'of', len(reps))
io.open(gen, 'w', encoding='utf-8', newline=chr(10)).write(t)