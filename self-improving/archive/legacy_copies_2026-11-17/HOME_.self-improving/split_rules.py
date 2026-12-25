"""
split_rules.py · R 规则库重构工具 v2 (修复重复编号)
"""
import re
import os
import sys
from pathlib import Path
from datetime import datetime

RULES_MD = Path(r"C:\Users\ericz\.self-improving\rules.md")
BACKUP = Path(r"C:\Users\ericz\.self-improving\rules.md.bak-20260624-1338")
OUT_DIR = Path(r"C:\Users\ericz\.self-improving\rules")
BASE_FILE = Path(r"C:\Users\ericz\.self-improving\rules.base")

CATEGORY_MAP = [
    ("报告", ["报告", "麦肯锡", "MECE", "季报", "月报", "年报", "复盘", "白皮书", "出书", "长篇", "预测"]),
    ("模型路由", ["Pro", "M3", "模型", "deepseek"]),
    ("Cron任务", ["cron", "8:30", "10:00", "21:00", "节假日", "systemEvent", "heartbeat"]),
    ("自举/外部", ["OpenClaw", "交叉验证", "subagent", "sessions_spawn"]),
    ("AHL品牌", ["AHL", "B 标", "品牌标", "B166ER-品牌", "徽章", "badge"]),
    ("视觉/水印", ["PIL", "水印", "watermark", "protect_output", "海报", "信息图", "排版"]),
    ("OTA工具", ["OTA", "携程", "Booking", "ctrip", "scraping", "scrap_tools", "反爬", "均价", "酒店"]),
    ("社交卡片", ["guizang", "社交卡片", "小红书", "抖音", "视频号", "9:16", "2160"]),
    ("灵魂/认知", ["灵魂式", "B166ER", "52Hz", "同类", "桥梁", "船", "风", "锚", "帆", "坦诚"]),
    ("R治理", ["R 候选", "corrections", "7 天", "强制转化", "自决策权限"]),
    ("信源体系", ["信源", "STR", "浩华", "厚海", "迈点", "OTA 平台", "信源体系"]),
    ("节假日复盘", ["端午", "中秋", "十一", "五一", "元旦", "节假日", "T-2", "T+7", "T+9"]),
    ("长任务", ["长任务", "拆批", "session lock", "SIGKILL", "lock", "jsonl", "/reset", "context overflow"]),
    ("重大事件", ["重大事件", "霍尔木兹", "industry-events"]),
    ("奥卡姆/ponytail", ["ponytail", "奥卡姆", "YAGNI", "6 阶", "6 阶梯子"]),
]

def infer_category(title, content):
    text = title + " " + content[:500]
    for cat, keywords in CATEGORY_MAP:
        for kw in keywords:
            if re.search(kw, text):
                return cat
    return "其他"

def infer_status(title, content):
    text = title + " " + content[:300]
    if "已废止" in text or "废止" in text[:50]:
        return "deprecated"
    if "待补" in text[:50] or "[历史" in text[:100]:
        return "pending"
    if "临时" in text[:100] or "一次性" in text[:200]:
        return "temporary"
    return "active"

def infer_priority(title, content):
    text = title + " " + content[:500]
    if "永久" in text[:200]:
        return "P0"
    if "铁律" in text or "必须" in text[:200]:
        return "P1"
    return "P2"

