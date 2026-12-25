"""
save_phase8.py · Phase 8 · 永久沉淀 R123 + R124 (今日海报迭代经验)
- R123: 信息图禁止堆叠排比 (工作链式呈现)
- R124: 版面平衡铁律 (头重脚轻 + 字号放大 + 均匀分布)
"""
from pathlib import Path

RULES_MD = Path(r"C:\Users\ericz\.self-improving\rules.md")
RULES_DIR = Path(r"C:\Users\ericz\.self-improving\rules")

NEW_RULES = [
    {
        "id": "R123",
        "title": "信息图禁止堆叠排比 · 工作链式呈现",
        "category": "视觉/水印",
        "priority": "P0",
        "created": "2026-06-24",
        "trigger": "Eric 16:53 '结构不应该是堆叠排比, 应该是逻辑贯通. 应该说工作链式的呈现.'",
        "content": """### 反模式 (禁止)
- ❌ 12 大类网格堆叠 (v1 失败案例)
- ❌ 10 个工具清单 (虽然有数字佐证, 但结构是平行)
- ❌ 5 大原则并列 / 4 个维度平行展示
- ❌ "我有啥" 思维 (展示型)

### 正例 (强制)
- ✅ 时间轴 (有方向)
- ✅ 5 阶段工作链 (接收→判断→执行→产出→沉淀)
- ✅ 因果链 (输入→输出)
- ✅ 流程图 (有箭头)
- ✅ "我怎么工作" 思维 (能力型)

### 决策检查 (做信息图前必问)
1. **核心逻辑是什么?** (因果链 / 时间轴 / 流程)
2. **回答什么问题?** ("我有啥" 还是 "我怎么工作")
3. **结构选择**:
   - 工作链 / 时间轴 → 5 阶段
   - 对比 → 2 列对照
   - 进化 → 阶梯图
   - 关系 → 网络图
   - **避免**: 单纯网格清单

### 案例对比

| 案例 | v1 失败 | v2/v3 成功 |
|------|---------|------------|
| 主题 | B166ER 技能库 | B166ER 工作链 |
| 结构 | 12 类网格 | 5 阶段时间轴 |
| 回答问题 | "你有啥?" | "你怎么工作?" |
| 视觉 | 平行堆叠 | 因果贯通 |
| Eric 反馈 | "堆叠排比" | (接受) |

### 历史教训
- v1 6/24 14:00 第一版: 12 大类网格 → Eric 拒绝
- v2 6/24 16:53 工作链 → Eric 接受结构但说"头重脚轻"
- v3 6/24 16:59 调整字号 + 均匀分布 → Eric 接受
- **规律**: 信息图 = 工作流呈现, 不是 SKU 展示
""",
    },
    {
        "id": "R124",
        "title": "信息图版面平衡铁律",
        "category": "视觉/水印",
        "priority": "P1",
        "created": "2026-06-24",
        "trigger": "Eric 16:59 '排版的问题. 头重脚轻了. 字号放大, 内容在页面布置均匀.'",
        "content": """### 触发条件
- 输出 9:16 朋友圈 / 16:9 PPT / 任何信息图海报
- 多卡片布局 (工作链 / 阶段展示 / 时间轴)

### 铁律 4 条

#### 1. 顶部占比 ≤ 35% 页面高度
- KPI 行 + 主标题 ≤ 400px (1920px 设计稿)
- 不要堆砌 eyebrow + title + subtitle + meta

#### 2. 主体占 ≥ 55% 页面
- 多卡片布局的主体 ≥ 1000px (1920px 设计稿)
- 卡片 min-height 一致 (等高美学)

#### 3. 底部 ≤ 120px
- Footer 标语 + 圆章 + 元数据
- 不重复主标题信息

#### 4. 字号规范 (设计稿 1080px 宽 → 朋友圈 360px 缩放)
| 元素 | 最小 | 推荐 |
|------|------|------|
| 主标题 h1 | 80px | **88px** |
| KPI 数字 | 60px | **78px** |
| 阶段/卡片名 | 30px | **36px** |
| 描述 | 16px | **20px** |
| Evidence/辅助 | 13px | **15px** |
| 圆点编号 | 18px | **22px** |
| 标签/角标 | 11px | **12px** |

### 头重脚轻诊断 SOP
```
顶部高度 > 35% × 总高 → 头重 (压缩 eyebrow/subtitle)
主体高度 < 45% × 总高 → 脚轻 (卡片加内容/字号放大)
卡片高度不均 (差异 > 30%) → 不均匀 (统一 min-height)
```

### 案例
- v3 6/24 16:59 海报:
  - 顶部: 100px (B标) + 140px (KPI) + 220px (标题) = 460px (24%) ✅
  - 主体: 5×200px = 1000px (52%) ✅
  - 底部: 100px (footer) + 130px (圆章) = 230px (12%) ✅
  - **总体平衡**, Eric 接受

### 工具
- 设计稿 1920px → 朋友圈缩放后字清晰 (≥13px in 360px width)
- Edge headless 截图 → 验证
- Playwright device_scale_factor=2 → Retina (2160×3840)

### Eric 决策模式 (R124 关键洞察)
- 字号不是装饰, 是可读性
- 排版不是审美, 是节奏
- 顶部不堆砌, 主体不稀释, 底部不重复
""",
    },
]

