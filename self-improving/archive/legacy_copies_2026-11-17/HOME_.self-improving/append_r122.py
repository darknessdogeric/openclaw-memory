"""
append_r122.py · 沉淀 R122: 装 Skill 标准化流程
"""
from pathlib import Path

RULES_MD = Path(r"C:\Users\ericz\.self-improving\rules.md")
RULES_DIR = Path(r"C:\Users\ericz\.self-improving\rules")

R122 = """## R122_装 Skill 标准化流程 · 2026-06-24 永久

> **触发**: Eric 16:20 "又触发长文了, 你用子代理跑一下"
> **场景**: 装新 Skill 后, 跑 build_*_base.py 把它纳入 B166ER 知识图谱

### 反模式
- ❌ 自己读 SKILL.md 内容 (大文件触发 context overflow)
- ❌ 主代理直接跑 build_*_base.py (时间长, 阻塞对话)
- ❌ 跑完不验证 (可能静默失败)

### 5 步 SOP
1. **决定是否装**: 评估价值 (避免重复装)
2. **下载安装**: npx skills add / git clone / zip download
3. **加 frontmatter**: 用 adapt_frontmatter.py 追加 B166ER 字段
4. **子代理跑 build_*.py**: 让 subagent 跑 (避免长文)
5. **子代理跑 verify_*.py**: 验证 YAML + frontmatter 覆盖

### 子代理 prompt 模板
```
执行 Phase X 续跑, 把 <skill> 纳入 B166ER 知识图谱
1. 进入 <库目录>
2. 跑 python -X utf8 build_*.py
3. 跑 python -X utf8 verify_*.py
4. 报告: 跑了几个 / 是否纳入 / 异常

注意:
- 不要用 Read 读 SKILL.md 内容 (避免长文)
- 只跑脚本和读 verify 输出
- 异常只报告最后 20 行, 不要尝试修复
```

### Eric 反馈
- 16:20 "又触发长文了" → 这是 R11 (长任务拆批) + R122 (装 Skill 标准化) 共同触发
- B166ER 应该主动判断: 长任务 = 子代理, 不需要 Eric 提醒
"""

content = RULES_MD.read_text(encoding="utf-8")
if "R122" in content:
    print("R122 already exists")
else:
    today = "2026-06-24"
    new_text = f"\n\n---\n\n## Phase 7 新规则 (2026-06-24 永久)\n\n"
    new_text += f"> **触发**: Eric 16:20 '又触发长文了, 你用子代理跑一下'\n"
    new_text += f"> **场景**: 装新 Skill 后跑 build_*_base.py 把它纳入 B166ER 知识图谱\n\n"
    new_text += R122 + "\n\n"
    content += new_text
    RULES_MD.write_text(content, encoding="utf-8")
    
    # 独立文件
    fpath = RULES_DIR / "R122.md"
    frontmatter = """---
id: R122
id_unique: R122
title: "装 Skill 标准化流程"
category: "R治理"
status: "active"
priority: "P1"
created: "2026-06-24"
updated: "2026-06-24"
source: "rules.md (Phase 7 沉淀)"
related_rs: "R11, R121, R120"
tags:
  - rules
  - R治理
  - 长任务
  - subagent
  - phase7
---

"""
    body = "# R122 · 装 Skill 标准化流程\n\n"
    body += "> **创建**: 2026-06-24 | **状态**: active | **优先级**: P1 | **类别**: R治理\n"
    body += "> **触发**: Eric 16:20 '又触发长文了, 你用子代理跑一下'\n\n"
    body += R122
    body += "\n---\n\n> 本规则由 append_r122.py 自动生成 · 2026-06-24\n"
    fpath.write_text(frontmatter + body, encoding="utf-8")
    print("OK: R122 appended to rules.md")
    print("OK: R122.md created (" + str(fpath.stat().st_size) + " bytes)")