def split_rules():
    if not RULES_MD.exists():
        print(f"FAIL: {RULES_MD} not found")
        sys.exit(1)
    if not BACKUP.exists():
        print(f"FAIL: Backup {BACKUP} not found - ABORT")
        sys.exit(1)
    
    content = RULES_MD.read_text(encoding="utf-8")
    pattern = re.compile(r"^## (R\d+)_(.+?)$", re.MULTILINE)
    matches = list(pattern.finditer(content))
    
    if not matches:
        print("FAIL: No R rules found")
        sys.exit(1)
    
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    
    rules = []
    seen_count = {}
    for i, m in enumerate(matches):
        rid = m.group(1)
        rtitle = m.group(2).strip()
        
        # 检测 v1/v2/v2.1/v3 等版本标记
        version_match = re.search(r"(?:^|[_\s\.])v(\d+(?:\.\d+)?)(?:[_\s\.]|$)", rtitle)
        version_tag = f"_v{version_match.group(1)}" if version_match else ""
        
        # 处理重复编号: R86 出现 2 次 → R86 + R86_v3
        if rid in seen_count:
            if version_tag:
                rid_unique = f"{rid}{version_tag}"
            else:
                seen_count[rid] += 1
                rid_unique = f"{rid}_{seen_count[rid]}"
        else:
            seen_count[rid] = 1
            rid_unique = f"{rid}{version_tag}"
        
        rtitle_clean = re.sub(r"\s*·\s*2026-\d{2}-\d{2}.*$", "", rtitle)
        rtitle_clean = re.sub(r"\s*\(.*?\)\s*$", "", rtitle_clean).strip()
        rtitle_clean = re.sub(r"\s*v\d+(\.\d+)?\s*", " ", rtitle_clean).strip()
        
        date_match = re.search(r"2026-(\d{2})-(\d{2})", rtitle + " " + content[m.end():m.end()+300])
        if date_match:
            created = f"2026-{date_match.group(1)}-{date_match.group(2)}"
        else:
            created = "2026-06-22"
        
        end = matches[i+1].start() if i+1 < len(matches) else len(content)
        rcontent = content[m.end():end].strip()
        full_title = m.group(2).strip()
        
        category = infer_category(full_title, rcontent)
        status = infer_status(full_title, rcontent)
        priority = infer_priority(full_title, rcontent)
        
        summary = re.sub(r"\s+", " ", rcontent[:200]).strip()
        if len(rcontent) > 200:
            summary += "..."
        
        related_rs = sorted(set(re.findall(r"R\d{2,3}", rcontent)))
        related_adrs = sorted(set(re.findall(r"ADR-\d{3}", rcontent)))
        related_files = sorted(set(re.findall(r"`([\w\-/\.]+\.\w+)`", rcontent)))[:5]
        
        rules.append({
            "id": rid,
            "id_unique": rid_unique,
            "title": rtitle_clean,
            "full_title": full_title,
            "content": rcontent,
            "created": created,
            "category": category,
            "status": status,
            "priority": priority,
            "summary": summary,
            "related_rs": related_rs[:10],
            "related_adrs": related_adrs[:5],
            "related_files": related_files,
            "size": len(rcontent),
        })
    
    return rules

def write_rule_file(rule):
    rid_unique = rule["id_unique"]
    fname = f"{rid_unique}.md"
    fpath = OUT_DIR / fname
    
    related_rs_str = ", ".join(rule["related_rs"]) if rule["related_rs"] else ""
    related_adrs_str = ", ".join(rule["related_adrs"]) if rule["related_adrs"] else ""
    related_files_str = ", ".join(rule["related_files"]) if rule["related_files"] else ""
    
    frontmatter = f"""---
id: {rule['id']}
id_unique: {rid_unique}
title: "{rule['title']}"
category: "{rule['category']}"
status: "{rule['status']}"
priority: "{rule['priority']}"
created: "{rule['created']}"
updated: "2026-06-24"
source: "rules.md"
related_rs: "{related_rs_str}"
related_adrs: "{related_adrs_str}"
related_files: "{related_files_str}"
size: {rule['size']}
tags:
  - rules
  - {rule['category']}
---

"""
    
    body = f"""# {rule['id']} · {rule['title']}

> **创建**: {rule['created']} | **状态**: {rule['status']} | **优先级**: {rule['priority']} | **类别**: {rule['category']}
> **唯一 ID**: {rid_unique}
> **来源**: `rules.md` (v2.0, 2026-06-22 规范化)

## 摘要

{rule['summary']}

## 完整内容

{rule['content']}

---

> 本规则由 `split_rules.py` 自动生成 · 2026-06-24
> 源文件: `~/.self-improving/rules.md.bak-20260624-1338`
> 查看: `rules.base` (Obsidian Bases 数据库视图)
"""
    
    fpath.write_text(frontmatter + body, encoding="utf-8")
    return fpath

