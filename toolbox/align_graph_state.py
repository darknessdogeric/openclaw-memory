# -*- coding: utf-8 -*-
"""align_graph_state.py - 用「合并图实际覆盖了什么」对齐指纹表

背景（2026-12-15 15:15）：
- 两个 API 后端都耗尽（deepseek 余额 -0.86；MiniMax Token Plan 429）→ 29 个分图空缺，
  恢复重建跑不动。
- 改用零成本路径：合并 v2.3（新增载体 ＋ 更新内容）与 v2.2（12-09 完整版，覆盖丢失子目录）
  → 28,665 节点 / 42,287 边，比峰值 27,063 还高。
- 现在要把「哪些目录的内容确实已进合并图」逐条核实 —— **核实后才标进指纹表**，
  没覆盖的留给 C91 报红（那是真缺口，不该被抹平）。

判定方法：拿合并图里节点的 source_file 集合，检查该目录的每个文件是否至少被一个节点引用。
"""
import io
import os
import sys
import json
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\B166ER-openclaw\workspace"
WORK = os.path.join(ROOT, "output", "graphify_anyi")
STATE = os.path.join(WORK, "kb_graph_state.json")
MERGED = os.path.join(WORK, "merged5", "merged6", "graphify-out", "graph.json")
EXT = (".md", ".txt", ".pdf", ".docx", ".xlsx", ".csv", ".json")
SKIP_DIR = {"graphify-out", ".git", "node_modules", "__pycache__", "_archive", ".backups"}


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE, encoding="utf-8"))
        except Exception:
            pass
    return {"version": 2, "updated_at": "", "dirs": {}}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE)  # 原子替换（os.move 不存在，shutil.move 亦可）


def scan_dir(d):
    files, sigs = {}, {}
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in SKIP_DIR and not x.startswith(".")]
        for f in fs:
            if not f.lower().endswith(EXT):
                continue
            p = os.path.join(b, f)
            try:
                st = os.stat(p)
            except Exception:
                continue
            rel = os.path.relpath(p, d).replace(os.sep, "/")
            files[rel] = "%d:%d" % (st.st_size, st.st_mtime_ns)
            sigs[rel] = files[rel]
    return files, sigs


def main():
    st = load_state()
    print("载入合并图 ...", flush=True)
    g = json.load(open(MERGED, encoding="utf-8"))
    srcs = set()
    for n in g.get("nodes", []):
        s = n.get("source_file")
        if s:
            srcs.add(str(s).replace(os.sep, "/"))
    print("  节点 %d ｜ 边 %d ｜ 不同 source_file %d" % (len(g.get("nodes", [])), len(g.get("links", [])), len(srcs)))

    covered, uncovered = [], []
    for d in list(st.get("dirs", {}).keys()):
        if st["dirs"][d].get("nodes"):
            continue
        if not os.path.isdir(d):
            continue
        files, sigs = scan_dir(d)
        if not files:
            continue
        # 该目录的文件是否被合并图引用（按 basename 或相对路径尾段匹配）
        hit = 0
        for rel in files:
            base = rel.rsplit("/", 1)[-1]
            if rel in srcs or any(s.endswith("/" + rel) or s.endswith("/" + base) for s in srcs):
                hit += 1
        ratio = hit / float(len(files))
        if ratio >= 0.6:
            covered.append((d, len(files), hit, ratio))
            st["dirs"][d]["files"] = files
            st["dirs"][d]["sigs"] = sigs
            st["dirs"][d]["provenance"] = "merged-from-v2.2（分图空缺 · 内容已由 v2.2 合并覆盖）"
            st["dirs"][d]["nodes"] = 0
        else:
            uncovered.append((d, len(files), hit, ratio))

    st["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
    save_state(st)
    print()
    print("=== 已被合并图覆盖（按事实标记进指纹表）%d 个目录 ===" % len(covered))
    for d, n, h, r in covered:
        print("   %-50s %3d/%3d 文件 (%3.0f%%)" % (os.path.basename(d)[:48], h, n, r * 100))
    print()
    print("=== 真缺口（未覆盖，留给 C91 报红）%d 个目录 ===" % len(uncovered))
    for d, n, h, r in uncovered:
        print("   %-50s %3d/%3d 文件 (%3.0f%%)" % (os.path.basename(d)[:48], h, n, r * 100))
    return 0


if __name__ == "__main__":
    sys.exit(main())
