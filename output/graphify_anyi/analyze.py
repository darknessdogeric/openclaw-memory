# -*- coding: utf-8 -*-
"""analyze.py - 合并所有分图 → 聚类命名 → 抽取全局关联（god nodes / 社区 / 关键路径）
"""
import io, os, sys, json, subprocess, glob, time, collections
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
GRAPHS = os.path.join(WORK, "graphs")
MERGED_DIR = os.path.join(WORK, "merged")
os.makedirs(MERGED_DIR, exist_ok=True)

def sh(args, t=3600, cwd=None, env=None):
    r = subprocess.run(args, capture_output=True, timeout=t, cwd=cwd, env=env)
    return (r.stdout + r.stderr).decode("utf-8", "replace"), r.returncode

gjs = sorted(glob.glob(os.path.join(GRAPHS, "*", "graph.json")))
print("待合并分图 %d 个" % len(gjs))
tot_n = tot_e = 0
for g in gjs:
    try:
        d = json.load(open(g, encoding="utf-8"))
        tot_n += len(d.get("nodes", [])); tot_e += len(d.get("links", []))
    except Exception:
        pass
print("合计节点 %d ｜ 边 %d" % (tot_n, tot_e))

out = os.path.join(MERGED_DIR, "merged-graph.json")
if gjs:
    env = dict(os.environ); env["GRAPHIFY_BACKEND"] = "deepseek"
    o, rc = sh([EXE, "merge-graphs"] + gjs + ["--out", out], t=3600, env=env)
    print("merge rc=%d" % rc)
    for ln in o.split("\n")[-8:]:
        print("   " + ln[:180])

if os.path.exists(out):
    d = json.load(open(out, encoding="utf-8"))
    nodes = d.get("nodes", []); links = d.get("links", [])
    print("\n合并后：节点 %d ｜ 边 %d ｜ 社区 %d" %
          (len(nodes), len(links), len({n.get("community") for n in nodes if n.get("community") is not None})))
    json.dump({"nodes": len(nodes), "links": len(links), "graphs": len(gjs)},
              open(os.path.join(WORK, "merged_stats.json"), "w", encoding="utf-8"), ensure_ascii=False)