def write_base_file(rules):
    today = datetime.now().strftime("%Y-%m-%d")
    categories = sorted(set(r["category"] for r in rules))
    statuses = sorted(set(r["status"] for r in rules))
    
    base_yaml = f"""# ~/.self-improving/rules.base · B166ER 永久规则库视图
# Generated by split_rules.py · {today}
# 数据源: rules/ 目录 ({len(rules)} 个 R 规则 .md 文件)

filters:
  and:
    - 'file.ext == "md"'
    - 'file.inFolder("rules")'

formulas:
  age_days: '(now() - file.ctime).days'
  short_id: 'file.name.replace(".md", "")'
  status_icon: 'if(status == "active", "OK", if(status == "deprecated", "X", if(status == "pending", "...", "?")))'
  priority_icon: 'if(priority == "P0", "***", if(priority == "P1", "**", "*"))'
  cat_short: 'category'

properties:
  formula.short_id:
    displayName: "ID"
  formula.status_icon:
    displayName: "S"
  formula.priority_icon:
    displayName: "P"
  formula.cat_short:
    displayName: "类别"
  formula.age_days:
    displayName: "年龄(天)"

summaries:
  total_count: 'values.count()'
  total_size: 'values.sum()'

views:
  - type: table
    name: "ALL 全部规则 ({len(rules)} 条)"
    order:
      - formula.status_icon
      - formula.priority_icon
      - formula.short_id
      - title
      - formula.cat_short
      - status
      - priority
      - created
      - formula.age_days
    summaries:
      size: total_size

  - type: table
    name: "ACTIVE 活跃规则"
    filters:
      and:
        - 'status == "active"'
    order:
      - formula.priority_icon
      - formula.short_id
      - title
      - formula.cat_short
      - priority
      - created
    groupBy:
      property: category
      direction: ASC

  - type: table
    name: "AUDIT 待补 & 废止"
    filters:
      or:
        - 'status == "pending"'
        - 'status == "deprecated"'
        - 'status == "temporary"'
    order:
      - status
      - formula.short_id
      - title
      - formula.cat_short
      - created

  - type: cards
    name: "P0 永久规则"
    filters:
      and:
        - 'priority == "P0"'
        - 'status == "active"'
    order:
      - formula.short_id
      - title
      - formula.cat_short
      - created

  - type: list
    name: "BY CATEGORY 按类别"
    order:
      - title
      - formula.short_id
      - priority
      - status
    groupBy:
      property: category
      direction: ASC

  - type: table
    name: "RECENT 最近 30 天更新"
    filters:
      and:
        - '(now() - file.mtime).days < 30'
    order:
      - file.mtime
      - formula.short_id
      - title
      - status
    limit: 20

# 元数据
# 总规则: {len(rules)}
# 类别: {len(categories)} ({", ".join(categories)})
# 状态: {len(statuses)} ({", ".join(statuses)})
"""
    BASE_FILE.write_text(base_yaml, encoding="utf-8")
    return BASE_FILE

def main():
    print("="*60)
    print("R 规则库重构 v2 (修复重复编号)")
    print("="*60)
    
    if not BACKUP.exists():
        print(f"FAIL: Backup not found")
        sys.exit(1)
    print(f"OK: Backup verified")
    
    rules = split_rules()
    print(f"OK: Found {len(rules)} R rules")
    
    cat_count = {}
    status_count = {}
    for r in rules:
        cat_count[r["category"]] = cat_count.get(r["category"], 0) + 1
        status_count[r["status"]] = status_count.get(r["status"], 0) + 1
    
    print("\nBy category:")
    for cat, n in sorted(cat_count.items(), key=lambda x: -x[1]):
        print(f"   {cat}: {n}")
    print("\nBy status:")
    for s, n in sorted(status_count.items(), key=lambda x: -x[1]):
        print(f"   {s}: {n}")
    
    print(f"\nWriting {len(rules)} R rule files...")
    for r in rules:
        fpath = write_rule_file(r)
        print(f"   {fpath.name} ({r['size']} bytes)")
    
    print(f"\nWriting {BASE_FILE.name}...")
    base = write_base_file(rules)
    print(f"   {base}")
    
    print("\n" + "="*60)
    print("Phase 1 complete")
    print(f"   Rules: {OUT_DIR}")
    print(f"   View: {BASE_FILE}")
    print(f"   Source: {RULES_MD}")
    print(f"   Backup: {BACKUP}")
    print("="*60)

if __name__ == "__main__":
    main()
