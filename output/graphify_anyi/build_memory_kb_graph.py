# -*- coding: utf-8 -*-
"""build_memory_kb_graph.py - memory 酒店主场单文件 KB 的分图（2026-12-15）

背景：kb_registry 只管目录，漏了 memory/ 顶层的**单文件主题库**。其中酒店主场的
5 个单文件（约 300 KB）＋ memory/hotel/（38 件）是高价值且时效可用的资产，
但都不在图谱里。

做法：把 5 个单文件复制到临时 staging 目录（graphify 需要目录），
连同 memory/hotel/ 一起建图，产物进 graphs/，staging 随即删除。

范围纪律：**不建整个 memory/**（1,988 件，含日志/梦境/日常记录，成本高、噪声大）。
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
STAGE = os.path.join(WORK, "_stage_memory_kb")

# 酒店主场单文件（注册表 memory-topic-kb 的可建图子集）
TOP_FILES = [
    "hotel-industry-knowledge-base.md",
    "hotel-revenue-management-knowledge-base-v5.md",
    "hotel-new-media-marketing-knowledge-base-v2.md",
    "hotel-ai-applications-knowledge-base.md",
    "hotel-groups-brands-models.md",
]


def tag(p):
    return (str(p).replace(":", "").replace("\\", "__").replace("/", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]


def count_files(d):
    n = 0
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in (".git", "__pycache__", "graphify-out")]
        for f in fs:
            if f.lower().endswith((".md", ".txt", ".pdf", ".docx", ".xlsx", ".csv", ".json")):
                n += 1
    return n


def run_one(job):
    d, name = job
    out = os.path.join(GRAPHS, name)
    log = os.path.join(LOGS, name + ".memkb.log")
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
    # staging：放 5 个酒店单文件
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE, ignore_errors=True)
    os.makedirs(STAGE, exist_ok=True)
    copied = 0
    for f in TOP_FILES:
        s = os.path.join(ROOT, "memory", f)
        if not os.path.exists(s):
            print("   [缺]", f)
            continue
        shutil.copy2(s, os.path.join(STAGE, f))
        copied += 1
    tot = sum(os.path.getsize(os.path.join(STAGE, f)) for f in os.listdir(STAGE))
    print("staging 已备 %d 个单文件｜%d KB" % (copied, tot // 1024))

    jobs = [
        (STAGE, tag(STAGE) + "__memory_kb_top"),
        (os.path.join(ROOT, "memory", "hotel"), tag(os.path.join(ROOT, "memory", "hotel"))),
    ]
    print()
    print("=== 建图计划 ===")
    for d, n in jobs:
        print("   %5d 件  %s" % (count_files(d), d[-64:]))
    print()
    done = []
    with ThreadPoolExecutor(max_workers=2) as ex:
        for res in ex.map(run_one, jobs):
            done.append(res)
            print("[%-7s] %-48s %6.1fs n=%s e=%s" % (res.get("status"), res.get("name", "")[-46:],
                                                     res.get("sec", 0), res.get("nodes", 0), res.get("edges", 0)), flush=True)
    shutil.rmtree(STAGE, ignore_errors=True)
    print("staging 已清理")
    print("完成 %d / %d" % (len([x for x in done if x["status"] == "ok"]), len(jobs)))
