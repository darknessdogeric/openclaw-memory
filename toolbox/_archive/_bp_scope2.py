import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
old = '五个场景应用构成。底座提供多模型接入与路由、集团语料治理与密级标注、领域微调与评测集、AIP 计量原始账与内部结算价目、评估与审计平台五项能力；AGENT 矩阵提供业务 AGENT、通用工具 AGENT 与治理 AGENT 三类；场景应用先做内部办公、数据分析、经营分析、收益管理、获客雷达五个方向。'
new = '五个场景应用构成。底座提供多模型接入与路由、集团语料治理与密级标注、领域微调与评测集、AIP 计量原始账与内部结算价目、评估与审计平台五项能力；AGENT 矩阵提供业务 AGENT、通用工具 AGENT 与治理 AGENT 三类；场景应用先做内部办公、数据分析、经营分析、收益管理、获客雷达五个方向。\u3000\u672c计\5212书讨论的是五个场景的完整商业闭环，4e0d等于 2027 年全部投入；2027 年实际投入范围与 2027 年建设规划方案 v3.0 一致，即先做内部办公与收益管理，数据分析与经营分析随底座同步用于内部办公，获客雷达在完成数据源可行性判断后再决定是否启动。'
if old in t:
    t = t.replace(old, new, 1)
    print('范围边界已补充')
else:
    print('WARN')
io.open(md, 'w', encoding='utf-8', newline=chr(10)).write(t)