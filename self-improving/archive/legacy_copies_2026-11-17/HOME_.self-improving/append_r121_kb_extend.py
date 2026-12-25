"""
append_r121_kb_extend.py · Phase 6 · 知识库扩充永久体系
- R121 永久规则 (扩充 SOP)
- KB-INDEX.template 通用模板
- build_new_library.py 通用脚本
"""
from pathlib import Path

RULES_MD = Path(r"C:\Users\ericz\.self-improving\rules.md")
RULES_DIR = Path(r"C:\Users\ericz\.self-improving\rules")
KB_TPL = Path(r"C:\Users\ericz\.self-improving\KB-INDEX.template.md")
BUILD_TPL = Path(r"C:\Users\ericz\.self-improving\build_new_library.py")

R121_TEXT = """## R121_知识库扩充永久体系 · 2026-06-24 永久

> **触发**: Eric 15:02 "如果以后知识库扩充也能纳入这个体系么?"
> **核心**: **任何新知识库都能用同一套 SOP 并入**

### 3 种扩充场景

#### 场景 A: 现有库增加文件 (最常见)

```bash
# 1. 在现有库目录加新 .md
# 例: workspace/knowledge/hotel-industry/28-new-topic.md
# 2. 用 build_*.py 重跑 (自动加 frontmatter + 重新生成 .base)
python workspace/knowledge/hotel-industry/build_knowledge_base.py
# 3. Obsidian 自动发现新文件 + 新视图
```

#### 场景 B: 新建一个知识库 (e.g. blog / meetings / projects)

```bash
# 1. 创建新目录
mkdir workspace/new-library/

# 2. 复制通用模板
cp ~/.self-improving/KB-INDEX.template.md workspace/new-library/README.md
cp ~/.self-improving/build_new_library.py workspace/new-library/build_base.py

# 3. 编辑 build_base.py 填 LOCATION + FILTERS

# 4. 跑生成 frontmatter + .base
python workspace/new-library/build_base.py

# 5. 更新 B166ER-KNOWLEDGE-GRAPH.base (手动加新库到 LIBRARIES 列表)
```

#### 场景 C: 子目录结构 (像 hotel-standards 那样 8 部门)

```bash
# build_*.py 用 rglob("*.md") 跨子目录扫描
# 顶层 README 用作导航
# 每个子目录的 frontmatter 用 dept_code/dept_name 区分
# .base 用 groupBy 分类
```

### frontmatter 必填字段 (P0 永久)

```yaml
---
id: "唯一短 ID"           # R60 / ADR-001 / KB-01 / T-xxx / S-xxx
title: "标题"
category: "类别"
status: "active|pending|deprecated"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
source: "相对路径"
tags:
  - {库名}
  - {category}
---
```

### frontmatter 可选字段 (按库类型)

| 字段 | 适用 |
|------|------|
| priority: P0/P1/P2 | 规则库 (R) |
| impact: 高/中/低 | 决策库 (ADR) |
| lifecycle_phase: 投/融/建/管/退 | 知识库 (酒店) |
| doc_type: SOP/P&P/Other | 知识库 (SOP) |
| accommodation_type: ... | AHL 架构 |
| agent_type: C端/B端 | AHL 架构 |
| dept_code: 01-front-office | SOP 库 |
| size_kb: 12.3 | 所有库 |
| related_rs: "R60, R61" | R/ADR 库 |
| related_adrs: "ADR-001" | R/KB 库 |
| related_skills: "skill_id" | toolbox 库 |
| version: v1.0 | 所有库 |

### .base 视图标准模板 (P0 永久)

```yaml
filters:
  and:
    - 'file.ext == "md"'
    - 'file.inFolder("{LIBRARY}")'
    - 'file.name != "README.md"'
    - 'file.name != "INDEX.md"'
    - 'file.name != "{LIBRARY}.base"'

views:
  - ALL 全部文件       (table, 含 file.size)
  - BY CATEGORY 按类别 (table + groupBy)
  - BY STATUS 按状态   (table + groupBy)
  - RECENT 最近更新    (table, mtime < 90)
  - LARGEST Top 10     (按 size_kb)
```

### 7 库主索引 (B166ER-KNOWLEDGE-GRAPH.base) 更新规则

新库添加后,**必须**更新 workspace/B166ER-KNOWLEDGE-GRAPH.py:
```python
LIBRARIES = [
    ("R 规则库", "~/.self-improving/rules/", "rules"),
    ("ADR 决策库", "ADR/", "ADR"),
    ...
    ("新库名", "新库路径/", "新目录名"),  # 加这一行
]
```

### 历史教训

- 6/24 第一次跑 skills/ 时中断 (39/134) - **应该有进度保存机制**
- 6/24 v3 误解概念 - **概念型内容必须 5 问澄清**
- 6/24 临时文件混入 - **必须智能过滤 (size > 2KB + exclude patterns)**

### 永久承诺

- 任何知识库扩充, 都遵循"备份 → frontmatter → .base → 验证"4 步
- 不破坏现有结构
- 不覆盖原文件
- 智能过滤临时文件
- 接受 Eric 反馈立刻修正
"""

