import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md')
t = io.open(md, encoding='utf-8').read()

old = '| 诊扈缺失 | 错误无人发现 | 评测集与回归由集团掌握，为验收与上线准入条件 |'
new = '| 模型资产流失 | 权重或语料未按约归档 | 合同约定模型与语料资产归集团并逐项签收；评测集由集团掌握 |'
if old in t:
    print('表二存在且不同格式')
else:
    print('WARN 表二未匹配')