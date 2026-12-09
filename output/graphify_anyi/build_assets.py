# -*- coding: utf-8 -*-
"""build_assets.py - 图片/CAD/音视频资产清单 → 单独建图（一次合并进大图）
"""
import io, os, sys, json, shutil, subprocess
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import asset_manifest as AM
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
ASSETS = os.path.join(WORK, "asset_stage")
GRAPHS = os.path.join(WORK, "graphs_office")
shutil.rmtree(ASSETS, ignore_errors=True)
os.makedirs(ASSETS, exist_ok=True)
if os.path.isdir(os.path.join(GRAPHS, "_assets")):
    shutil.rmtree(os.path.join(GRAPHS, "_assets"), ignore_errors=True)

ROOTS = []
for base in (r"D:\产业发展部\旗下酒店", r"D:\产业发展部", r"D:\B166ER-openclaw\workspace\anyi-ops-kb"):
    for d in sorted(os.listdir(base)):
        p = os.path.join(base, d)
        if os.path.isdir(p):
            ROOTS.append(p)
total = 0
made = 0
for p in ROOTS:
    label = p.replace("\\", "_").replace(":", "")[-40:]
    r = AM.scan(p, ASSETS, label)
    if r:
        made += 1
        total += r["count"]
        print("  %-46s 资产 %4d" % (os.path.basename(p)[:44], r["count"]), flush=True)
print("\n资产目录 %d 个 ｜ 资产总数 %d" % (made, total), flush=True)
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"
r = subprocess.run([EXE, ASSETS, "--model", "MiniMax-M2.5", "--no-viz"],
                   capture_output=True, timeout=5400, env=env)
txt = (r.stdout + r.stderr).decode("utf-8", "replace")
open(os.path.join(WORK, "logs", "ASSETS.log"), "w", encoding="utf-8").write(txt)
out = os.path.join(GRAPHS, "_assets")
src = os.path.join(ASSETS, "graphify-out")
if os.path.isdir(src):
    if os.path.isdir(out): shutil.rmtree(out, ignore_errors=True)
    shutil.move(src, out)
for l in txt.strip().split("\n")[-6:]:
    print("   " + l[:170], flush=True)
if os.path.exists(os.path.join(out, "graph.json")):
    d = json.load(open(os.path.join(out, "graph.json"), encoding="utf-8"))
    print("\n资产图：节点 %d ｜ 边 %d" % (len(d.get("nodes", [])), len(d.get("links", []))), flush=True)
