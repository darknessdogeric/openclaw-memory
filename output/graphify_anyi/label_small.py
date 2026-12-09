# -*- coding: utf-8 -*-
"""label_small.py - 小批次社区命名（避开 Token Plan 上限），带重试
"""
import io, os, sys, json, subprocess, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
MD = r"D:\B166ER-openclaw\workspace\output\graphify_anyi\merged3"
env = dict(os.environ)
env["GRAPHIFY_BACKEND"] = "openai"
env["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
env["PYTHONIOENCODING"] = "utf-8:replace"
G = os.path.join(MD, "graphify-out", "graph.json")
def named_count():
    try:
        d = json.load(open(G, encoding="utf-8"))
        ns = [n.get("community_name") for n in d.get("nodes", [])]
        real = [x for x in ns if x and not str(x).startswith("Community ")]
        return len(real), len(set(real))
    except Exception:
        return 0, 0
for attempt in range(6):
    t0 = time.time()
    r = subprocess.run([EXE, "label", MD, "--model", "MiniMax-M2.5",
                        "--batch-size", "12", "--max-concurrency", "1"],
                       capture_output=True, timeout=7000, env=env, cwd=MD)
    o = (r.stdout + r.stderr).decode("utf-8", "replace")
    tot, uniq = named_count()
    print("[尝试 %d] %.0fs ｜ 已命名节点 %d ｜ 去重社区 %d" % (attempt+1, time.time()-t0, tot, uniq), flush=True)
    tail = [l for l in o.strip().split("\n") if l.strip()][-3:]
    for l in tail:
        print("    " + l[:150], flush=True)
    if uniq >= 800:
        print("命名基本完成", flush=True)
        break
    time.sleep(45)
print("最终命名社区数:", named_count()[1], flush=True)
