import io, os, sys, shutil, json
sys.stdout.reconfigure(encoding='utf-8')
folder = r'D:\\产业发展部\\项目\\集团企业级AI平台'

# 1) 归档 v2.0
arc = os.path.join(folder, '_归档_v2.0')
os.makedirs(arc, exist_ok=True)
for f in ['安逸集团AHL（企业级AI平台）2027年立项规划方案_v2.0_2026-12-07.docx',
          '安逸集团AHL_AI平台_2027立项规划测算表_v2.0_2026-12-07.xlsx']:
    src = os.path.join(folder, f)
    if os.path.exists(src):
        shutil.move(src, os.path.join(arc, f))
        print('archived:', f)

# 2) 项目索引回写 v3.0
p1 = os.path.join(folder, '00_集团企业级AI平台_文件索引.md')
t1 = io.open(p1, encoding='utf-8').read()
blk = """

## 十一、2027 年建设规划 v3.0（底座从零建版，2026-12-08）

**《集团企业级AI平台（AI与数据中台）2027年建设规划方案_v3.0_2026-12-08.docx》**（16 页｜2 表｜公文版式）

- **版本变更与依据**：根据 Eric 2026-12-08 明确告知——集团当前没有 AI 底座，本项目是集团层面从零建设。正文开篇重写为能力现状，底座建设列入 80 万元之内。
- **正本依据**：《安逸集团企业级AI平台项目立项报告_v3.0.md》第 9 段原文「集团至今没有一套自持、可训练、可迭代的大模型底座」；《总体建设方案_v0.1.md》第 79 行「算力、模型、Agent 运行时、知识库、评估、审计 → 归「AI 与数据中台」」
- **预算分配**：合计 80 万元（建设与服务外包费用全口径，不含新增人力）。底座一次性建设 26 万（路由网关 5、语料治理与密级标注 6、领域微调与评测集 6、AIP 计量原始账与内部结算价目 5、评估与审计平台 4）；场景建设 34 万；运行类 20 万。
- **底座边界**：不训通用大模型、不自持服务器与算力资产、不自研通用 Agent 框架；算力按量结算并设年度上限，严禁年包干。
- **收入覆盖**：口径一（集团现金） 0／44／237 万；口径二（含内部结算）覆盖倍数 0.43／3.33／7.54，三年累计 3.77 倍。**2028、2029 为「预算维持 80 万、试点扩量」假设下的推算，非既成事实**，对外披露一律用口径一。
- **新增待决事项**：底座自建范围与 AI-RMS（86 万元）、数字化中台二期的边界；平台架构与算力运维 2 个岗位无内部转岗来源；集团 43.5 万元 AI 与数据中台模块额度与本项目的关系。
- **工作源**：`anyi-ops-kb/07_战略与改革/2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md`

**《集团企业级AI平台_2027建设规划测算表_v3.0_2026-12-08.xlsx》**（25 KB｜8 个工作表）

- 00 读我与口径（含建设前提、定版状态、可复算参数）/ 01 总体架构四层 / 02 年度推进计划 / 03 预算测算 / 04 收入覆盖与 TOKEN 循环 / 05 试点设计 / 06 招采与审批 / 07 待决问题与风险

"""
if '2027 年建设规划 v3.0' not in t1:
    io.open(p1, 'w', encoding='utf-8', newline=chr(10)).write(t1.rstrip() + chr(10) + blk)
    print('project index updated')
else:
    print('project index already')

# 3) KB 索引
p2 = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革\\00_AI与数据中台_文件索引.md'
t2 = io.open(p2, encoding='utf-8').read()
row = '| 集团企业级AI平台_2027 年建设规划方案 v3.0（底座从零建，2026-12-08） | 12-08 | **根据 Eric 明确告知重新定位：集团当前无 AI 底座，本项目是从零建设**。底座一次性建设 26 万进入 80 万预算；不训通用大模型、不自持算力资产；收入覆盖与口径不变（2028、2029 为扩量假设推算）。正式件：发展部/项目/集团企业级AI平台/同名 docx；测算表：同目录 xlsx | 现行 |'
if '2027 年建设规划方案 v3.0' not in t2:
    lines = t2.split(chr(10))
    for i, l in enumerate(lines):
        if l.startswith('| 文件 | 时间 |') and i + 1 < len(lines):
            lines.insert(i + 1, row)
            break
    io.open(p2, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))
    print('KB index updated')
else:
    print('KB index already')