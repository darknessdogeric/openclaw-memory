# -*- coding: utf-8 -*-
"""设计技能集收口 v2：装入选定风格 → 许可随附 → 重建风格总览 → 复核。"""
import io, json, os, shutil, subprocess, sys, datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

T = r"C:\Users\ericz\AppData\Local\Temp\skillscan"
SK = r"D:\B166ER-openclaw\workspace\skills"
PY = sys.executable
INSTALLER = r"D:\B166ER-openclaw\workspace\toolbox\install_skill_pack.py"

REPOS = {
    "bergside": {
        "root": os.path.join(T, "bergside__awesome-design-skills", "awesome-design-skills-main"),
        "repo": "github.com/bergside/awesome-design-skills", "lic": "MIT",
        "want": ["editorial", "basic", "impeccable", "minimal", "artistic", "dithered", "riso", "doodle"],
    },
    "jakub": {
        "root": os.path.join(T, "jakubkrehel__skills", "skills-main"),
        "repo": "github.com/jakubkrehel/skills", "lic": "MIT",
        "want": ["better-typography", "better-layout", "better-colors", "better-motion", "better-accessibility"],
    },
}

QUAR = os.path.join(T, "quarantine_bergside2")
os.makedirs(QUAR, exist_ok=True)
for n in ["agentic", "claude", "codex", "contemporary", "corporate"]:
    s = os.path.join(SK, n)
    if os.path.isdir(s):
        shutil.move(s, os.path.join(QUAR, n))
        print("QUARANTINE", n)

for key, cfg in REPOS.items():
    root = cfg["root"]
    if not os.path.isdir(os.path.join(root, "skills")):
        print("SKIP", key, "无 skills 目录")
        continue
    args = [PY, INSTALLER, root, SK, "--repo", cfg["repo"], "--license", cfg["lic"], "--names", ",".join(cfg["want"])]
    out = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print("[%s] %s" % (key, (out.stdout or "").strip().replace("\n", " | ")))
    if out.stderr:
        print("   err:", out.stderr.strip()[:200])

# 许可文件随附：把仓库根 LICENSE 复制进每个该来源的技能目录
copied = 0
for key, cfg in REPOS.items():
    lp = None
    for cand in ("LICENSE", "LICENSE.txt", "LICENSE.md"):
        p = os.path.join(cfg["root"], cand)
        if os.path.exists(p):
            lp = p
            break
    if not lp:
        print("no license file in", cfg["root"])
        continue
    body = io.open(lp, encoding="utf-8", errors="replace").read()
    for n in os.listdir(SK):
        d = os.path.join(SK, n)
        oj = os.path.join(d, ".origin.json")
        if not os.path.isdir(d) or not os.path.exists(oj):
            continue
        try:
            j = json.load(io.open(oj, encoding="utf-8"))
        except Exception:
            continue
        if j.get("source_repo") != cfg["repo"]:
            continue
        tgt = os.path.join(d, os.path.basename(lp))
        if not os.path.exists(tgt):
            io.open(tgt, "w", encoding="utf-8").write(body)
            copied += 1
print("LICENSE copied into %d skill dirs" % copied)

# 风格总览（参考件）
src = os.path.join(REPOS["bergside"]["root"], "skills")
allsk = sorted([d for d in os.listdir(src) if os.path.isdir(os.path.join(src, d))])
lines = ["# 视觉风格总览（67 种 · bergside/awesome-design-skills，MIT）", "",
         "> **这是词汇表，不是技能包**——需要哪种风格再取，避免 67 个同质技能污染技能栈。",
         "> 已装入的技能标「已装」；未装的按需再取（安装器 `toolbox/install_skill_pack.py`）。", ""]
import re as _re
for n in allsk:
    p = os.path.join(src, n, "SKILL.md")
    d = ""
    if os.path.exists(p):
        t = io.open(p, encoding="utf-8", errors="replace").read()
        m = _re.search(r"^description:\s*(.+)$", t, _re.M)
        d = (m.group(1) if m else "").strip().strip('"')
    mark = "**已装** ｜ " if os.path.isdir(os.path.join(SK, n)) else ""
    lines.append("- `%s` — %s%s" % (n, mark, d[:150]))
lines += ["", "---", "", "**我的选型规则**：",
          "- 浅底·克制·编辑感 → `editorial` / `basic` / `impeccable` / `minimal`",
          "- 要印刷感与技法 → `riso` / `dithered` / `paper` / `material`",
          "- 要情绪与个性 → `artistic` / `doodle` / `brutalism` / `bold`",
          "- 信息密度高的结构图 → `bento` / `geometric` / `levels`",
          "- **选定后只取其排版纪律，不照抄风格**——风格要服从内容"]
out_dir = os.path.join(SK, "_design_style_library")
os.makedirs(out_dir, exist_ok=True)
io.open(os.path.join(out_dir, "视觉风格总览.md"), "w", encoding="utf-8").write("\n".join(lines))
print("STYLE INDEX ->", out_dir, len(allsk), "styles")
print("installed:", [n for n in allsk if os.path.isdir(os.path.join(SK, n))])