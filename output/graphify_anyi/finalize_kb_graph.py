# -*- coding: utf-8 -*-
"""finalize_kb_graph.py - 多知识库图谱 v2.3 收口

流程（承 v2.2 的 finalize_v21.py，改为「注册表驱动的全库图」）：
  ① merge-graphs 合并全部分图（--previous 保社区 ID 稳定）
  ② 实体归一（canonicalize）
  ③ 重新聚类
  ④ LLM 社区命名（MiniMax）
  ⑤ 导出交互 HTML
  ⑥ 同映射分析（节点/边/社区/枢纽/关系类型）
  ⑦ 同步交付包

新增于 2026-12-15（Eric「图不是给我看的，是给你自己看的」）。
"""
import io
import os
import sys
import json
import glob
import time
import shutil
import subprocess

sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import canonicalize as CAN
import analyze_v21 as AN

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

EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged5")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15"
PREV = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09\安逸知识图谱_graph_v2.2.json"

os.makedirs(os.path.join(MD, "graphify-out"), exist_ok=True)


def sh(a, t=5400, env=None, cwd=None):
    r = subprocess.run(a, capture_output=True, timeout=t, env=env, cwd=cwd)
    return (r.stdout + r.stderr).decode("utf-8", "replace"), r.returncode


def main():
    env = dict(os.environ)
    env["GRAPHIFY_BACKEND"] = "openai"
    env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
    env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
    env["PYTHONIOENCODING"] = "utf-8:replace"

    g_all = sorted(glob.glob(os.path.join(WORK, "graphs", "*", "graph.json")))
    g_off = sorted(glob.glob(os.path.join(WORK, "graphs_office", "*", "graph.json")))
    print(f"① 合并分图 {len(g_all)} 个 ＋ office {len(g_off)} 个 = {len(g_all) + len(g_off)} ...", flush=True)
    C = os.path.join(MD, "graphify-out", "graph.json")
    args = [EXE, "merge-graphs"] + g_all + g_off + ["--out", C]
    if os.path.exists(PREV):
        args += ["--previous", PREV]
        print("   （--previous 指向 v2.2，保社区 ID 稳定）", flush=True)
    o, rc = sh(args)
    print("   rc=%d" % rc, flush=True)
    json.dump(g_all + g_off, open(os.path.join(MD, "merge_inputs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    print("② 实体归一 ...", flush=True)
    B = os.path.join(MD, "pre_canon.json")
    if os.path.exists(C):
        shutil.copy2(C, B)
    st = CAN.canonicalize(B, C)
    print("   " + json.dumps(st, ensure_ascii=False), flush=True)

    print("③ 重新聚类 ...", flush=True)
    o, rc = sh([EXE, "cluster-only", MD, "--no-viz"], cwd=MD)
    print("   rc=%d" % rc, flush=True)

    print("④ 社区命名（MiniMax）...", flush=True)
    # ★ --missing-only：只命名还没名字的社区（增量路径用，全量命名要 ~291 秒）
    MISSING_ONLY = "--missing-only" in sys.argv
    for attempt in range(6):
        t0 = time.time()
        _lb = [EXE, "label", MD, "--model", "MiniMax-M2.5", "--batch-size", "16",
               "--max-concurrency", "2"]
        if MISSING_ONLY:
            _lb.append("--missing-only")
        o, rc = sh(_lb, env=env, cwd=MD)
        try:
            d = json.load(open(C, encoding="utf-8"))
            ns = [n.get("community_name") for n in d.get("nodes", [])]
            real = {x for x in ns if x and not str(x).startswith("Community ")}
        except Exception:
            real = set()
        print("   命名尝试 %d：%.0fs ｜ 已命名社区 %d%s" % (attempt + 1, time.time() - t0, len(real),
              "（仅补缺）" if MISSING_ONLY else ""), flush=True)
        if MISSING_ONLY and len(real) > 0:
            break
        if len(real) >= 700:
            break
        time.sleep(30)

    print("⑤ 导出交互图 ...", flush=True)
    o, rc = sh([EXE, "export", "html", "--graph", C, "--node-limit", "5000",
                "--out", os.path.join(MD, "graph.html")])
    print("   " + (o.strip().split("\n")[-1][:140] if o.strip() else "rc=%d" % rc), flush=True)

    print("⑥ 分析 ...", flush=True)
    final = AN.analyze(C)
    stats = {
        "nodes": len(final["nodes"]), "links": len(final["links"]),
        "communities": len(final["named"]), "aliased": final["aliased"],
        "graphs_merged": len(g_all) + len(g_off),
        "graphs_plain": len(g_all), "graphs_office": len(g_off), "canonicalize": st,
        "uniq": final["uniq"], "counts": dict(final["cnt"]),
        "hubs": [[final["lab"].get(n), k] for n, k in final["hubs"][:40]],
        "relations": dict(final["rel"]),
    }
    json.dump(stats, open(os.path.join(MD, "kb_graph_stats.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("   节点 %d ｜ 边 %d ｜ 已命名社区 %d" % (stats["nodes"], stats["links"], stats["communities"]), flush=True)

    print("⑦ 同步交付包 ...", flush=True)
    os.makedirs(PKG, exist_ok=True)
    shutil.copy2(C, os.path.join(PKG, "安逸知识图谱_graph_v2.3.json"))
    for src, dst in ((os.path.join(MD, "graph.html"), "安逸知识图谱_交互视图_v2.3.html"),
                     (os.path.join(MD, "graphify-out", "graph.html"), "安逸知识图谱_交互视图_v2.3.html"),
                     (os.path.join(MD, "graphify-out", "GRAPH_REPORT.md"), "安逸知识图谱_图谱报告_v2.3.md"),
                     (os.path.join(MD, "kb_graph_stats.json"), "分析数据_枢纽与社区_v2.3.json")):
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(PKG, dst))
            print("   " + dst, flush=True)
    print("   交付包:", PKG, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
