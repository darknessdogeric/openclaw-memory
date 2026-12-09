---
name: ahl-graph
description: AHL 知识图谱 —— 把 AHL 项目的概念体系与源代码建成可随时调阅的图：代码依赖、概念关系、产品标识体系。触发：AHL 是什么、AHL 架构、AHL 某个产品码在哪实现、AHL 图谱、查 AHL 文档、AGENT/SKILL 体系、数据底座、产品清单、架构图、代码依赖、AHL 概念关系、AHL 进度查证。
---

# ahl-graph（AHL 知识图谱）

> 资产位置：`D:\B166ER-openclaw\workspace\AHL项目\_图谱\`（图数据 ＋ 交互视图 ＋ 概念清单 ＋ 索引）
> 查询入口：`python skills/ahl-graph/scripts/ahl_q.py <命令>`
> 建成方式：output/graphify_anyi/build_ahl_graph.py（代码走 AST ＋ 概念走语义抽取 ＋ 合并归一命名）

## 何时用

- 问「AHL 的 X 是什么／在哪定义／和谁有关」→ 先查图谱定位，再回原文读
- 问「AHL 某个产品码（AHL-BO-001 等）在哪些文档出现、对应哪个模块」
- 问「AHL 的架构分层与代码依赖关系」
- 任何「AHL 现在到底有多少东西、覆盖哪些文件」的核查类问题

## 命令

    python skills/ahl-graph/scripts/ahl_q.py stats        # 规模 ＋ 新鲜度（距今天数）
    python skills/ahl-graph/scripts/ahl_q.py query "渠道主权如何落到单店" --depth 2 --budget 1500
    python skills/ahl-graph/scripts/ahl_q.py query "SKILL 体系" --seed AHL-BO-001   # 收窄用
    python skills/ahl-graph/scripts/ahl_q.py god --top 25  # 枢纽节点
    python skills/ahl-graph/scripts/ahl_q.py path "A" "B"  # 两节点最短路径
    python skills/ahl-graph/scripts/ahl_q.py explain "某个实体"
    python skills/ahl-graph/scripts/ahl_q.py concepts      # 产品标识体系（确定性盘点）
    python skills/ahl-graph/scripts/ahl_q.py find "关键词" # 按文件名找文档

## 纪律

1. **图谱只定位，不定案**：图里的关系是工具抽取的结果，可能错；结论仍须回原文核对。
2. **查询要收窄**：宽问题会返回几百个节点；用 --seed 指定起点，或降 depth/budget。
3. **先看 stats 的新鲜度**：距今超过 30 天说明语料已变，应重跑 build_ahl_graph.py 再用。
4. **概念清单是确定性结果**：产品码/SKILL/AGENT 的盘点用正则得到，可直接引用；语义关系部分不可当结论。

## 维护

- 语料变更后：python output/graphify_anyi/build_ahl_graph.py（重建 ＋ 合并 ＋ 归一 ＋ 命名）
- 概念清单重算：python output/graphify_anyi/ahl_product_ids.py
- 自检断言 C82 守住「图谱在位 ＋ 距今不超过 30 天」
