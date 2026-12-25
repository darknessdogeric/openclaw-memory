# {LIBRARY_NAME} · 知识库索引 v1.0

> **设计**: L2 分类入口, 按场景/类别组织
> **覆盖**: {覆盖范围}
> **更新**: {UPDATE_DATE}
> **结构化方式**: Obsidian Bases (.base) + frontmatter

---

## 📁 文件目录

```
{LIBRARY_NAME}/
├── README.md                  # 本文件 (导航)
├── {LIBRARY}.base             # Obsidian Bases 数据库视图
├── 01-{category-1}.md         # 文件命名: NN-类别.md
├── 02-{category-2}.md
├── ...
└── NN-{category-N}.md
```

---

## 🎯 使用指南

### frontmatter 必填字段 (P0 永久)

```yaml
---
id: "{LIBRARY_PREFIX}-NN"
title: "标题"
category: "类别"
status: "active|pending|deprecated"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
source: "{LIBRARY_NAME}/file.md"
tags:
  - {LIBRARY_NAME}
  - category
---
```

### .base 视图 (Obsidian 自动发现)

| 视图 | 用途 |
|------|------|
| ALL 全部文件 | 总览 |
| BY CATEGORY 按类别 | 分类浏览 |
| BY STATUS 按状态 | 状态过滤 |
| RECENT 最近更新 | mtime 过滤 |
| LARGEST Top 10 | 体积最大 |

### 备份原则

```bash
# 每次重构前
Copy-Item -Path "LIBRARY_PATH" -Destination "LIBRARY_PATH.bak-YYYYMMDD-HHMM" -Recurse -Force
```

### 扩充 SOP (R121 永久)

1. **备份**: 先 Copy-Item 到 .bak-YYYYMMDD-HHMM
2. **frontmatter**: 用 build_*.py 给每个文件加 YAML
3. **.base**: 写 Obsidian Bases 数据库视图
4. **验证**: 用 verify_*.py 跑 YAML/统计
5. **更新全局图谱**: 改 workspace/B166ER-KNOWLEDGE-GRAPH.py

---

## 📊 统计摘要

| 指标 | 数值 |
|------|------|
| 专题文档数 | N |
| 总字节数 | ~XXX KB |
| .base 视图数 | M |
| 类别数 | K |

---

## 🔄 更新日志

| 日期 | 版本 | 更新 |
|------|------|------|
| YYYY-MM-DD | v1.0 | 初始创建 (按 R121 SOP) |

---

*本知识库采用 Obsidian Bases 结构化方式 (R120 + R121)*
