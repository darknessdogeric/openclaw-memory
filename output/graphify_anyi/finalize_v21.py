# -*- coding: utf-8 -*-
"""finalize_v21.py - v2.1 收口（口径可比）
① 口径A：仅 md/txt/pdf ＋ 代码（合并原分图）  → nooffice/graph.json
② 口径B：含 Office（合并全部分图，未归一）  → pre_canon/graph.json
③ 口径C：实体归一后                              → graphify-out/graph.json
④ 重新聚类 → 小批次命名 → 导出
⑤ 用同一套映射算三个口径的层间接口 → 报告
"""
import io, os, sys, json, glob, shutil, subprocess, time
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import canonicalize as CAN
import analyze_v21 as AN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
VERSION = os.environ.get("GF_VERSION", "v2.2")
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
os.makedirs(os.path.join(MD, "graphify-out"), exist_ok=True)
os.makedirs(os.path.join(MD, "nooffice"), exist_ok=True)
def sh(a, t=3500, env=None, cwd=None):
    r = subprocess.run(a, capture_output=True, timeout=t, env=env, cwd=cwd)
    return (r.stdout + r.stderr).decode("utf-8","replace"), r.returncode
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"

g_all = sorted(glob.glob(os.path.join(WORK, "graphs", "*", "graph.json")))
g_off = sorted(glob.glob(os.path.join(WORK, "graphs_office", "*", "graph.json")))
print("① 口径A 合并（仅原分图 %d 个）..." % len(g_all), flush=True)
A = os.path.join(MD, "nooffice", "graph.json")
o, rc = sh([EXE, "merge-graphs"] + g_all + ["--out", A])
print("   rc=%d" % rc, flush=True)
json.dump(g_all, open(os.path.join(MD, "merge_inputs_A.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("② 口径B 合并（全部分图 %d 个）..." % (len(g_all)+len(g_off)), flush=True)
B = os.path.join(MD, "pre_canon.json")
o, rc = sh([EXE, "merge-graphs"] + g_all + g_off + ["--out", B])
print("   rc=%d" % rc, flush=True)
json.dump(g_all + g_off, open(os.path.join(MD, "merge_inputs_B.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("③ 实体归一...", flush=True)
C = os.path.join(MD, "graphify-out", "graph.json")
st = CAN.canonicalize(B, C)
print("   %s" % json.dumps(st, ensure_ascii=False), flush=True)

print("④ 重新聚类 + 命名...", flush=True)
o, rc = sh([EXE, "cluster-only", MD, "--model", "MiniMax-M2.5", "--no-viz", "--max-concurrency", "1"], cwd=MD)
for attempt in range(5):
    t0 = time.time()
    o, rc = sh([EXE, "label", MD, "--model", "MiniMax-M2.5", "--batch-size", "12",
                "--max-concurrency", "1"], env=env, cwd=MD)
    d = json.load(open(C, encoding="utf-8"))
    ns = [n.get("community_name") for n in d.get("nodes", [])]
    real = {x for x in ns if x and not str(x).startswith("Community ")}
    print("   命名尝试 %d：%.0fs ｜ 已命名社区 %d" % (attempt+1, time.time()-t0, len(real)), flush=True)
    if len(real) >= 800:
        break
    time.sleep(40)

print("⑤ 导出交互图...", flush=True)
o, rc = sh([EXE, "export", "html", "--graph", C, "--node-limit", "5000",
            "--out", os.path.join(MD, "graph.html")])
print("   " + [l for l in o.strip().split("\n") if l.strip()][-1][:140], flush=True)

print("⑥ 三口径同映射分析...", flush=True)
res = {}
for tag, gp in (("A_md_txt_pdf", A), ("B_含Office", B), ("C_归一后", C)):
    r = AN.analyze(gp)
    res[tag] = r
    print("   %-12s 节点 %d ｜ 边 %d ｜ 接口 %s" % (tag, len(r["nodes"]), len(r["links"]),
          {k: v for k, v in list(r["ip"].items())[:3]}), flush=True)
final = res["C_归一后"]
stats = {"nodes": len(final["nodes"]), "links": len(final["links"]),
         "communities": len(final["named"]), "aliased": final["aliased"],
         "graphs": len(g_all)+len(g_off), "canonicalize": st,
         "interfaces": {k: {"A": res["A_md_txt_pdf"]["ip"][k], "B": res["B_含Office"]["ip"][k],
                            "C": final["ip"][k]} for k in final["ip"]},
         "unique": final["uniq"], "counts": dict(final["cnt"]),
         "hubs": [[final["lab"].get(n), k] for n, k in final["hubs"][:40]],
         "relations": dict(final["rel"])}
json.dump(stats, open(os.path.join(MD, "v21_stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({"version": VERSION}, open(os.path.join(MD, "version.json"), "w", encoding="utf-8"))

print("⑦ 同步交付包...", flush=True)
for src, dst in (("graphify-out/graph.html", "安逸知识图谱_交互视图_%s.html" % VERSION),
                 ("graphify-out/graph.json", "安逸知识图谱_graph_%s.json" % VERSION),
                 ("graphify-out/GRAPH_REPORT.md", "安逸知识图谱_自动产物_全量抽取_%s.md" % VERSION)):
    s = os.path.join(MD, src)
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(PKG, dst))
        print("   %-42s %8.1f MB" % (dst, os.path.getsize(s)/1024/1024))
print("\nv2.1 管线完成", flush=True)