def append_r121():
    content = RULES_MD.read_text(encoding="utf-8")
    today = "2026-06-24"
    
    # 检查是否已存在
    if "R121_知识库扩充永久体系" in content:
        print("R121 already exists, skipping")
        return
    
    new_text = f"\n\n---\n\n## Phase 6 新规则 (2026-06-24 永久)\n\n"
    new_text += f"> **触发**: Eric 15:02 '如果以后知识库扩充也能纳入这个体系么?'\n"
    new_text += f"> **核心**: 任何新知识库都能用同一套 SOP 并入\n\n"
    new_text += R121_TEXT
    new_text += "\n\n"
    
    content += new_text
    RULES_MD.write_text(content, encoding="utf-8")
    
    # 创建独立文件
    fpath = RULES_DIR / "R121.md"
    frontmatter = f"""---
id: R121
id_unique: R121
title: "知识库扩充永久体系"
category: "R治理"
status: "active"
priority: "P0"
created: "2026-06-24"
updated: "2026-06-24"
source: "rules.md (Phase 6 沉淀)"
related_rs: "R120, R86"
tags:
  - rules
  - R治理
  - 知识库
  - obsidian-bases
  - phase6
---

"""
    body = f"# R121 · 知识库扩充永久体系\n\n"
    body += f"> **创建**: 2026-06-24 | **状态**: active | **优先级**: P0 | **类别**: R治理\n"
    body += f"> **触发**: Eric 15:02 '如果以后知识库扩充也能纳入这个体系么?'\n"
    body += f"> **核心**: **任何新知识库都能用同一套 SOP 并入**\n\n"
    body += R121_TEXT
    body += f"\n---\n\n> 本规则由 append_r121_kb_extend.py 自动生成 · 2026-06-24\n"
    fpath.write_text(frontmatter + body, encoding="utf-8")
    
    print("OK: R121 appended to rules.md")
    print("OK: R121.md individual file created (" + str(fpath.stat().st_size) + " bytes)")

def write_kb_template():
    """KB-INDEX.template.md - 新建知识库的 README 模板"""
    if KB_TPL.exists():
        print("KB-INDEX.template.md already exists")
        return
    
    content = """# {LIBRARY_NAME} · 知识库索引 v1.0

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
"""
    KB_TPL.write_text(content, encoding="utf-8")
    print("OK: KB-INDEX.template.md created")

