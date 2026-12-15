# -*- coding: utf-8 -*-
"""kb_index_builder.py — 知识库目录索引生成器（可复用，非一次性脚本）

用法:
    python toolbox/kb_index_builder.py <目录> [--out <索引.md>] [--title <标题>] [--note <说明>]

产出格式与 anyi-ops-kb/00_全域商业市场认知/01_酒店行业/00_酒店行业_文件索引.md 一致：
    frontmatter(title/说明) + 统计 + 分组目录（按文件名前缀分组）+ 每组表格（文件/标题/字数/大小/更新日期）

2026-12-15 立规：
    - 索引必须由工具生成，不手搓（手搓的索引与实际目录必然漂移）
    - 现行版本行标「★ 现行」，旧版列在归档区并标注
    - 计数与分组必须可复算
"""
import io, os, sys, re, argparse, time

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "_archive", ".backups", ".tmp"}


def frontmatter(path):
    """读取文件 frontmatter 的 title / 当前版本标记。"""
    title, cur = "", False
    try:
        head = open(path, encoding="utf-8", errors="replace").read(1500)
    except Exception:
        return title, cur
    if head.startswith("---"):
        end = head.find("---", 3)
        if end > 0:
            fm = head[3:end]
            m = re.search(r"^title:\s*(.+?)\s*$", fm, re.M)
            if m:
                title = m.group(1).strip().strip("\"'")
            if re.search(r"^current_version:\s*true", fm, re.M):
                cur = True
            return title, cur
    m = re.search(r"^#\s+(.+?)\s*$", head, re.M)
    if m:
        title = m.group(1).strip()
    cur = "current_version: true" in head
    return title, cur


def human_size(n):
    if n >= 1048576:
        return "%.1f MB" % (n / 1048576.0)
    if n >= 1024:
        return "%d KB" % (n / 1024)
    return "%d B" % n


def collect(base):
    rows = []
    for b, ds, fs in os.walk(base):
        ds[:] = [d for d in ds if d not in SKIP_DIRS and not d.startswith(".")]
        for f in fs:
            fp = os.path.join(b, f)
            try:
                sz = os.path.getsize(fp)
                mt = os.path.getmtime(fp)
            except Exception:
                continue
            rel = os.path.relpath(fp, base)
            title, cur = frontmatter(fp)
            if not title:
                try:
                    body = open(fp, encoding="utf-8", errors="replace").read(400)
                    m = re.search(r"^#\s+(.+?)\s*$", body, re.M)
                    title = m.group(1).strip() if m else ""
                except Exception:
                    title = ""
            if not title:
                title = "(无标题)" if f.lower().endswith((".md", ".txt", ".csv")) else "(二进制/附件)"
            try:
                wc = len(open(fp, encoding="utf-8", errors="replace").read())
            except Exception:
                wc = 0
            rows.append({
                "rel": rel, "name": f, "size": sz,
                "mtime": time.strftime("%Y-%m-%d", time.localtime(mt)),
                "title": title, "words": wc, "cur": cur,
                "arch": ("_归档_" in rel or rel.startswith("_归档")),
            })
    return rows


def group_key(rel):
    name = os.path.basename(rel)
    m = re.match(r"^(\d{2})[_-](.+?)_v[0-9]", name)
    if m:
        return "%s 组" % m.group(1)
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[_-]", name)
    if m:
        return "%s 深化组" % m.group(1)
    m = re.match(r"^(\d{4}-\d{2}-\d{2})[_-]", os.path.basename(os.path.dirname(rel)))
    if m:
        return "%s 深化组" % m.group(1)
    return "其他 组"


def build(base, title, note):
    rows = collect(base)
    live = [r for r in rows if not r["arch"]]
    arch = [r for r in rows if r["arch"]]
    groups = {}
    for r in live:
        groups.setdefault(group_key(r["rel"]), []).append(r)
    L = []
    L.append("---")
    L.append("title: " + title)
    L.append("")
    L.append("说明: " + note)
    L.append("")
    L.append("> 生成方式: python toolbox/kb_index_builder.py <目录> --out <本文件>（工具生成，可复算；2026-12-15 起禁止手搓索引）")
    L.append("> 版本族治理: 现行版本标「★ 现行」；历史版本统一在归档区下。")
    L.append("")
    L.append("## 统计")
    L.append("")
    L.append("| 项 | 值 |")
    L.append("|---|---|")
    L.append("| 在用文件 | **%d** 件 |" % len(live))
    L.append("| 归档文件 | %d 件 |" % len(arch))
    L.append("| 现行版本标记 | %d 件 |" % len([r for r in live if r["cur"]]))
    L.append("")
    L.append("## 分组目录")
    L.append("")
    for g in sorted(groups, key=lambda x: (x.startswith("其他"), x)):
        items = sorted(groups[g], key=lambda r: (not r["cur"], r["rel"]))
        L.append("### %s（%d 件）" % (g, len(items)))
        L.append("")
        L.append("| 文件 | 标题 | 字数 | 大小 | 更新日期 |")
        L.append("|---|---|---|---|---|")
        for r in items:
            mark = " ★ 现行" if r["cur"] else ""
            L.append("| %s%s | %s | %s | %s | %s |" % (
                r["name"], mark, r["title"], r["words"] if r["words"] else "—",
                human_size(r["size"]), r["mtime"]))
        L.append("")
    if arch:
        L.append("## 归档区（历史版本，不作引用）")
        L.append("")
        for r in sorted(arch, key=lambda r: r["rel"]):
            L.append("- %s（%s）" % (r["rel"], r["mtime"]))
        L.append("")
    return "\n".join(L), len(live), len(arch)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir")
    ap.add_argument("--out", default=None)
    ap.add_argument("--title", default=None)
    ap.add_argument("--note", default="目录文件索引。")
    a = ap.parse_args()
    base = a.dir if os.path.isabs(a.dir) else os.path.join(ROOT, a.dir)
    if not os.path.isdir(base):
        print("目录不存在:", base)
        return 1
    title = a.title or ("%s 文件索引" % os.path.basename(base))
    out = a.out or os.path.join(base, "00_文件索引.md")
    txt, nlive, narch = build(base, title, a.note)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("索引已生成: %s ｜ 在用 %d 件 ｜ 归档 %d 件 ｜ %d 字节" % (
        out, nlive, narch, os.path.getsize(out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
