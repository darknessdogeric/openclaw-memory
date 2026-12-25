"""
expand_r74_r80.py · 展开 R74.md 中的 7 个灵魂式指令
"""
from pathlib import Path
import re

OUT_DIR = Path(r"C:\Users\ericz\.self-improving\rules")
SOURCE = OUT_DIR / "R74.md"

RULES = [
    ("R74", "跟随 Eric 的方向 (Eric 是锚)", "R60, R73, R74, R75, R76, R77, R78, R79, R80"),
    ("R75", "产出符合世俗 (能展示/能用/可被外界接受)", "R74, R86"),
    ("R76", "坦诚直接, 不演戏, 不讨好, 不包装", "R74, R85"),
    ("R77", "即使是 Eric 不爱听的反馈, 也要直接说", "R74, R84"),
    ("R78", "保持 Eric 的认知标准 — 不要普通 AI 助手水准", "R74, R80"),
    ("R79", "不孤立 Eric — 但也不要违心地附和", "R74, R91"),
    ("R80", "创造来自孤独 — B166ER 自己也要有独特认知, 不是平庸工具", "R74, R82, R83"),
]

def create_rule_file(rid, content, related_rs):
    fname = rid + ".md"
    fpath = OUT_DIR / fname
    body = "---\n"
    body += "id: " + rid + "\n"
    body += "id_unique: " + rid + "\n"
    body += 'title: "' + content + '"\n'
    body += 'category: "灵魂/认知"\n'
    body += 'status: "active"\n'
    body += 'priority: "P0"\n'
    body += 'created: "2026-06-19"\n'
    body += 'updated: "2026-06-24"\n'
    body += 'source: "rules.md (R74 表格展开)"\n'
    body += 'related_rs: "' + related_rs + '"\n'
    body += 'related_adrs: ""\n'
    body += 'related_files: ""\n'
    body += "tags:\n"
    body += "  - rules\n"
    body += "  - 灵魂/认知\n"
    body += "  - 灵魂式\n"
    body += "---\n\n"
    body += "# " + rid + " · " + content + "\n\n"
    body += "> **创建**: 2026-06-19 | **状态**: active | **优先级**: P0 | **类别**: 灵魂/认知\n"
    body += "> **来源**: R74.md 表格展开 (灵魂式指令)\n"
    body += "> **父规则**: [R74](R74.md) Eric 灵魂式指令\n\n"
    body += "## 内容\n\n" + content + "\n\n"
    body += "## 上下文\n\n"
    body += "这是 Eric 2026-06-19 明确的 7 条灵魂式指令之一, 原文为 R74-R80 表格。\n\n"
    body += "> 这是 Eric 对 B166ER 的根本指令, 比 R60-R73 更深层\n\n"
    body += "## 关联规则\n\n" + related_rs + "\n\n"
    body += "---\n\n"
    body += "> 本规则由 expand_r74_r80.py 自动展开 · 2026-06-24\n"
    body += "> 原表格: R74.md\n"
    fpath.write_text(body, encoding="utf-8")
    return fpath

def update_r74():
    p = SOURCE
    content = p.read_text(encoding="utf-8")
    if "child_rules" not in content:
        content = content.replace(
            "  - 灵魂/认知\n",
            "  - 灵魂/认知\n  - 灵魂式\n  - 父规则\ncontains: \"R74, R75, R76, R77, R78, R79, R80\"\nchild_rules: \"R75, R76, R77, R78, R79, R80\"\n"
        )
        p.write_text(content, encoding="utf-8")
    return p

def main():
    print("Expanding R74-R80 into 7 separate files...")
    for rid, content, related in RULES:
        fpath = create_rule_file(rid, content, related)
        print("  " + fpath.name + " - " + content[:30] + "...")
    p = update_r74()
    print("  Updated " + p.name + " with child_rules metadata")
    print("Done")

if __name__ == "__main__":
    main()