def write_build_template():
    """build_new_library.py - 通用脚本模板"""
    if BUILD_TPL.exists():
        print("build_new_library.py already exists")
        return
    
    content = '''"""
build_new_library.py · 通用知识库 frontmatter + .base 生成器
用法:
1. 复制本脚本到新库目录
2. 修改 LOCATION / LIBRARY_NAME / LIBRARY_PREFIX
3. 跑 python build_new_library.py
"""
import re
import sys
from pathlib import Path
from datetime import datetime

# === 配置 (按 R121 永久规则) ===
LOCATION = Path(r"PATH/TO/YOUR/LIBRARY")   # ← 改这里
LIBRARY_NAME = "your-library"               # ← 改这里
LIBRARY_PREFIX = "YL"                       # ← 改这里 (用于 id)
BASE_FILE = LOCATION / (LIBRARY_NAME + ".base")

# frontmatter 字段 (按库类型扩展)
CATEGORY_MAP = {
    # "类别 1": ["关键词1", "关键词2"],
    # "类别 2": ["关键词3"],
}

# 智能过滤 (排除临时文件)
EXCLUDE_PATTERN = re.compile(
    r"^(_|debug_|check_|fix_|v\\d+|test_|verify_|screenshot_|"
    r"render_|dump_|peek_|read_|list_|patch_|clear_|make_|"
    r"finalize_|download_|fetch_|get_|add_|append_|"
    r"self_|fc\\d|fy\\d|ch\\d|"
    r"script\\.|extractor|extract_)"
)

def infer_category(filename, content):
    for cat, patterns in CATEGORY_MAP.items():
        for p in patterns:
            if p.lower() in filename.lower():
                return cat
    return "其他"

def get_size_kb(path):
    return round(path.stat().st_size / 1024, 1)

def add_frontmatter(file_path):
    content = file_path.read_text(encoding="utf-8")
    if content.startswith("---"):
        return False
    
    fname = file_path.name
    cat = infer_category(fname, content)
    size_kb = get_size_kb(file_path)
    
    frontmatter = f"""---
id: "{LIBRARY_PREFIX}-{file_path.stem[:8]}"
title: "{fname.replace(\".md\", \"\")}"
category: "{cat}"
status: "active"
size_kb: {size_kb}
created: "2026-06-24"
updated: "2026-06-24"
source: "{LIBRARY_NAME}/{fname}"
tags:
  - {LIBRARY_NAME}
  - {cat}
---

"""
    file_path.write_text(frontmatter + content, encoding="utf-8")
    return {
        "file": fname,
        "category": cat,
        "size_kb": size_kb,
    }

def write_base(items):
    today = datetime.now().strftime("%Y-%m-%d")
    base_yaml = f"""# {LIBRARY_NAME}.base · {LIBRARY_NAME} 数据库视图
# Generated by build_new_library.py · {today}

filters:
  and:
    - 'file.ext == "md"'
    - 'file.inFolder("{LIBRARY_NAME}")'
    - 'file.name != "README.md"'

formulas:
  short_id: 'id'
  short_title: 'title'
  cat_short: 'category'

properties:
  formula.short_id:
    displayName: "ID"
  formula.short_title:
    displayName: "标题"
  formula.cat_short:
    displayName: "类别"

summaries:
  total_count: 'values.count()'
  total_size: 'values.sum()'

views:
  - type: table
    name: "ALL 全部文件 ({len(items)} 个)"
    order:
      - formula.short_id
      - formula.short_title
      - formula.cat_short
      - size_kb
    summaries:
      size_kb: total_size

  - type: table
    name: "BY CATEGORY 按类别"
    order:
      - formula.short_id
      - formula.short_title
      - size_kb
    groupBy:
      property: category
      direction: ASC

  - type: table
    name: "BY STATUS 按状态"
    order:
      - formula.short_id
      - formula.short_title
      - formula.cat_short
      - status

  - type: table
    name: "RECENT 最近更新"
    filters:
      and:
        - '(now() - file.mtime).days < 90'
    order:
      - file.mtime
      - formula.short_id
      - formula.short_title

  - type: table
    name: "LARGEST Top 10"
    order:
      - size_kb
      - formula.short_id
      - formula.short_title
    limit: 10
"""
    BASE_FILE.write_text(base_yaml, encoding="utf-8")
    return BASE_FILE

def main():
    print("="*60)
    print(LIBRARY_NAME + " frontmatter 化 (R121 永久 SOP)")
    print("="*60)
    
    if not LOCATION.exists():
        print("FAIL: LOCATION not found: " + str(LOCATION))
        sys.exit(1)
    
    # 智能过滤
    all_md = sorted([p for p in LOCATION.glob("*.md") if p.name != "README.md" and p.name != "build_new_library.py"])
    candidates = [p for p in all_md if p.stat().st_size > 2000 and not EXCLUDE_PATTERN.search(p.name)]
    
    print("Found " + str(len(candidates)) + " candidate files (>2KB, not temp)")
    
    processed = []
    for f in candidates:
        result = add_frontmatter(f)
        if result:
            processed.append(result)
            print("  " + result["file"] + " -> " + result["category"])
    
    print("\\nWriting " + LIBRARY_NAME + ".base...")
    base = write_base(processed)
    print("  " + str(base))
    print("\\nDone. Update B166ER-KNOWLEDGE-GRAPH.py to include this library.")

if __name__ == "__main__":
    main()
'''
    BUILD_TPL.write_text(content, encoding="utf-8")
    print("OK: build_new_library.py created")

def main():
    print("="*60)
    print("Phase 6: 知识库扩充永久体系")
    print("="*60)
    
    # 1. 追加 R121 到 rules.md
    append_r121()
    
    # 2. 写 KB-INDEX.template.md
    write_kb_template()
    
    # 3. 写 build_new_library.py 通用模板
    write_build_template()
    
    print()
    print("="*60)
    print("Phase 6 complete")
    print("  R121: " + str(RULES_MD))
    print("  R121.md: " + str(RULES_DIR / "R121.md"))
    print("  KB-INDEX.template.md: " + str(KB_TPL))
    print("  build_new_library.py: " + str(BUILD_TPL))
    print("="*60)

if __name__ == "__main__":
    main()