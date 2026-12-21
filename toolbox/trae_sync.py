# -*- coding: utf-8 -*-
"""trae_sync.py - Trae 工作区 -> B166ER 知识层的同步管线

三层：检测（内容指纹）-> 分类（噪声分流 + 用途判定）-> 吸收（入库 / 台账 / 归档建议 / 反向镜像）
设计约束：
  1. 不移动、不删除 Trae 工作区的任何文件（只读那边）
  2. 交付件只出归档建议，不自动搬（归档位置是后果性决策，交人）
  3. 无变更必须秒退（不烧钱、不刷日志）
  4. 一切写操作幂等（同一内容不重复入库）
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import sys
import time

NL = chr(10)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TRAE_WS = os.environ.get("TRAE_WS", r"D:\treaworkspace")
MIRROR = os.path.join(os.path.expanduser("~"), ".trae-cn", "memory", "openclaw-mirror")
STATE = os.path.join(ROOT, "output", "trae_sync", "trae_sync_state.json")
LEDGER = os.path.join(ROOT, "memory", "trae-sync-ledger.md")
IMPORT_DIR = os.path.join(ROOT, "trae-outputs")
ARCHIVE_MAP = os.path.join(ROOT, "toolbox", "_trae_archive_map.json")
SI = os.path.join(os.path.expanduser("~"), "self-improving")

NOISE_DIRS = {"third_party", "node_modules", "vendor", "licenses", "__pycache__",
              ".venv", "venv", "site-packages", ".cache", ".gradle", "dist", "build"}
NOISE_FILE_RE = re.compile(r"(?i)(^|/)(LICENSE|NOTICE|PATENTS|COPYING)(\..*)?$|\.license$|(^|/)go\.(mod|sum)$|(^|/)Cargo\.lock$|(^|/)package-lock\.json$|\.min\.(js|css)$")
PROJECT_MARKERS = {"package.json", "go.mod", "Cargo.toml", "pyproject.toml", "pom.xml", ".git"}

EXT_KIND = {}
for _e in [".md", ".txt", ".mdx", ".rst"]:
    EXT_KIND[_e] = "knowledge"
for _e in [".docx", ".doc", ".pptx", ".pdf", ".png", ".jpg", ".jpeg", ".svg", ".webp", ".html", ".htm", ".mp4"]:
    EXT_KIND[_e] = "deliverable"
for _e in [".xlsx", ".xls", ".csv", ".json", ".jsonl", ".sql", ".db"]:
    EXT_KIND[_e] = "data"
for _e in [".py", ".js", ".ts", ".go", ".rs", ".sh", ".bat", ".ps1", ".java", ".css", ".yaml", ".yml", ".toml"]:
    EXT_KIND[_e] = "code"

TEXT_EXT = {".md", ".txt", ".mdx", ".rst", ".json", ".csv", ".py", ".js", ".ts", ".go", ".rs", ".sh", ".yaml", ".yml", ".toml", ".html", ".htm", ".css", ".sql", ".bat", ".ps1"}


def now():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        while True:
            b = f.read(1048576)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def top_dirs(base):
    out = {}
    try:
        for x in os.listdir(base):
            p = os.path.join(base, x)
            if os.path.isdir(p):
                out[x] = p
    except Exception:
        pass
    return out


def is_project_dir(path):
    try:
        names = set(os.listdir(path))
    except Exception:
        return False
    return bool(names & PROJECT_MARKERS)


def classify(rel, size):
    rel_l = rel.lower()
    parts = rel_l.split("/")
    for p in parts[:-1]:
        if p in NOISE_DIRS:
            return "noise"
    if parts[0] in (".trae", ".screenshots", ".git"):
        return "noise"
    if NOISE_FILE_RE.search(rel_l):
        return "noise"
    if parts[0] in ("third_party", "node_modules"):
        return "noise"
    ext = os.path.splitext(rel_l)[1]
    return EXT_KIND.get(ext, "data")


def walk_trae():
    rows = []
    if not os.path.isdir(TRAE_WS):
        return rows
    projects = {k for k, v in top_dirs(TRAE_WS).items() if is_project_dir(v)}
    for root, dirs, files in os.walk(TRAE_WS):
        dirs[:] = [d for d in dirs if d not in NOISE_DIRS and d not in (".git", ".trae", ".screenshots")]
        for f in files:
            fp = os.path.join(root, f)
            rel = os.path.relpath(fp, TRAE_WS).replace(os.sep, "/")
            try:
                st = os.stat(fp)
            except Exception:
                continue
            if st.st_size > 80 * 1024 * 1024:
                continue
            kind = classify(rel, st.st_size)
            if rel.split("/")[0] in projects and kind != "deliverable":
                kind = "project"
            ext = os.path.splitext(rel.lower())[1]
            rows.append({"rel": rel, "size": st.st_size, "mtime": st.st_mtime,
                         "ext": ext, "kind": kind, "path": fp})
    return rows


def fingerprint(row):
    ext = row["ext"]
    if ext in TEXT_EXT:
        try:
            return "md5:" + md5_of(row["path"])
        except Exception:
            return "meta:%d:%d" % (row["size"], int(row["mtime"]))
    return "meta:%d:%d" % (row["size"], int(row["mtime"]))


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE, encoding="utf-8"))
        except Exception:
            pass
    return {"version": 1, "files": {}, "runs": []}


def save_state(st):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)


def detect(st):
    new, changed, deleted = [], [], []
    seen = set()
    for row in walk_trae():
        rel = row["rel"]
        seen.add(rel)
        fp = fingerprint(row)
        prev = st["files"].get(rel)
        if prev is None:
            row["fp"] = fp
            row["change"] = "new"
            new.append(row)
        elif prev.get("fp") != fp:
            row["fp"] = fp
            row["change"] = "changed"
            changed.append(row)
        else:
            row["fp"] = fp
            row["change"] = "same"
    for rel in list(st["files"].keys()):
        if rel not in seen:
            deleted.append(rel)
    return new, changed, deleted


def load_map():
    if os.path.exists(ARCHIVE_MAP):
        try:
            return json.load(open(ARCHIVE_MAP, encoding="utf-8"))
        except Exception:
            pass
    return {}


def archive_hint(rel):
    mp = load_map()
    for kw, dest in mp.items():
        if kw and kw in rel:
            return dest
    return ""


def front_matter(rel, kind):
    return {
        "source": "trae-workspace: " + TRAE_WS + "/" + rel,
        "imported_at": now(),
        "as_of": datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(TRAE_WS, rel.replace("/", os.sep)))).strftime("%Y-%m-%d"),
        "status": "未定版（Trae 工作区产出，未经复核）",
    }


def kb_roots():
    return ["anyi-ops-kb", "Hotel-Industry-KB", "memory", "knowledge", "universal-kb", "relations"]


def build_kb_index():
    idx = {}
    for rel in kb_roots():
        base = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.isdir(base):
            continue
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", "output", "trae-outputs")]
            for f in files:
                p = os.path.join(root, f)
                try:
                    if os.path.getsize(p) > 20 * 1024 * 1024:
                        continue
                    idx.setdefault(md5_of(p), os.path.relpath(p, ROOT).replace(os.sep, "/"))
                except Exception:
                    pass
    return idx


def kb_index(st):
    cache = st.get("kb_index") or {}
    age = 999
    if cache.get("built_at") and os.path.exists(STATE):
        try:
            age = (time.time() - os.path.getmtime(STATE)) / 3600.0
        except Exception:
            age = 999
    if not cache.get("hashes") or age > 24:
        cache = {"built_at": now(), "hashes": build_kb_index()}
        st["kb_index"] = cache
    return cache["hashes"]


def import_knowledge(rel, kbidx):
    src = os.path.join(TRAE_WS, rel.replace("/", os.sep))
    rel_dst = os.path.join("knowledge", rel.replace("/", os.sep))
    dst = os.path.join(IMPORT_DIR, rel_dst)
    if os.path.exists(dst):
        return dst, False, ""
    h = ""
    try:
        h = md5_of(src)
    except Exception:
        h = ""
    if h and h in kbidx:
        return None, False, kbidx[h]
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    inject_provenance(dst, rel)
    return dst, True, ""


def inject_provenance(dst, rel):
    ext = os.path.splitext(dst.lower())[1]
    if ext not in (".md", ".mdx", ".txt"):
        return False
    try:
        body = open(dst, encoding="utf-8", errors="replace").read()
    except Exception:
        return False
    src_abs = os.path.join(TRAE_WS, rel.replace("/", os.sep))
    try:
        asof = datetime.datetime.fromtimestamp(os.path.getmtime(src_abs)).strftime("%Y-%m-%d")
    except Exception:
        asof = ""
    meta = ["source: " + TRAE_WS.replace(chr(92), "/") + "/" + rel,
            "imported_at: " + now(),
            "as_of: " + asof,
            "status: 未定版（Trae 工作区产出，未经复核，不得作为定版依据）",
            "ingested_by: toolbox/trae_sync.py"]
    if body.startswith("---"):
        rest = body[3:]
        idx = rest.find("---")
        if idx >= 0:
            head = rest[:idx].rstrip()
            tail = rest[idx:]
            merged = "---" + head + NL + NL.join(meta) + NL + tail
        else:
            merged = "---" + NL.join(meta) + NL + "---" + NL + body
    else:
        merged = "---" + NL.join(meta) + NL + "---" + NL + NL + body
    with open(dst, "w", encoding="utf-8", newline=NL) as f:
        f.write(merged)
    return True


def write_ledger(lines):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")


def cmd_scan(args):
    st = load_state()
    t0 = time.time()
    new, changed, deleted = detect(st)
    for row in new + changed:
        e = st["files"].setdefault(row["rel"], {})
        e["fp"] = row["fp"]
        e["size"] = row["size"]
        e["mtime"] = int(row["mtime"])
        e["kind"] = row["kind"]
        e["detected_at"] = now()
        e["absorbed"] = False
        e.setdefault("absorbed_at", "")
    for rel in deleted:
        st["files"].pop(rel, None)
    st["last_scan"] = now()
    save_state(st)
    kinds = {}
    for row in new + changed:
        kinds[row["kind"]] = kinds.get(row["kind"], 0) + 1
    print("[scan] 新增 %d ｜ 变更 %d ｜ 删除 %d ｜ 耗时 %.1fs ｜ 分类 %s" % (len(new), len(changed), len(deleted), time.time() - t0, kinds))
    for row in (new + changed)[:40]:
        print("   [%s] %-11s %s" % (row["change"][:3], row["kind"], row["rel"][:92]))
    if len(new) + len(changed) > 40:
        print("   ... 另有 %d 条未列" % (len(new) + len(changed) - 40))
    pending = [k for k, v in st["files"].items() if not v.get("absorbed")]
    print("[scan] 待吸收 %d 项" % len(pending))
    return 0


def cmd_apply(args):
    st = load_state()
    t0 = time.time()
    pend = []
    for rel, e in st["files"].items():
        if not e.get("absorbed"):
            pend.append((rel, e))
    if not pend:
        st["last_apply"] = now()
        save_state(st)
        print("[apply] 无待吸收项（秒退）")
        return 0
    imported, suggested, registered, dups = [], [], [], []
    kbidx = kb_index(st)
    for rel, e in sorted(pend):
        src = os.path.join(TRAE_WS, rel.replace("/", os.sep))
        if not os.path.exists(src):
            e["absorbed"] = True
            e["absorbed_at"] = now()
            continue
        kind = e.get("kind", "data")
        if kind == "knowledge":
            dst, copied, dup = import_knowledge(rel, kbidx)
            e["absorbed"] = True
            e["absorbed_at"] = now()
            if dup:
                e["duplicate_of"] = dup
                dups.append((rel, dup))
            else:
                e["imported_to"] = os.path.relpath(dst, ROOT).replace(os.sep, "/")
                imported.append(rel)
        elif kind == "deliverable":
            hint = archive_hint(rel)
            e["absorbed"] = True
            e["absorbed_at"] = now()
            e["archive_hint"] = hint
            suggested.append((rel, hint))
        else:
            e["absorbed"] = True
            e["absorbed_at"] = now()
            registered.append((rel, kind))
    st["last_apply"] = now()
    save_state(st)
    lines = []
    lines.append("")
    lines.append("### " + now() + " · Trae 同步（吸收 #" + str(len(st.get("runs", [])) + 1) + "）")
    lines.append("")
    lines.append("- **检测**：待吸收 %d 项 ｜ 耗时 %.1fs" % (len(pend), time.time() - t0))
    lines.append("- **已入库（knowledge → trae-outputs/knowledge/）**：%d 件" % len(imported))
    for r in imported[:20]:
        lines.append("    - " + r)
    lines.append("- **已登记（data/code/project，只登记不搬）**：%d 件" % len(registered))
    lines.append("- **交付件归档建议（%d 件，**未自动搬**，待 Eric 裁决）**：" % len(suggested))
    lines.append("- **已在库（内容重复，跳过导入）：%d 件**" % len(dups))
    for r, d in dups[:15]:
        lines.append("    - %s  ==  %s" % (r, d))
    for r, h in suggested:
        lines.append("    - %s  →  %s" % (r, h if h else "（待指定目标目录）"))
    lines.append("")
    write_ledger(lines)
    st.setdefault("runs", []).append({"at": now(), "imported": len(imported), "suggested": len(suggested)})
    save_state(st)
    print("[apply] 入库 %d ｜ 已存在跳过 %d ｜ 归档建议 %d ｜ 登记 %d ｜ 台账 %s" % (len(imported), len(dups), len(suggested), len(registered), os.path.basename(LEDGER)))
    return 0


def copy_tree(src, dst, exts):
    n = 0
    for root, dirs, files in os.walk(src):
        dirs[:] = [d for d in dirs if d not in (".git", "node_modules", "__pycache__", "output", ".venv")]
        for f in files:
            if os.path.splitext(f.lower())[1] not in exts:
                continue
            s = os.path.join(root, f)
            rel = os.path.relpath(s, src).replace(os.sep, "/")
            d = os.path.join(dst, rel.replace("/", os.sep))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            try:
                shutil.copy2(s, d)
                n += 1
            except Exception:
                pass
    return n


def cmd_mirror(args):
    if not os.path.isdir(MIRROR):
        print("[mirror] 镜像目录不存在: " + MIRROR)
        return 2
    n = 0
    core = os.path.join(MIRROR, "core")
    os.makedirs(core, exist_ok=True)
    for f in ["MEMORY.md", "SOUL.md", "USER.md", "AGENTS.md", "IDENTITY.md"]:
        s = os.path.join(ROOT, f)
        if os.path.exists(s):
            shutil.copy2(s, os.path.join(core, f))
            n += 1
    n += copy_tree(os.path.join(ROOT, "memory"), os.path.join(MIRROR, "workspace-memory"), {".md", ".txt", ".jsonl"})
    if os.path.isdir(SI):
        n += copy_tree(SI, os.path.join(MIRROR, "self-improving"), {".md", ".json"})
    idx = os.path.join(MIRROR, "INDEX.md")
    with open(idx, "w", encoding="utf-8", newline="\n") as f:
        f.write("# OpenClaw KB / MEMORY 镜像\n\n")
        f.write("- 生成时间：" + now() + "（本机，由 toolbox/trae_sync.py --mirror 自动刷新）\n")
        f.write("- 来源：`" + ROOT + "`（OpenClaw 工作区）\n")
        f.write("- 用途：Trae 侧只读副本，便于检索 B166ER 的长期记忆、日记与知识库\n")
        f.write("- 性质：**自动同步**（每次 trae_sync 运行时刷新）\n\n")
        f.write("## 目录\n\n")
        f.write("| 目录 | 内容 | 来源 |\n|---|---|---|\n")
        f.write("| `core/` | MEMORY.md、SOUL.md、USER.md、AGENTS.md、IDENTITY.md | `workspace/` |\n")
        f.write("| `self-improving/` | 执行教训 corrections.md、规则 rules*.md | `self-improving/` |\n")
        f.write("| `workspace-memory/` | 主体记忆库：按主题/日期组织的 .md/.txt/.jsonl | `workspace/memory/` |\n")
        f.write("| `knowledge/` | 知识库附件与索引 | `knowledge/` |\n\n")
        f.write("本次复制 %d 个文件。\n" % n)
    print("[mirror] 已刷新 %d 个文件 → %s" % (n, MIRROR))
    return 0


def cmd_status(args):
    st = load_state()
    files = st.get("files", {})
    pend = [(k, v) for k, v in files.items() if not v.get("absorbed")]
    print("[status] 上次扫描 %s ｜ 上次吸收 %s ｜ 已知文件 %d ｜ 待吸收 %d" % (st.get("last_scan", "-"), st.get("last_apply", "-"), len(files), len(pend)))
    for k, v in sorted(pend)[:30]:
        print("   [待吸收] %-11s %-28s %s" % (v.get("kind", "?"), v.get("detected_at", "?"), k[:80]))
    return 0


def main():
    ap = argparse.ArgumentParser(description="Trae 工作区同步管线")
    ap.add_argument("--scan", action="store_true", help="检测 + 分类 + 记录指纹")
    ap.add_argument("--apply", action="store_true", help="执行吸收（入库 + 台账 + 归档建议）")
    ap.add_argument("--mirror", action="store_true", help="反向镜像：刷新 Trae 侧我的记忆副本")
    ap.add_argument("--status", action="store_true", help="报新鲜度")
    args = ap.parse_args()
    rc = 0
    if args.status:
        rc |= cmd_status(args)
    if args.scan:
        rc |= cmd_scan(args)
    if args.apply:
        rc |= cmd_apply(args)
    if args.mirror:
        rc |= cmd_mirror(args)
    if not (args.status or args.scan or args.apply or args.mirror):
        ap.print_help()
    return rc


if __name__ == "__main__":
    sys.exit(main())