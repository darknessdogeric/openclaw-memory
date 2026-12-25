# -*- coding: utf-8 -*-
"""build_kb_graph.py - 多知识库图谱建图编排器（注册表驱动）

★ 数据源：toolbox/kb_registry.py（治理规则 G2：状态必须可复算，不得手写计数）
★ 复用 skills/graphify 的 pipeline（graphify.exe 逐目录建分图 → merge-graphs 合并）
★ 排除重复副本与系统目录；obsidian-vault 发布层默认不建图（含内部信息、体量大）
★ 已存在的分图走 cached，不重复建

用法:
    python output/graphify_anyi/build_kb_graph.py --plan          # 只列计划
    python output/graphify_anyi/build_kb_graph.py --build         # 建缺失分图
    python output/graphify_anyi/build_kb_graph.py --workers 4     # 指定并发

新增于 2026-12-15（Eric「图不是给我看的，是给你自己看的」）。
"""
import io
import os
import sys
import json
import time
import shutil
import subprocess

# --- B166ER no-window guard: console children must not allocate a window ---
import subprocess as _sp_guard
_NOWIN_G = getattr(_sp_guard, "CREATE_NO_WINDOW", 0)
if not getattr(_sp_guard, "_b166er_nowin", False):
    _run0 = _sp_guard.run
    _pop0 = _sp_guard.Popen
    def _run1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _run0(*a, **kw)
    def _pop1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _pop0(*a, **kw)
    _sp_guard.run = _run1
    _sp_guard.Popen = _pop1
    _sp_guard._b166er_nowin = True
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = r"D:\B166ER-openclaw\workspace"
WORK = os.path.join(ROOT, "output", "graphify_anyi")
GRAPHS = os.path.join(WORK, "graphs")
LOGS = os.path.join(WORK, "logs")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
for d in (WORK, GRAPHS, LOGS):
    os.makedirs(d, exist_ok=True)

# ---------------------------------------------------------------- 载体 -> 建图目录
# 粒度：目录过大会被 graphify 自己分块，>= 80 文件的目录建议按子目录拆
# 来源：kb_registry.py 的 13 个载体（治理规则 G2）
CARRIER_DIRS = [
    # (载体 id, 目录绝对路径, 说明)
    ("Hotel-Industry-KB", os.path.join(ROOT, "Hotel-Industry-KB"), "正本 · 酒店行业地图坐标系"),
    ("memory/hotel-industry", os.path.join(ROOT, "memory", "hotel-industry"), "正本 · 案例与存量改造方法论"),
    ("knowledge/hotel-industry", os.path.join(ROOT, "knowledge", "hotel-industry"), "历史 · 九大职能"),
    ("knowledge/hotel-standards", os.path.join(ROOT, "knowledge", "hotel-standards"), "历史 · SOP 骨架"),
    ("knowledge/bashu-culture", os.path.join(ROOT, "knowledge", "bashu-culture"), "历史 · 巴蜀文化纹样/民俗"),
    ("memory/酒店行业", os.path.join(ROOT, "memory", "酒店行业"), "历史 · 中文早期笔记"),
    ("AnYi-KB", os.path.join(ROOT, "AnYi-KB"), "归档 · 安逸旧版结构化"),
    ("universal-kb/01_中国历史", os.path.join(ROOT, "universal-kb", "01_中国历史"), "归档 · 外部 · 中国历史"),
    ("universal-kb/02_酒店行业", os.path.join(ROOT, "universal-kb", "02_酒店行业"), "归档 · 外部 · 酒店行业研判原文"),
    ("universal-kb/03_文旅景区综合", os.path.join(ROOT, "universal-kb", "03_文旅景区综合"), "归档 · 外部 · 文旅景区"),
    ("universal-kb/11_信源体系", os.path.join(ROOT, "universal-kb", "11_信源体系"), "归档 · 外部 · 信源体系"),
]

# 明确不建图的载体（附理由，进日志）
EXCLUDED = [
    ("anyi/anyi-ops-kb", "重复副本（内容已回迁主库，建图会重复计数）"),
    ("obsidian-vault", "发布层 2,866 件，含安逸内部信息，且与主库高度重叠"),
    (".openclaw/knowledge", "OpenClaw 运行时目录，系统自管"),
    ("knowledge（容器）", "容器本身无内容，三个子库已单独建图"),
    ("anyi-ops-kb（已有分图）", "16 个子目录分图已存在于 graphs/，走 cached"),
]