def append_rules():
    content = RULES_MD.read_text(encoding="utf-8")
    
    if "R124_信息图版面平衡铁律" in content:
        print("R123/R124 already exist, skipping")
        return
    
    today = "2026-06-24"
    
    new_text = f"\n\n---\n\n## Phase 8 新规则 (2026-06-24 永久沉淀)\n\n"
    new_text += f"> **触发**: 今日下午海报 v1→v2→v3 三次迭代经验\n"
    new_text += f"> **核心**: 工作链式呈现 + 版面平衡 + 字号放大\n\n"
    
    for r in NEW_RULES:
        new_text += f"## {r['id']}_{r['title']} ({today} 永久)\n\n"
        new_text += f"> **类别**: {r['category']} | **优先级**: {r['priority']} | **触发**: {r['trigger']}\n\n"
        new_text += r['content']
        new_text += "\n\n"
    
    content += new_text
    RULES_MD.write_text(content, encoding="utf-8")
    return len(NEW_RULES)

def create_individual_files():
    created = []
    for r in NEW_RULES:
        rid = r["id"]
        fpath = RULES_DIR / f"{rid}.md"
        related_rs = ", ".join([x["id"] for x in NEW_RULES if x["id"] != rid])
        frontmatter = f"""---
id: {rid}
id_unique: {rid}
title: "{r['title']}"
category: "{r['category']}"
status: "active"
priority: "{r['priority']}"
created: "{r['created']}"
updated: "2026-06-24"
source: "rules.md (Phase 8 沉淀)"
related_rs: "{related_rs}, R116, R117, R118"
tags:
  - rules
  - {r['category']}
  - 海报
  - 视觉
  - phase8
---

"""
        body = f"# {rid} · {r['title']}\n\n"
        body += f"> **创建**: {r['created']} | **状态**: active | **优先级**: {r['priority']} | **类别**: {r['category']}\n"
        body += f"> **触发**: {r['trigger']}\n\n"
        body += r['content']
        body += f"\n---\n\n> 本规则由 save_phase8.py 自动生成 · 2026-06-24\n"
        fpath.write_text(frontmatter + body, encoding="utf-8")
        created.append(fpath)
    return created

def main():
    print("="*60)
    print("Phase 8: 永久沉淀 R123 + R124 (今日海报迭代经验)")
    print("="*60)
    
    n = append_rules()
    if n:
        print(f"OK: {n} rules appended to rules.md")
    
    files = create_individual_files()
    for f in files:
        print(f"OK: {f.name} ({f.stat().st_size} bytes)")

if __name__ == "__main__":
    main()