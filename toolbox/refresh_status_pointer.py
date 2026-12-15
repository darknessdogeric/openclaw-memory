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
    # ★ 2026-12-15 修：原先硬编码只数 anyi-ops-kb 一个目录 → 报出来的「KB 文件」永远是 5+ 个库中的 1 个，
    #   导致 Eric 指出「你的状态是只有 anyi 一个 KB，但我让你建过酒店行业专业 KB」。
    #   改为按 kb_registry.py 的注册表统计全部知识载体，并列出角色。
    kb_reg = os.path.join(ROOT, "toolbox", "kb_registry.py")
    kb_lines = []
    n_kb_total = 0
    n_kb_cnt = 0
    if os.path.exists(kb_reg):
        import importlib.util as _ilu
        _spec = _ilu.spec_from_file_location("kb_registry", kb_reg)
        _mod = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        _rows = _mod.build(scan=True)
        _role_cn = {"canonical": "正本", "archive": "归档", "legacy": "历史",
                    "duplicate": "重复副本", "working": "工作区"}
        for _r in _rows:
            if not _r.get("exists"):
                continue
            _role = _role_cn.get(_r["role"], _r["role"])
            kb_lines.append("| KB · " + _r["title"] + " | **" + str(_r.get("files", 0)) + "** 件（" + _role + "，`" + _r["path"] + "`） |")
            n_kb_total += _r.get("files", 0)
            n_kb_cnt += 1
    else:
        n_kb = sum(1 for _ in glob.iglob(os.path.join(ROOT, "anyi-ops-kb", "**", "*.*"), recursive=True))
        kb_lines = ["| KB · 安逸集团知识库主库 | **" + str(n_kb) + "** 件（正本，`anyi-ops-kb`） |"]
        n_kb_total = n_kb
        n_kb_cnt = 1
    rp = os.path.expanduser("~") + r"\self-improving\rules.md"
    n_rule = len(set(re.findall(r"^#{1,4}\s*(R\d{2,4})\b", open(rp, encoding="utf-8", errors="replace").read(), re.M)))
    today = datetime.date.today().isoformat()
    block = ("## ★ 当前状态指针（as-of " + today + "）\n\n"
             "> 下方历史段落里的**数字是当时的快照，不代表现在**。本指针是现状唯一入口，超过 30 天未更新则断言 C75 报错。\n\n"
             "| 项 | 现状 |\n|---|---|\n"
             "| 自检断言 | **" + str(n_assert) + "** 条（toolbox/selfcheck.py 内 @check 计数） |\n"
             "| 技能 | **" + str(n_skill) + "** 个含 SKILL.md（技能目录共 " + str(n_dir) + " 个） |\n"
             "| 规则 | 标题级 **" + str(n_rule) + "** 条（self-improving/rules.md） |\n"
             "| 知识库（" + str(n_kb_cnt) + " 个载体 / 共 **" + str(n_kb_total) + "** 件） | 见下方 KB 注册表 |\n"
             + "\n".join(kb_lines) + "\n"
             + "| KB 注册表 | `toolbox/kb_registry.py`（唯一权威清单；`--scan` 可查漂移与副本差异） |\n"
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
    print("现状指针已刷新: 断言 %d ｜ 技能 %d ｜ 规则 %d ｜ KB %d 载体/%d 件" % (n_assert, n_skill, n_rule, n_kb_cnt, n_kb_total))

if __name__ == "__main__":
    main()
