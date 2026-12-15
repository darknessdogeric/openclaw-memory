# -*- coding: utf-8 -*-
"""build_kb_graph_refresh.py - 补建「已变更范围」的分图（2026-12-15）

背景：13 载体全量建图后，发现 anyi-ops-kb 的两个子图仍是 12-09 快照
（00_全域商业市场认知 无 v3.0、无归档区路径；02_项目 无今日回迁的 31 件）。

策略：**不重建全部 936 件**，只补真正变了的范围：
  ① 00_全域商业市场认知（111 件）—— 酒店行业口径层，含 v3.0 现行版 ＋ 版本族归档
  ② 04_行业研究（含今日回迁的国庆全景小红书 9 图渲染件）
  ③ 02_项目/美团充电宝会员跳转合作（今日回迁的 13 件）

产出仍进 output/graphify_anyi/graphs/，随后重跑 finalize_kb_graph.py 重新合并。
"""
import io
import os
import sys
import json
import time
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\B166ER-openclaw\workspace"
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
WORK = os.path.join(ROOT, "output", "graphify_anyi")
GRAPHS = os.path.join(WORK, "graphs")
LOGS = os.path.join(WORK, "logs")
KB = os.path.join(ROOT, "anyi-ops-kb")

TARGETS = [
    os.path.join(KB, "00_全域商业市场认知"),
    os.path.join(KB, "04_行业研究"),
    os.path.join(KB, "02_项目", "美团充电宝会员跳转合作"),
]


def tag(p):
    return (str(p).replace(":", "").replace("\\", "__").replace("/", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]


def count_files(d):
    n = 0
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in (".git", "node_modules", "__pycache__", "graphify-out")]
        for f in fs:
            if f.lower().endswith((".md", ".txt", ".pdf", ".docx", ".xlsx", ".csv", ".json")):
                n += 1
    return n


def run_one(d):
    name = tag(d)
    out = os.path.join(GRAPHS, name)
    log = os.path.join(LOGS, name + ".refresh.log")
    env = dict(os.environ)
    env["GRAPHIFY_BACKEND"] = "deepseek"
    env["PYTHONIOENCODING"] = "utf-8:replace"
    t0 = time.time()
    try:
        r = subprocess.run([EXE, d, "--model", "deepseek-chat", "--no-viz"],
                           capture_output=True, timeout=5400, env=env)
        txt = (r.stdout + r.stderr).decode("utf-8", "replace")
        with open(log, "w", encoding="utf-8") as f:
            f.write(txt)
        src_out = os.path.join(d, "graphify-out")
        if os.path.isdir(src_out):
            if os.path.isdir(out):
                shutil.rmtree(out, ignore_errors=True)
            shutil.move(src_out, out)
        nn = ee = 0
        gj = os.path.join(out, "graph.json")
        if os.path.exists(gj):
            g = json.load(open(gj, encoding="utf-8"))
            nn = len(g.get("nodes", []))
            ee = len(g.get("links", []))
        return {"dir": d, "status": "ok" if r.returncode == 0 else "rc%d" % r.returncode,
                "name": name, "sec": round(time.time() - t0, 1), "nodes": nn, "edges": ee}
    except Exception as e:
        return {"dir": d, "status": "err", "name": name, "err": str(e)[:160]}


if __name__ == "__main__":
    print("=== 补建计划 ===")
    items = []
    for d in TARGETS:
        if not os.path.isdir(d):
            print("   [缺] %s" % d[-70:])
            continue
        print("   %5d 件  %s" % (count_files(d), d[-70:]))
        items.append(d)
    print()
    print(f"开始补建 {len(items)} 个范围，线程池 3", flush=True)
    done = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(run_one, items):
            done.append(res)
            print("[%-7s] %-52s %6.1fs n=%s e=%s" % (res.get("status"), res.get("name", "")[-50:],
                                                     res.get("sec", 0), res.get("nodes", 0), res.get("edges", 0)), flush=True)
    print("完成 %d / %d" % (len([x for x in done if x["status"] == "ok"]), len(items)))
