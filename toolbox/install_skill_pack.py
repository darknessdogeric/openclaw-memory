# -*- coding: utf-8 -*-
"""通用外部技能包安装器：装即写来源标注 ＋ 《B166ER 适配说明》，不覆盖同名既有技能。

用法:
  python toolbox/install_skill_pack.py <src_root> <dst_skills> --repo <owner/name> --license <MIT|Apache-2.0> [--pick <kw1,kw2,...>] [--all] [--limit N]
  - --all    安装 src_root/skills 下全部技能
  - --pick   按关键词命中 SKILL.md 的 description 字段自动挑选（可重复给 --pick a --pick b）
  - --limit  配合 --pick 时最多取 N 个
"""
import io, json, os, shutil, sys, datetime

argv = sys.argv[1:]
src, dst = argv[0], argv[1]
repo = ""
lic = "unknown"
picks = []
exact = []
limit = 0
allskills = False
i = 2
while i < len(argv):
    a = argv[i]
    if a == "--repo":
        repo = argv[i + 1]; i += 2
    elif a == "--license":
        lic = argv[i + 1]; i += 2
    elif a == "--pick":
        picks.append(argv[i + 1].lower()); i += 2
    elif a == "--limit":
        limit = int(argv[i + 1]); i += 2
    elif a == "--all":
        allskills = True; i += 1
    elif a == "--names":
        exact = argv[i + 1].split(","); i += 2
    else:
        i += 1

DATE = datetime.date.today().isoformat()
ADAPT = """

---

## ★ B166ER 适配说明（安装于 {date}）

- **来源**：`{repo}` ｜ 许可 **{lic}**（上游 LICENSE 随目录保留）｜ 上游原文未改动，本节为本地追加
- **用途**：{purpose}
- **本机适配**：{deps}
- **落位纪律**：产物默认落 `D:\\产业发展部\\<项目>\\`；**不得向桌面投放副本**
- **引用纪律**：引用本技能产出时须标来源为外部开源技能，不冒充自研
- **红线**：① 输出先落临时目录、校验后再归档 ② 不得覆盖既有现行版 ③ 不得把未核验数据写成定版事实
"""


def read_desc(p):
    try:
        t = io.open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        return ""
    m = __import__("re").search(r"^description:\s*(.+)$", t, __import__("re").M)
    return m.group(1).strip() if m else ""


def main():
    sdir = os.path.join(src, "skills")
    if not os.path.isdir(sdir):
        print("SKIP 无 skills 目录:", sdir)
        return
    names = sorted([d for d in os.listdir(sdir) if os.path.isdir(os.path.join(sdir, d))])
    if allskills:
        chosen = names
    elif exact:
        chosen = [n for n in names if n in exact]
    else:
        chosen = []
        for n in names:
            sk = os.path.join(sdir, n, "SKILL.md")
            if not os.path.exists(sk):
                continue
            d = read_desc(sk).lower()
            if any(k in d or k in n.lower() for k in picks):
                chosen.append(n)
        if limit:
            chosen = chosen[:limit]
    print("候选 %d → 选中 %d: %s" % (len(names), len(chosen), ", ".join(chosen)))
    os.makedirs(dst, exist_ok=True)
    for n in chosen:
        s = os.path.join(sdir, n)
        d = os.path.join(dst, n)
        if os.path.isdir(d):
            print("  SKIP 已存在:", n)
            continue
        shutil.copytree(s, d)
        sk = os.path.join(d, "SKILL.md")
        desc = read_desc(sk)[:220]
        if os.path.exists(sk):
            t = io.open(sk, encoding="utf-8").read()
            if "B166ER 适配说明" not in t:
                t = t.rstrip() + "\n" + ADAPT.format(
                    date=DATE, repo=repo, lic=lic,
                    purpose="外部技能：" + (desc or n),
                    deps="按上游说明使用；若依赖未装，先跑 `--help` 或查其 references；本机以 Playwright/HTML/SVG 渲染管线为主")
                io.open(sk, "w", encoding="utf-8", newline="").write(t)
        io.open(os.path.join(d, ".origin.json"), "w", encoding="utf-8").write(json.dumps({
            "source_repo": repo, "source_path": "skills/%s" % n, "license": lic,
            "installed_at": DATE, "adapted": True,
            "note": "上游原文未改，仅在 SKILL.md 末尾追加 B166ER 适配说明",
        }, ensure_ascii=False, indent=1))
        print("  OK", n)


if __name__ == "__main__":
    main()