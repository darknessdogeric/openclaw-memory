# 00_AHL 图谱索引

> 生成日期：2026-12-10 ｜ 图谱版本：v1.0 ｜ 引擎：graphify 0.9.128
> 语料：AHL项目 全量（代码层 AST ＋ 概念层语义抽取，合并后做实体归一与社区命名）
> 规模：**1405 节点 / 1729 关系 / 122 社区** ｜ 语料：代码 9 文件 ＋ 文本 270 文件 ｜ 分图 7

## 一、文件

| 文件 | 说明 |
|---|---|
| ahl_graph.json | 合并图数据（代码 ＋ 概念，已归一） |
| ahl_graph.html | 交互式视图（社区聚合，浏览器直接打开） |
| ahl_graph_stats.json | 规模与建成时间 |
| AHL_产品概念清单_v1.0.md | 产品标识体系盘点（确定性抽取，可直接引用） |
| ahl_concept_inventory.json | 概念 ↔ 文档映射（机器可读） |

## 二、怎么查（随时可调阅）

    python skills/ahl-graph/scripts/ahl_q.py stats
    python skills/ahl-graph/scripts/ahl_q.py query "渠道主权如何落到单店" --depth 2 --budget 1500
    python skills/ahl-graph/scripts/ahl_q.py query "SKILL 体系" --seed AHL-BO-001
    python skills/ahl-graph/scripts/ahl_q.py god --top 25
    python skills/ahl-graph/scripts/ahl_q.py path "A" "B"
    python skills/ahl-graph/scripts/ahl_q.py explain "实体名"
    python skills/ahl-graph/scripts/ahl_q.py concepts
    python skills/ahl-graph/scripts/ahl_q.py find "关键词"

## 三、纪律

1. 图谱只定位，不定案：关系是工具抽取的结果，可能错；结论仍须回原文核对。
2. 查询要收窄：宽问题会回几百个节点；用 --seed 或降 depth/budget。
3. 先看 stats 的新鲜度：距今超 30 天说明语料已变，应重建。
4. 概念清单是确定性结果（正则抽取），可直接引用；语义关系部分不作结论。

## 四、维护

- 重建：python output/graphify_anyi/build_ahl_graph.py
- 概念清单重算：python output/graphify_anyi/ahl_product_ids.py
- 自检断言 C82 守住「图谱在位 ＋ 规模达标 ＋ 距今不超过 30 天」
