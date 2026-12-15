# 多知识库图谱：建图与收口（2026-12-15 新增）

> 适用场景：知识库从一个目录变成**多个载体**（正本／归档／历史／重复副本）之后，如何让图谱覆盖全部载体，
> 并保证「新增载体忘了建图」会被抓住。

## 背景：为什么原管线不够用

2026-12-09 的图谱（`安逸知识图谱_2026-12-09`）用 `output/graphify_anyi/build_all.py` 建，
目录清单是**手写**的 `PRIORITY` 列表，只覆盖 `anyi-ops-kb` 的 16 个子目录 ＋ `D:\产业发展部` 的 40 个目录。

2026-12-15 知识库治理盘点发现：磁盘上有 **13 个知识载体**，其中 **7 个完全在图外**
（`Hotel-Industry-KB`、`memory/hotel-industry`、`knowledge/hotel-industry`、`knowledge/hotel-standards`、
`knowledge/bashu-culture`、`memory/酒店行业`、`AnYi-KB`、`universal-kb`）。后果：

- 我能查到的只是旧快照 —— 实测 `query "酒店分级分类基准参数体系"` 仍然指向
  `酒店分级分类基准参数体系_v2.0_2026-09-29.md`，而该件当日已归档进 `_归档_历史版本/`
- **「图谱是最新的」这个假设是假的**，而没有任何机制会告诉我

## 新管线（注册表驱动）

### ① 建图：`output/graphify_anyi/build_kb_graph.py`

    python output/graphify_anyi/build_kb_graph.py --plan              # 只列计划（哪些待建、哪些 cached、哪些明确排除）
    python output/graphify_anyi/build_kb_graph.py --build --workers 4  # 建图

- **载体清单来自 `toolbox/kb_registry.py`**（治理规则 G2：状态必须可复算，不得手写计数）
- 逐目录跑 `graphify.exe <dir> --model deepseek-chat --no-viz`，产物从 `<dir>/graphify-out` 移到
  `output/graphify_anyi/graphs/<tag>/`；**已存在 graph.json 的走 cached，不重复建**
- **明确不建图的载体要在日志里写理由**（当前：分叉副本／发布层 obsidian-vault／系统目录／容器）
- `--plan` 是必跑的第一步 —— 先看清范围再花钱

### ② 收口：`output/graphify_anyi/finalize_kb_graph.py`

    python output/graphify_anyi/finalize_kb_graph.py

流程：merge-graphs（带 `--previous` 保社区 ID 稳定）→ 实体归一（canonicalize）→ 重新聚类 →
LLM 社区命名（MiniMax-M2.5，batch-size 16，concurrency 2）→ 导出交互 HTML → 同映射分析 →
同步交付包 `D:\产业发展部\项目\安逸知识图谱_2026-12-15\`

### ③ 断言 C90（防再漂移）

`toolbox/selfcheck.py` 的 C90：每个**正本**载体必须在 `graphs/` 下有对应分图，
且合并正本 `安逸知识图谱_graph_v2.3.json` 必须存在、规模不得低于基线（节点 ≥15000、边 ≥20000）。

## 成本实测

| 规模 | 耗时 | 成本 | 产出 |
|---|---|---|---|
| 18 文件（knowledge/bashu-culture） | 314 秒 | $0.14 | 310 节点 / 503 边 / 10 社区 |
| 341 文件（14 个缺失载体） | 约 30 分钟（4 线程） | $2–5 | 见交付包 |

后端：`GRAPHIFY_BACKEND=deepseek` ＋ `--model deepseek-chat`。社区命名另走
`GRAPHIFY_BACKEND=openai` ＋ `OPENAI_BASE_URL=https://api.minimax.chat/v1` ＋ `MINIMAX_API_KEY`。

## 检索纪律（配合 MEMORY 的「先查图谱，再翻原文」）

    graphify query "<问题>" --graph <graph.json> --depth 2 --budget 900
    graphify path "A" "B" --graph <graph.json>
    graphify explain "X" --graph <graph.json>
    graphify god-nodes --top 20 --graph <graph.json>

- **query 返回每条带 `src`（源文件路径）＋ `loc`（章节）＋ `community`（社区名）** —— 这三项就是可溯源性
- 小分图 query 约 4–5 秒；全库大图约 20 秒
- **图谱只用于定位，不用于定案** —— 结论仍须回原文核对（节点里的 `src` 给出原文路径）
- 命中的是**旧版本文件**是常见陷阱：图谱是快照，改了目录不重建就会查到过期件

## 纪律（勿改回）

1. **载体清单只能来自注册表**，不得手写目录列表 —— 手写清单就是下一个「硬编码口径」
2. **建图前先 `--plan`**，看清范围与成本再动手
3. **不建图的载体要写理由**，不能默默不建
4. **合并必带 `--previous`**，否则社区 ID 全变，我自己在记忆里的社区编号会失效
5. **建完必跑 C90**，并把新正本路径写回 MEMORY 的检索纪律段
6. 图谱有 MOC 与社区命名时，**先查图再翻文件**；纯找一句话用 grep（graphify query 17–21 秒且返回上百节点）
