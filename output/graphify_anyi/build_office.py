# -*- coding: utf-8 -*-
"""build_office.py - Office 文档转换 + 重建图（后台）
"""
import io, os, sys, json, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import office_text as OT
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
STAGE = os.path.join(WORK, "office_stage")
GRAPHS = os.path.join(WORK, "graphs_office")
LOGS = os.path.join(WORK, "logs")
for d in (STAGE, GRAPHS, LOGS):
    os.makedirs(d, exist_ok=True)

DEV = r"D:\产业发展部"
KB = r"D:\B166ER-openclaw\workspace\anyi-ops-kb"
DIRS = []
for d in sorted(os.listdir(DEV)):
    p = os.path.join(DEV, d)
    if os.path.isdir(p):
        DIRS.append(p)
for d in sorted(os.listdir(KB)):
    p = os.path.join(KB, d)
    if os.path.isdir(p):
        DIRS.append(p)

def sanitize(p):
    return (p.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]

def convert(d):
    name = sanitize(d)
    stage = os.path.join(STAGE, name)
    os.makedirs(stage, exist_ok=True)
    n, empty, err = OT.convert_tree(d, stage)
    return (d, name, stage, n, empty, err)

print("=== 第一步：批量转换 Office 文档 ===", flush=True)
t0 = time.time()
res = []
with ThreadPoolExecutor(max_workers=6) as ex:
    for d, name, stage, n, empty, err in ex.map(convert, DIRS):
        res.append({"dir": d, "name": name, "stage": stage, "n": n})
        if n:
            print("   %-56s 提取 %4d ｜ 空 %3d ｜ 失败 %3d" % (os.path.basename(d)[:54], n, empty, err), flush=True)
tot = sum(x["n"] for x in res)
print("转换完成：%d 个文件，耗时 %.0fs" % (tot, time.time()-t0), flush=True)

print("\n=== 第二步：对转换结果建图 ===", flush=True)
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"
def build(item):
    d, name, stage, n = item["dir"], item["name"], item["stage"], item["n"]
    if n == 0:
        return (d, "skip")
    out = os.path.join(GRAPHS, name)
    if os.path.exists(os.path.join(out, "graph.json")):
        return (d, "cached")
    try:
        r = subprocess.run([EXE, stage, "--model", "MiniMax-M2.5", "--no-viz"],
                           capture_output=True, timeout=7200, env=env)
        txt = (r.stdout + r.stderr).decode("utf-8", "replace")
        open(os.path.join(LOGS, "OFFICE_" + name + ".log"), "w", encoding="utf-8").write(txt)
        src = os.path.join(stage, "graphify-out")
        if os.path.isdir(src):
            if os.path.isdir(out): shutil.rmtree(out, ignore_errors=True)
            shutil.move(src, out)
        return (d, ("ok" if "nodes," in txt else "empty"))
    except Exception as e:
        return (d, "err:" + str(e)[:60])
built = []
with ThreadPoolExecutor(max_workers=5) as ex:
    for d, s in ex.map(build, res):
        built.append({"dir": d, "status": s})
        print("   [%s] %s" % (s, os.path.basename(d)[:52]), flush=True)
        json.dump(built, open(os.path.join(WORK, "office_status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(built, open(os.path.join(WORK, "office_status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nOffice 图完成：%d / %d" % (sum(1 for x in built if x["status"] in ("ok","cached")), len(res)), flush=True)
