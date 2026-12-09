# -*- coding: utf-8 -*-
"""retry_office2.py - 小目录优先 + 长文截断 + 双后端回退
"""
import io, os, sys, json, subprocess, shutil, time, glob
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
STAGE = os.path.join(WORK, "office_stage")
GRAPHS = os.path.join(WORK, "graphs_office")
LOGS = os.path.join(WORK, "logs")
TRUNC = 24000   # 每份文本截断上限（字符），降低单次 token 与限速压力

def env_for(backend):
    e = dict(os.environ)
    e["PYTHONIOENCODING"] = "utf-8:replace"
    if backend == "openai":
        e["GRAPHIFY_BACKEND"] = "openai"
        e["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
        e["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
    else:
        e["GRAPHIFY_BACKEND"] = "deepseek"
    return e

def prep(d):
    """把转换文本复制到工作目录并截断，避免污染 stage 目录、降低 token"""
    wd = os.path.join(WORK, "_office_work", d)
    if os.path.isdir(wd):
        shutil.rmtree(wd, ignore_errors=True)
    os.makedirs(wd, exist_ok=True)
    for b, ds, fs in os.walk(os.path.join(STAGE, d)):
        for f in fs:
            src = os.path.join(b, f)
            rel = os.path.relpath(src, os.path.join(STAGE, d))
            dst = os.path.join(wd, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try:
                t = open(src, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            if len(t) > TRUNC:
                t = t[:TRUNC] + "\n…（长文已截断，全文见原始 docx）\n"
            open(dst, "w", encoding="utf-8", newline="\n").write(t)
    return wd

todo = []
for d in sorted(os.listdir(STAGE)):
    if os.path.exists(os.path.join(GRAPHS, d, "graph.json")):
        continue
    n = sum(len(fs) for _, _, fs in os.walk(os.path.join(STAGE, d)))
    if n:
        todo.append((n, d))
todo.sort()
print("待补建 %d 个目录（小目录优先），总文本 %d" % (len(todo), sum(n for n, _ in todo)), flush=True)

results = []
for n, d in todo:
    out = os.path.join(GRAPHS, d)
    if os.path.exists(os.path.join(out, "graph.json")):
        results.append({"dir": d, "status": "cached"}); continue
    wd = prep(d)
    got = False
    for backend, model in (("openai", "MiniMax-M2.5"), ("deepseek", "deepseek-chat")):
        for attempt in range(3):
            try:
                r = subprocess.run([EXE, wd, "--model", model, "--no-viz"],
                                   capture_output=True, timeout=3600, env=env_for(backend))
                txt = (r.stdout + r.stderr).decode("utf-8", "replace")
                open(os.path.join(LOGS, "OFFICE_" + d + ".log"), "w", encoding="utf-8").write(txt)
                src = os.path.join(wd, "graphify-out")
                if os.path.isdir(src):
                    if os.path.isdir(out): shutil.rmtree(out, ignore_errors=True)
                    shutil.move(src, out)
                if "nodes," in txt:
                    cnt = 0
                    gj = os.path.join(out, "graph.json")
                    if os.path.exists(gj):
                        try: cnt = len(json.load(open(gj, encoding="utf-8")).get("nodes", []))
                        except Exception: pass
                    results.append({"dir": d, "status": "ok %d节点" % cnt, "backend": backend})
                    print("[ok %d节点/%s] %s" % (cnt, backend, d[-54:]), flush=True)
                    got = True
                    break
            except Exception as e:
                txt = str(e)[:80]
            time.sleep(45 * (attempt + 1))
        if got: break
    if not got:
        results.append({"dir": d, "status": "fail"})
        print("[fail] %s" % d[-54:], flush=True)
    json.dump(results, open(os.path.join(WORK, "office_retry2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(wd, ignore_errors=True)
print("\n完成 %d / %d" % (sum(1 for x in results if x["status"].startswith(("ok","cached"))), len(todo)), flush=True)
