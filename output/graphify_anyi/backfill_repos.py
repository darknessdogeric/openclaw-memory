# -*- coding: utf-8 -*-
"""backfill_repos.py - 给已交付的归一图补齐来源标签（repos），并重算三口径统计
不重跑命名：用 pre_canon.json（未归一、含 repo）的原始节点回填别名成员的来源
"""
import io, os, sys, json, collections, shutil
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import analyze_v21 as AN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
C = os.path.join(MD, "graphify-out", "graph.json")
B = os.path.join(MD, "pre_canon.json")
A = os.path.join(MD, "nooffice", "graph.json")

pre = json.load(open(B, encoding="utf-8"))
label2repos = collections.defaultdict(set)
for n in pre.get("nodes", []):
    r = n.get("repo")
    if r:
        label2repos[str(n.get("label", ""))].add(r)
can = json.load(open(C, encoding="utf-8"))
filled = 0
for n in can.get("nodes", []):
    names = {str(n.get("label", ""))} | set(n.get("aliases") or [])
    repos = []
    for nm in names:
        for r in sorted(label2repos.get(nm, [])):
            if r not in repos:
                repos.append(r)
    if not repos and n.get("repo"):
        repos = [n["repo"]]
    if repos:
        n["repos"] = repos
        filled += 1
json.dump(can, open(C, "w", encoding="utf-8"), ensure_ascii=False)
print("回填 repos 的节点: %d / %d" % (filled, len(can.get("nodes", []))))
shutil.copy2(C, os.path.join(PKG, "安逸知识图谱_graph_v2.1.json"))

print("\n=== 三口径重算（同映射）===")
res = {}
for tag, gp in (("A_md_txt_pdf", A), ("B_含Office", B), ("C_归一后", C)):
    r = AN.analyze(gp)
    res[tag] = r
    print("[%s] 节点 %d ｜ 边 %d" % (tag, len(r["nodes"]), len(r["links"])))
    for k, v in r["ip"].items():
        print("     %-14s %4d" % (k, v))
final = res["C_归一后"]
S = json.load(open(os.path.join(MD, "v21_stats.json"), encoding="utf-8"))
S["interfaces"] = {k: {"A": res["A_md_txt_pdf"]["ip"][k], "B": res["B_含Office"]["ip"][k],
                       "C": final["ip"][k]} for k in final["ip"]}
S["unique"] = final["uniq"]
S["counts"] = dict(final["cnt"])
S["hubs"] = [[final["lab"].get(n), k] for n, k in final["hubs"][:40]]
S["relations"] = dict(final["rel"])
S["nodes"] = len(final["nodes"]); S["links"] = len(final["links"])
S["communities"] = len(final["named"]); S["aliased"] = final["aliased"]
json.dump(S, open(os.path.join(MD, "v21_stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nv21_stats 已更新")
