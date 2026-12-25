# -*- coding: utf-8 -*-
"""merge_graph_versions.py — 合并两个图谱版本，恢复覆盖面（零 API 成本）

背景（2026-12-15 15:00）：
- 14:03 那轮 finalize 因 deepseek 余额透支（402）＋ MiniMax Token Plan 用量上限（429），
  把 31 个分图覆盖成空图，合并图从 27,063 节点掉到 18,953。
- 护栏（空图不覆盖好图）挡住了进一步损坏，但已丢的分图要重建需要 API 额度，而两个后端都耗尽。
- **12-09 的 v2.2（22,761 节点 / 35,947 边）完好保留在磁盘上**，它覆盖了那些丢失子目录
  （v2.2 是 12-09 建的，那时 anyi-ops-kb 的分图都还在）。

做法：把 v2.3（新增载体、更新内容）与 v2.2（丢失子目录）按 canonical_label 合并去重，
      再本地重聚类（cluster-only 不需要 API），最后尽力补命名（label --missing-only，429 则跳过）。

用法:
    python toolbox/merge_graph_versions.py            # 合并 + 聚类 + 尽力命名
    python toolbox/merge_graph_versions.py --no-label # 不做命名（纯本地，零 API）
"""
import io
import os
import sys
import json
import time
import shutil
import subprocess

# --- B166ER no-window guard: console children must not allocate a window ---
import subprocess as _sp_guard
_NOWIN_G = getattr(_sp_guard, "CREATE_NO_WINDOW", 0)
if not getattr(_sp_guard, "_b166er_nowin", False):
    _run0 = _sp_guard.run
    _pop0 = _sp_guard.Popen
    def _run1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _run0(*a, **kw)
    def _pop1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _pop0(*a, **kw)
    _sp_guard.run = _run1
    _sp_guard.Popen = _pop1
    _sp_guard._b166er_nowin = True

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "output", "graphify_anyi")
MD = os.path.join(WORK, "merged5")
EXE = os.path.join(os.path.expanduser("~"), ".local", "bin", "graphify.exe")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15"

A_PATH = os.path.join(MD, "graphify-out", "graph.json")                       # v2.3 现役
B_PATH = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09\安逸知识图谱_graph_v2.2.json"  # v2.2 旧版
OUT = os.path.join(MD, "merged6", "graphify-out", "graph.json")


def key_of(n):
    for f in ("canonical_label", "norm_label", "label", "id"):
        v = n.get(f)
        if v:
            return f + "=" + str(v)
    return "id=" + str(n.get("id"))


def load(p):
    g = json.load(open(p, encoding="utf-8"))
    return g, g.get("nodes", []), g.get("links", [])


def merge():
    print("载入 v2.3（现役）...", flush=True)
    ga, na, la = load(A_PATH)
    print("  节点 %d ｜ 边 %d" % (len(na), len(la)))
    print("载入 v2.2（旧版 · 覆盖丢失子目录）...", flush=True)
    gb, nb, lb = load(B_PATH)
    print("  节点 %d ｜ 边 %d" % (len(nb), len(lb)))

    # A 优先（更新），B 补缺
    out_nodes, idmap = [], {}
    seen = {}
    for n in na:
        k = key_of(n)
        seen[k] = len(out_nodes)
        idmap[n["id"]] = n["id"]
        out_nodes.append(n)
    added = 0
    for n in nb:
        k = key_of(n)
        if k in seen:
            continue
        seen[k] = len(out_nodes)
        idmap[n["id"]] = n["id"]
        out_nodes.append(n)
        added += 1
    print("合并后节点 %d（v2.3 保留 %d ＋ v2.2 补入 %d）" % (len(out_nodes), len(na), added))

    def endpoints(l):
        s = l.get("source")
        t = l.get("target")
        if isinstance(s, dict):
            s = s.get("id")
        if isinstance(t, dict):
            t = t.get("id")
        return s, t

    out_links, lseen = [], set()
    for l in la + lb:
        s, t = endpoints(l)
        if s not in idmap or t not in idmap:
            continue
        ns, nt = idmap[s], idmap[t]
        typ = l.get("type") or l.get("relation") or l.get("label") or ""
        k = (ns, nt, typ)
        if k in lseen:
            continue
        lseen.add(k)
        nl = dict(l)
        nl["source"] = ns
        nl["target"] = nt
        out_links.append(nl)
    print("合并后边 %d" % len(out_links))

    g = {"directed": True, "multigraph": False, "graph": {"description": "v2.3 + v2.2 合并恢复"},
         "nodes": out_nodes, "links": out_links, "hyperedges": [],
         "merged_from": {"v2.3_nodes": len(na), "v2.2_nodes": len(nb), "at": time.strftime("%Y-%m-%d %H:%M:%S")}}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(g, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    print("已写", OUT, "%.1f MB" % (os.path.getsize(OUT) / 1048576.0))
    return len(out_nodes), len(out_links)


def cluster_only():
    """本地重聚类（不需要 API）。"""
    print("\\n→ 本地重聚类（cluster-only，不需要 API）...", flush=True)
    r = subprocess.run([EXE, "cluster-only", MD, "--no-viz", "--no-label"],
                       capture_output=True, timeout=3600, cwd=MD)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for l in [x for x in out.split("\n") if x.strip()][-5:]:
        print("   ", l[:150])
    return r.returncode


def label_missing():
    """尽力补命名（429 就跳过，社区名退化为 Community N，不影响遍历）。"""
    env = dict(os.environ)
    env["GRAPHIFY_BACKEND"] = "openai"
    env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
    env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
    print("\\n→ 补命名社区（label --missing-only，失败则跳过）...", flush=True)
    r = subprocess.run([EXE, "label", MD, "--model", "MiniMax-M2.5", "--missing-only",
                        "--batch-size", "12", "--max-concurrency", "1"],
                       capture_output=True, timeout=2400, env=env, cwd=MD)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    tail = [x for x in out.split("\n") if x.strip()][-3:]
    for l in tail:
        print("   ", l[:150])
    if "429" in out or "用量上限" in out:
        print("   ★ API 额度仍不可用 → 社区名退化为 Community N（不影响 query/path/explain）")
    return r.returncode


def export_and_sync():
    print("\\n→ 导出交互视图 + 同步交付包 ...", flush=True)
    r = subprocess.run([EXE, "export", "html", "--graph", OUT, "--node-limit", "5000",
                        "--out", os.path.join(MD, "merged6", "graph.html")],
                       capture_output=True, timeout=2400, cwd=MD)
    g = json.load(open(OUT, encoding="utf-8"))
    named = set(n.get("community_name") for n in g.get("nodes", []) if n.get("community_name"))
    print("   节点 %d ｜ 边 %d ｜ 已命名社区 %d" % (len(g.get("nodes", [])), len(g.get("links", [])), len(named)))
    os.makedirs(PKG, exist_ok=True)
    shutil.copy2(OUT, os.path.join(PKG, "安逸知识图谱_graph_v2.3.json"))
    for src, dst in ((os.path.join(MD, "merged6", "graph.html"), "安逸知识图谱_交互视图_v2.3.html"),
                     (os.path.join(MD, "merged6", "graphify-out", "GRAPH_REPORT.md"), "安逸知识图谱_图谱报告_v2.3.md")):
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(PKG, dst))
            print("   同步", dst)


def main():
    print("=== 合并恢复 ===")
    merge()
    cluster_only()
    if "--no-label" not in sys.argv:
        label_missing()
    export_and_sync()
    print("\\n完成。")


if __name__ == "__main__":
    main()
