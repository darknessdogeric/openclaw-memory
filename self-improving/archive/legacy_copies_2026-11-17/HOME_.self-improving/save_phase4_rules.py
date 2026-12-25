"""
save_phase4_rules.py · Phase 4 · 永久沉淀今日 5 条经验为 R116-R120
"""
import re
from pathlib import Path

RULES_MD = Path(r"C:\Users\ericz\.self-improving\rules.md")
RULES_DIR = Path(r"C:\Users\ericz\.self-improving\rules")

# 5 条新规则: 沉淀今日 6/24 关键经验
NEW_RULES = [
    {
        "id": "R116",
        "title": "信息图字体规则 (朋友圈 9:16)",
        "category": "视觉/水印",
        "priority": "P1",
        "content": """### 触发条件
- 输出 9:16 竖版 1080×1920 海报 (朋友圈 / 小红书 / 抖音 / 视频号)
- 输出 16:9 横版 PPT / 信息图

### 字号规则 (设计稿 1080 宽度 → 朋友圈 360 缩放后)

| 元素 | 设计稿 | 缩放后 | 评价 |
|------|--------|--------|------|
| 主标题 h1 | >=80px | >=27px | 巨大醒目 |
| 副标题 h2 | >=36px | >=12px | 清晰 |
| 卡片标题 | >=25px | >=8px | 关键清晰 |
| 正文 | >=16px | >=5.5px | 清晰 |
| 注释/标签 | >=13px | >=4.3px | 仅辅助 |

### 案例
- 6/24 酒店自营能力海报 v7 (设计 27px → 朋友圈 9px 清晰)

### Eric 反馈
- "字号再加大一点" (10:24)
- "朋友圈就是手机大小, 应该点开就能看到全部内容"
""",
    },
    {
        "id": "R117",
        "title": "概念理解 5 问 (避免 v3 误解)",
        "category": "R治理",
        "priority": "P1",
        "content": """### 触发条件
- Eric 提出新概念 (隐喻 / 范式 / 新词)
- B166ER 准备套用现有框架解释新概念

### 5 问 (概念理解型)
1. 这是某个维度的子项, 还是**主旨**?
2. 概念的对象是什么 (流程 / 环境 / 人 / 关系)?
3. 概念的本质机制是什么 (替代 / 放大 / 解放 / 重塑)?
4. 概念的人/Agent 分工是什么?
5. 这个概念要回答什么问题?

### 教训
- 6/24 v3 误解: 把 "Make Everything Ready for Agent" 理解为"服务能力的子项"
- Eric 纠正: "这个概念应该是整个海报的主旨"
- 实际: Agent 化交互环境, 让人回归人的位置, 服务 = 人与人的交互
""",
    },
    {
        "id": "R118",
        "title": "高概念密度 brief 必须 5 问",
        "category": "R治理",
        "priority": "P1",
        "content": """### 触发条件
- Eric 给的 brief 包含 >=3 个高密度概念 (新词 / 哲学命题 / 隐喻)
- 看似完整 brief 但概念关系不明

### 反模式
- 跳过 5 问直接开干 (v3 失败)
- "Eric 给了完整 brief 就够了" (错!)

### 正例
- 6/24 brief 含 5 个概念: 自营能力 / 4 维 / 平台属性 / AI 趋势 / Make Everything Ready for Agent
- 应该先 5 问澄清概念位置 + 关系, 再开干

### 5 问模板
1. 给谁看?
2. 核心 1 句话?
3. 形式与规模?
4. 有参考样例?
5. 需要包含 B 标 + 水印?
""",
    },
    {
        "id": "R119",
        "title": "概念型海报必须有真实数据",
        "category": "R治理",
        "priority": "P1",
        "content": """### 触发条件
- 输出概念型海报 / 信息图 / 白皮书 (vs 数字型 KPI 报告)

### 反模式
- 概念堆砌: 没有真实数据/案例支撑
- 概念倍数: "AI 放大 10×" "效率提升 50×" (不可验证)

### 正例
- 6/24 酒店自营能力海报:
  - 华住 × 腾讯: 3200+ 门店 "华小 AI" 上线
  - 云迹 HDOS: AI 承接 70% 高频工作
  - 银发族: 3.1 亿 / TGI 130 / 4-5 星偏好
  - 艾媒咨询: 内容社区 51.52% / 本地 50.38%
  - iiMedia 2026 调研数据

### 数据源优先级
1. 真实案例 (华住 / 锦江 / 云迹 / 东呈)
2. 行业报告 (艾媒 / 迈点 / 浩华 / 厚海)
3. 概念倍数 (避免, 不可验证)

### 教训
- 6/24 v2→v3 迭代: 加入数据后才"深化", Eric 才满意
""",
    },
    {
        "id": "R120",
        "title": "B166ER 知识库结构化方法论 (Obsidian Bases)",
        "category": "R治理",
        "priority": "P0",
        "content": """### 触发条件
- B166ER 知识库达到临界规模 (>=20 文件)
- Eric 要求 "知识库" "数据库" "视图" "查询"

### 方法论
1. **frontmatter 化**: 每个文件加 YAML 头 (id/title/category/status/related_x)
2. **.base 视图**: 在每个库根目录写 `.base` YAML 文件 (Obsidian Bases)
3. **多视图**: 7-9 个视图 (ALL / 按类别 / 按状态 / 按时间 / 按角色)
4. **过滤规则**: file.ext + file.inFolder + file.name != "README.md"

### 7 大结构化库 (6/24 完成)
| 库 | 文件 | 视图 | 位置 |
|----|------|------|------|
| 规则层 rules/ | 56 R | 7 | ~/.self-improving/ |
| 决策层 ADR/ | 14 ADR | 7 | workspace/ADR/ |
| 知识层 hotel-industry/ | 27 KB | 9 | workspace/knowledge/ |
| 知识层 hotel-standards/ | 25 SOP | 8 | workspace/knowledge/ |
| 知识层 AHL-AGENT-SKILL/ | 12 架构 | 8 | workspace/ |
| 工具层 toolbox/ | 44 工具 | 6 | workspace/toolbox/ |
| 技能层 skills/ | 134 Skills | 9 | workspace/skills/ |
| **总计** | **312** | **54** | |

### 备份原则
- 每次重构前: Copy-Item -Recurse 到 `<path>.bak-YYYYMMDD-HHMM`
- 不覆盖原文件

### 智能过滤 (避免临时文件 frontmatter 化)
- include: size > 5KB
- exclude: 临时前缀 (_) / 临时模式 (debug_/check_/fix_/v\\d+/test_/verify_/screenshot_/render_/dump_)

### Eric 决策模式 (R120 关键洞察)
- 13:38 "你是为我服务的, 我需要什么你最清楚, 所以你决定"
- 14:29 "你决定, 你推进"
- 14:51 "你决策, 我只要一个更强的你"
- **Eric 不需要更多选项, Eric 需要 B166ER 主动决策 + 执行 + 交付超预期价值**
""",
    },
]