# 产业发展部里缺失的分图（2026-12-09 快照漏建）
DEV_MISSING = [
    r"D:\产业发展部\安逸集团集团组织架构",
    r"D:\产业发展部\旗下酒店\古尔沟华美达",
    r"D:\产业发展部\旗下酒店\各子公司10月汇报材料(全) - 2026年子公司口径",
    r"D:\产业发展部\集团科创部",
]


def tag(p):
    return (p.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]


def count_files(d):
    n = 0
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in (".git", "node_modules", "__pycache__", "graphify-out")]
        for f in fs:
            if f.lower().endswith((".md", ".txt", ".pdf", ".docx", ".xlsx", ".csv", ".json")):
                n += 1
    return n


def plan():
    rows = []
    for cid, d, note in CARRIER_DIRS:
        if not os.path.isdir(d):
            rows.append((cid, d, note, 0, "缺目录"))
            continue
        n = count_files(d)
        out = os.path.join(GRAPHS, tag(d))
        st = "cached" if os.path.exists(os.path.join(out, "graph.json")) else "待建"
        rows.append((cid, d, note, n, st))
    for d in DEV_MISSING:
        if not os.path.isdir(d):
            rows.append(("DEV", d, "缺目录", 0, "缺目录"))
            continue
        n = count_files(d)
        out = os.path.join(GRAPHS, tag(d))
        st = "cached" if os.path.exists(os.path.join(out, "graph.json")) else "待建"
        rows.append(("DEV", d, "产业发展部缺失分图", n, st))
    return rows


def run_one(item):
    cid, d, note = item
    name = tag(d)
    out = os.path.join(GRAPHS, name)
    log = os.path.join(LOGS, name + ".log")
    if os.path.exists(os.path.join(out, "graph.json")):
        return {"dir": d, "status": "cached", "name": name}
    if not os.path.isdir(d):
        return {"dir": d, "status": "missing", "name": name}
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
        gj = os.path.join(out, "graph.json")
        nn = ee = 0
        if os.path.exists(gj):
            try:
                g = json.load(open(gj, encoding="utf-8"))
                nn = len(g.get("nodes", []))
                ee = len(g.get("links", []))
            except Exception:
                pass
        return {"dir": d, "status": "ok" if r.returncode == 0 else "rc%d" % r.returncode,
                "name": name, "sec": round(time.time() - t0, 1),
                "nodes": nn, "edges": ee,
                "tail": txt.strip().split("\n")[-1][:120]}
    except Exception as e:
        return {"dir": d, "status": "err", "name": name, "err": str(e)[:160]}


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--plan"
    rows = plan()
    print("=== 建图计划（载体 -> 目录 -> 状态）===")
    todo = 0
    for cid, d, note, n, st in rows:
        print(f"  {st:8s} {n:5d} 件  {cid:26s} {note}")
        if st == "待建":
            todo += 1
    print()
    print(f"合计 {len(rows)} 个目录 ｜ 待建 {todo} ｜ 已缓存 {len([r for r in rows if r[4] == 'cached'])}")
    print()
    print("=== 明确不建图的载体 ===")
    for cid, why in EXCLUDED:
        print(f"  {cid:26s} {why}")
    if mode != "--build":
        print()
        print("（--plan 只列计划；加 --build 实际建图）")
        return 0
    if todo == 0:
        print("无待建目录。")
        return 0
    workers = 4
    if "--workers" in sys.argv:
        workers = int(sys.argv[sys.argv.index("--workers") + 1])
    items = [(cid, d, note) for cid, d, note, n, st in rows if st == "待建"]
    print(f"开始建图 {len(items)} 个目录，线程池 {workers}", flush=True)
    done = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        for res in ex.map(run_one, items):
            done.append(res)
            print(f"[{res.get('status'):7s}] {res.get('name', '')[-58:]:58s} "
                  f"{res.get('sec', 0):6.1f}s  n={res.get('nodes', 0)} e={res.get('edges', 0)}", flush=True)
            json.dump(done, open(os.path.join(LOGS, "kb_graph_build_status.json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
    ok = [x for x in done if x["status"] in ("ok", "cached")]
    print(f"\n完成 {len(ok)} / {len(items)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
