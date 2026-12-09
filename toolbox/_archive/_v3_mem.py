import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
mp = os.path.join(ROOT, 'memory', '2026-12-08.md')
add = """
# 2026-12-08

## 14:13 【Eric：集团没有 AI，从 0 开始建设，开篇不能写不含基座与大模型微调】→ 重定位 v3.0

**我错在哪里**：把 2026-10-30 纪要里「各子企业基于集团统一大模型开发专属智能体」读成了「集团已有统一大模型」。那句是**要求建**，不是**已经建**。于是 v1.0/v2.0 把底座从 80 万里剔了出去。

**反证在我自己的正本里**：
- 《立项报告 v3.0》第 9 段：「集团至今没有一套自持、可训练、可迭代、可持续演进的大模型底座，也没有沉淀集团自己的酒店行业语料资产」
- 《立项报告 v3.0》预算表：本地大模型构建与迭代约 30、算力与模型服务约 22、计量与套餐体系约 20——底座本来就在这个项目账上
- 《总体建设方案 v0.1》第 79 行：算力、模型、Agent 运行时、知识库、评估、审计 → 归「AI 与数据中台」（2027 已列 43.5 万元模块），由产业发展部承建
- 《立项报告 v3.0》第 45 行：基座模型可选 Qwen3 系列开源权重——是选型，说明底座不存在

**真正的约束是这么回事**：80 万装不下「底座从零建 + 两个场景方向」的全量版本。先计账（正本 v3.0 里光底座三项就 72 万），再切。

**切法判断**：取「底座最小可用 + 两方向薄版」。
- 第一年只建最小可用底座：商用 API 打底，私有模型只做敏感与领域算法必需部分，不训通用大模型（不训通用大模型也是正本红线的既定路线）。
- 预算：底座一次性建设 26 万（路由网关 5、语料治理与密级标注 6、领域微调与评测集 6、AIP 计量原始账与内部结算价目 5、评估与审计平台 4）、场景建设 34 万、运行类 20 万，合计 80 万。
- 收入侧数字不变：口径一 0／44／237 万，口径二 0.43／3.33／7.54 倍，三年累计 3.77 倍。

**新增的待决事项**（九项）：底座自建范围与 AI-RMS（86 万元）、数字化中台二期的边界；平台架构与算力运维 2 个岗位无内部转岗来源（正本原文已标为缺口，底座从零建后更严重）；集团 43.5 万元 AI 与数据中台模块额度与本项目的关系（否则两处预算重复）。

<!-- project: github.com/darknessdogeric/openclaw-memory -->
"""
if os.path.exists(mp):
    m = io.open(mp, encoding='utf-8').read()
else:
    m = ''
if '底座从零建' not in m:
    io.open(mp, 'w', encoding='utf-8', newline=chr(10)).write(m.rstrip() + chr(10) + add)
    print('memory 12-08 written')
else:
    print('already')

reg = os.path.join(ROOT, 'anyi-ops-kb', '09_来源材料', '00_定版信息登记表.md')
t = io.open(reg, encoding='utf-8').read()
row = '| D01 | 集团当前无 AI 大模型底座，2027 年项目为集团层面从零建设 | Eric 明确告知确定 | 2026-12-08 | 不适用 | ④ Eric 明确告知 | 不适用 | 是（2026-12-08） |'
if '| D01 |' not in t:
    lines = t.split(chr(10))
    for i, l in enumerate(lines):
        if l.startswith('| 编号 |') and i + 1 < len(lines):
            lines.insert(i + 1, row)
            break
    io.open(reg, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))
    print('定版信息登记表已登记 D01')
else:
    print('已登记')