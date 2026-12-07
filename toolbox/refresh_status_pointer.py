# -*- coding: utf-8 -*-
"""refresh_status_pointer.py —— 重算并刷新 MEMORY.md 顶部「现状指针」

用法: python toolbox/refresh_status_pointer.py
触发时机: 新增/删除断言、技能、规则，或 KB 变动后（否则断言 C75 会报错）
"""
import io, os, re, sys, glob, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MP = os.path.join(ROOT, "MEMORY.md")
PAT = re.compile(r"## ★ 当前状态指针（as-of \d{4}-\d{2}-\d{2}）.*?(?=\n## |\Z)", re.S)

def main():
    n_assert = len(re.findall(r"@check\(", open(os.path.join(ROOT, "toolbox", "selfcheck.py"), encoding="utf-8").read()))
    n_skill = len(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))
    n_dir = len([d for d in os.listdir(os.path.join(ROOT, "skills")) if os.path.isdir(os.path.join(ROOT, "skills", d))])
    n_kb = sum(1 for _ in glob.iglob(os.path.join(ROOT, "anyi-ops-kb", "**", "*.*"), recursive=True))
    rp = os.path.expanduser("~") + r"\self-improving\rules.md"
    n_rule = len(set(re.findall(r"^#{1,4}\s*(R\d{2,4})\b", open(rp, encoding="utf-8", errors="replace").read(), re.M)))
    today = datetime.date.today().isoformat()
    block = ("## ★ 当前状态指针（as-of " + today + "）\n\n"
             "> 下方历史段落里的**数字是当时的快照，不代表现在**。本指针是现状唯一入口，超过 30 天未更新则断言 C75 报错。\n\n"
             "| 项 | 现状 |\n|---|---|\n"
             "| 自检断言 | **" + str(n_assert) + "** 条（toolbox/selfcheck.py 内 @check 计数） |\n"
             "| 技能 | **" + str(n_skill) + "** 个含 SKILL.md（技能目录共 " + str(n_dir) + " 个） |\n"
             "| 规则 | 标题级 **" + str(n_rule) + "** 条（self-improving/rules.md） |\n"
             "| KB 文件 | **" + str(n_kb) + "** 件（anyi-ops-kb） |\n"
             "| 个人事实 | memory/user-baseline-facts.md（as-of 2026-12-07） |\n\n---\n")
    t = open(MP, encoding="utf-8").read()
    if PAT.search(t):
        t = PAT.sub(block, t, count=1)
    else:
        lines = t.split("\n")
        for i, ln in enumerate(lines):
            if ln.startswith("# "):
                lines.insert(i + 1, "\n" + block)
                break
        t = "\n".join(lines)
    open(MP, "w", encoding="utf-8", newline="\n").write(t)
    print("现状指针已刷新: 断言 %d ｜ 技能 %d ｜ 规则 %d ｜ KB %d" % (n_assert, n_skill, n_rule, n_kb))

if __name__ == "__main__":
    main()
