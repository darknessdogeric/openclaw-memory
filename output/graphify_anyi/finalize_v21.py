# -*- coding: utf-8 -*-
"""finalize_v21.py - v2.1 收口：合并 → 实体归一 → 聚类 → 社区命名 → 导出 → 同步交付包
前置：office 补建完成（graphs_office 覆盖全部有 Office 文件的目录）
"""
import io, os, sys, json, glob, shutil, subprocess, time
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import canonicalize as CAN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
os.makedirs(os.path.join(MD, "graphify-out"), exist_ok=True)
def sh(a, t=3500, env=None, cwd=None):
    r = subprocess.run(a, capture_output=True, timeout=t, env=env, cwd=cwd)
    return (r.stdout + r.stderr).decode("utf-8","replace"), r.returncode
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"

gjs = sorted(glob.glob(os.path.join(WORK, "graphs", "*", "graph.json"))) + \
      sorted(glob.glob(os.path.join(WORK, "graphs_office", "*", "graph.json")))
print("① 合并 %d 个分图..." % len(gjs), flush=True)
out = os.path.join(MD, "graphify-out", "graph.json")
o, rc = sh([EXE, "merge-graphs"] + gjs + ["--out", out])
d = json.load(open(out, encoding="utf-8"))
print("   合并后：节点 %d ｜ 边 %d" % (len(d.get("nodes", [])), len(d.get("links", []))), flush=True)

print("② 实体归一...", flush=True)
cand = os.path.join(MD, "graphify-out", "graph_canon.json")
st = CAN.canonicalize(out, cand)
print("   %s" % json.dumps(st, ensure_ascii=False), flush=True)
shutil.copy2(cand, out)

print("③ 重新聚类（社区结构会变）...", flush=True)
o, rc = sh([EXE, "cluster-only", MD, "--model", "MiniMax-M2.5", "--no-viz", "--max-concurrency", "1"], cwd=MD)
print("   " + [l for l in o.strip().split("\n") if l.strip()][-1][:150], flush=True)

print("④ 社区命名（小批次）...", flush=True)
for attempt in range(4):
    t0 = time.time()
    o, rc = sh([EXE, "label", MD, "--model", "MiniMax-M2.5", "--batch-size", "12",
                "--max-concurrency", "1"], env=env, cwd=MD)
    dd = json.load(open(out, encoding="utf-8"))
    ns = [n.get("community_name") for n in dd.get("nodes", [])]
    real = {x for x in ns if x and not str(x).startswith("Community ")}
    print("   尝试 %d：%.0fs ｜ 已命名社区 %d" % (attempt+1, time.time()-t0, len(real)), flush=True)
    if len(real) >= 800:
        break
    time.sleep(40)

print("⑤ 导出交互图...", flush=True)
o, rc = sh([EXE, "export", "html", "--graph", out, "--node-limit", "5000",
            "--out", os.path.join(MD, "graph.html")])
print("   " + [l for l in o.strip().split("\n") if l.strip()][-1][:150], flush=True)

print("⑥ 同步交付包...", flush=True)
dd = json.load(open(out, encoding="utf-8"))
ns = [n.get("community_name") for n in dd.get("nodes", [])]
real = {x for x in ns if x and not str(x).startswith("Community ")}
copies = [("graph.html", "安逸知识图谱_交互视图_v2.1.html"),
          ("graph.json", "安逸知识图谱_graph_v2.1.json"),
          ("GRAPH_REPORT.md", "安逸知识图谱_自动产物_全量抽取_v2.1.md")]
for src, dst in copies:
    s = os.path.join(MD, "graphify-out", src)
    if os.path.exists(s):
        shutil.copy2(s, os.path.join(PKG, dst))
        print("   %-42s %8.1f MB" % (dst, os.path.getsize(s)/1024/1024))
stats = {"nodes": len(dd.get("nodes", [])), "links": len(dd.get("links", [])),
         "communities": len(real), "graphs": len(gjs), "canonicalize": st}
json.dump(stats, open(os.path.join(MD, "v21_stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nv2.1 完成:", json.dumps(stats, ensure_ascii=False), flush=True)
