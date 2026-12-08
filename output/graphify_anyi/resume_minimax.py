# -*- coding: utf-8 -*-
"""resume_minimax.py - 用 MiniMax 后端补跑失败目录（一次性，放 output 下）
"""
import io, os, sys, json, subprocess, time, shutil
from concurrent.futures import ThreadPoolExecutor
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
GRAPHS = os.path.join(WORK, "graphs"); LOGS = os.path.join(WORK, "logs")
def tag(p):
    return (p.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]
st = json.load(open(os.path.join(WORK, "status.json"), encoding="utf-8"))
todo = [x["dir"] for x in st if x.get("status") not in ("ok", "cached")]
todo = [d for d in todo if os.path.isdir(d)]
print("待补跑 %d 个目录" % len(todo))
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
def run(d):
    name = tag(d); out = os.path.join(GRAPHS, name)
    if os.path.exists(os.path.join(out, "graph.json")):
        return (d, "cached")
    try:
        r = subprocess.run([EXE, d, "--model", "MiniMax-M2.5", "--no-viz"],
                           capture_output=True, timeout=5400, env=env)
        txt = (r.stdout + r.stderr).decode("utf-8", "replace")
        open(os.path.join(LOGS, name + ".log"), "w", encoding="utf-8").write(txt)
        src = os.path.join(d, "graphify-out")
        if os.path.isdir(src):
            if os.path.isdir(out): shutil.rmtree(out, ignore_errors=True)
            shutil.move(src, out)
        ok = "nodes," in txt
        return (d, "ok" if ok else "empty")
    except Exception as e:
        return (d, "err:" + str(e)[:60])
res = []
with ThreadPoolExecutor(max_workers=4) as ex:
    for d, s in ex.map(run, todo):
        res.append({"dir": d, "status": s})
        print("[%s] %s" % (s, d[-70:]), flush=True)
json.dump(res, open(os.path.join(WORK, "resume_status.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("完成", sum(1 for x in res if x["status"] in ("ok", "cached")), "/", len(todo))