def append_to_rules_md():
    """追加到 rules.md (不覆盖原文件)"""
    content = RULES_MD.read_text(encoding="utf-8")
    
    today = "2026-06-24"
    
    # 构建新规则文本
    new_text = f"\n\n---\n\n## Phase 4 新规则 (2026-06-24 沉淀)\n\n"
    new_text += f"> **来源**: 今日 (6/24) 多 phase 工作沉淀\n"
    new_text += f"> **触发**: Eric 14:51 '你决策, 我只要一个更强的你'\n\n"
    
    for r in NEW_RULES:
        new_text += f"## {r['id']}_{r['title']} ({today} 永久)\n\n"
        new_text += f"> **类别**: {r['category']} | **优先级**: {r['priority']} | **来源**: 今日工作沉淀\n\n"
        new_text += r['content']
        new_text += "\n\n"
    
    # 追加
    content += new_text
    RULES_MD.write_text(content, encoding="utf-8")
    
    return len(NEW_RULES)

def create_individual_files():
    """创建独立的 R 规则 .md 文件"""
    RULES_DIR.mkdir(parents=True, exist_ok=True)
    created = []
    for r in NEW_RULES:
        rid = r["id"]
        fname = f"{rid}.md"
        fpath = RULES_DIR / fname
        
        related_rs = ", ".join([x["id"] for x in NEW_RULES if x["id"] != rid])
        frontmatter = f"""---
id: {rid}
id_unique: {rid}
title: "{r['title']}"
category: "{r['category']}"
status: "active"
priority: "{r['priority']}"
created: "2026-06-24"
updated: "2026-06-24"
source: "rules.md (Phase 4 沉淀)"
related_rs: "{related_rs}"
tags:
  - rules
  - {r['category']}
  - phase4
---

"""
        body = f"# {rid} · {r['title']}\n\n"
        body += f"> **创建**: 2026-06-24 | **状态**: active | **优先级**: {r['priority']} | **类别**: {r['category']}\n"
        body += f"> **来源**: Phase 4 沉淀 (今日工作学习)\n\n"
        body += r['content']
        body += f"\n---\n\n> 本规则由 save_phase4_rules.py 自动生成 · 2026-06-24\n"
        fpath.write_text(frontmatter + body, encoding="utf-8")
        created.append(fpath)
    
    return created

def main():
    print("="*60)
    print("Phase 4: 永久沉淀今日 5 条经验为 R116-R120")
    print("="*60)
    
    # 1. 追加到 rules.md (不覆盖)
    n = append_to_rules_md()
    print(f"OK: {n} rules appended to rules.md")
    
    # 2. 创建独立 R 规则文件
    files = create_individual_files()
    print(f"OK: {len(files)} individual R rule files created:")
    for f in files:
        print("  - " + f.name + " (" + str(f.stat().st_size) + " bytes)")

if __name__ == "__main__":
    main()