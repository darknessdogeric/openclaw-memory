# -*- coding: utf-8 -*-
"""retry_office.py - 低并发重跑空图的 Office 目录（429 退避）
"""
import io, os, sys, json, subprocess, shutil, time, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
STAGE = os.path.join(WORK, "office_stage")
GRAPHS = os.path.join(WORK, "graphs_office")
LOGS = os.path.join(WORK, "logs")
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"

st = json.load(open(os.path.join(WORK, "office_status.json"), encoding="utf-8"))
todo = [x["dir"] for x in st if x["status"] == "empty"]
print("待重跑 %d 个目录" % len(todo), flush=True)
def name_of(d):
    return (d.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]
results = []
def run(d):
    nm = name_of(d)
    stage = os.path.join(STAGE, nm)
    out = os.path.join(GRAPHS, nm)
    if not os.path.isdir(stage):
        return (d, "nostage")
    if os.path.exists(os.path.join(out, "graph.json")):
        return (d, "cached")
    last = ""
    for attempt in range(4):
        try:
            r = subprocess.run([EXE, stage, "--model", "MiniMax-M2.5", "--no-viz"],
                               capture_output=True, timeout=5400, env=env)
            txt = (r.stdout + r.stderr).decode("utf-8", "replace")
            open(os.path.join(LOGS, "OFFICE_" + nm + ".log"), "w", encoding="utf-8").write(txt)
            src = os.path.join(stage, "graphify-out")
            if os.path.isdir(src):
                if os.path.isdir(out): shutil.rmtree(out, ignore_errors=True)
                shutil.move(src, out)
            if "nodes," in txt:
                n = 0
                gj = os.path.join(out, "graph.json")
                if os.path.exists(gj):
                    try: n = len(json.load(open(gj, encoding="utf-8")).get("nodes", []))
                    except Exception: pass
                return (d, "ok %d节点" % n)
            last = [l for l in txt.split("\n") if "failed" in l or "429" in l or "ERROR" in l]
            last = last[0][:110] if last else txt.strip().split("\n")[-1][:110]
        except Exception as e:
            last = str(e)[:110]
        time.sleep(60 * (attempt + 1))
    return (d, "fail: " + last)
for d in todo:
    dd, s = run(d)
    results.append({"dir": d, "status": s})
    print("[%s] %s" % (s, os.path.basename(dd)[:52]), flush=True)
    json.dump(results, open(os.path.join(WORK, "office_retry.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n重跑完成：%d / %d" % (sum(1 for x in results if x["status"].startswith("ok")), len(todo)), flush=True)
