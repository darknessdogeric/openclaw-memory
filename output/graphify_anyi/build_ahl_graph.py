# -*- coding: utf-8 -*-
"""build_ahl_graph.py - AHL 全量知识图谱（代码 AST ＋ 概念语义 ＋ 产品ID 确定性盘点）
"""
import io, os, sys, json, glob, time, shutil, hashlib, subprocess, collections
sys.path.insert(0, r"D:\B166ER-openclaw\workspace\output\graphify_anyi")
import canonicalize as CAN
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
EXE = r"C:\Users\ericz\.local\bin\graphify.exe"
AHL = r"D:\B166ER-openclaw\workspace\AHL项目"
OUT = os.path.join(AHL, "_图谱")
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi\ahl"
STAGE = os.path.join(WORK, "stage")
GRAPHS = os.path.join(WORK, "graphs")
for d in (OUT, WORK, STAGE, GRAPHS):
    os.makedirs(d, exist_ok=True)
ENV = dict(os.environ)
ENV["GRAPHIFY_BACKEND"] = "openai"
ENV["OPENAI_API_KEY"] = os.environ.get("MINIMAX_API_KEY", "")
ENV["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
ENV["PYTHONIOENCODING"] = "utf-8:replace"

def sha(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()

# ---------- 收集与去重 ----------
code_ext = (".py", ".js", ".bat", ".ps1", ".sh")
txt_ext = (".md", ".txt")
seen = {}
codes, texts = [], []
for b, ds, fs in os.walk(AHL):
    if "_图谱" in b:
        continue
    for f in fs:
        p = os.path.join(b, f)
        e = os.path.splitext(f)[1].lower()
        try:
            if os.path.getsize(p) > 3_000_000:
                continue
            h = sha(p)
        except Exception:
            continue
        rel = os.path.relpath(p, AHL)
        if e in code_ext:
            key = ("code", h)
            if key in seen:
                continue
            seen[key] = rel
            codes.append((p, rel))
        elif e in txt_ext:
            key = ("txt", h)
            if key in seen:
                continue
            seen[key] = rel
            texts.append((p, rel))
print("去重后：代码 %d 个 ｜ 文本 %d 个" % (len(codes), len(texts)), flush=True)

# ---------- 1) 代码层：AST 图 ----------
code_stage = os.path.join(STAGE, "code")
shutil.rmtree(code_stage, ignore_errors=True); os.makedirs(code_stage, exist_ok=True)
for p, rel in codes:
    dst = os.path.join(code_stage, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(p, dst)
def run_graph(dirpath, outdir):
    r = subprocess.run([EXE, dirpath, "--model", "MiniMax-M2.5", "--no-viz"],
                       capture_output=True, timeout=7200, env=ENV)
    txt = (r.stdout + r.stderr).decode("utf-8", "replace")
    src = os.path.join(dirpath, "graphify-out")
    if os.path.isdir(src):
        if os.path.isdir(outdir): shutil.rmtree(outdir, ignore_errors=True)
        shutil.move(src, outdir)
        ok = os.path.exists(os.path.join(outdir, "graph.json"))
    else:
        ok = False
    return ok, txt
print("[1/3] 代码层建图…", flush=True)
ok, t = run_graph(code_stage, os.path.join(GRAPHS, "code"))
print("   代码图: %s" % ("完成" if ok else "失败"), flush=True)
open(os.path.join(WORK, "code.log"), "w", encoding="utf-8").write(t)

# ---------- 2) 概念层：文本分块 ----------
print("[2/3] 概念层建图（%d 篇）…" % len(texts), flush=True)
CH = 6
chunks = [[] for _ in range(CH)]
for i, (p, rel) in enumerate(texts):
    chunks[i % CH].append((p, rel))
from concurrent.futures import ThreadPoolExecutor
def build_chunk(i):
    items = chunks[i]
    if not items:
        return (i, "empty")
    cs = os.path.join(STAGE, "txt%d" % i)
    shutil.rmtree(cs, ignore_errors=True); os.makedirs(cs, exist_ok=True)
    for p, rel in items:
        dst = os.path.join(cs, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
    ok, t = run_graph(cs, os.path.join(GRAPHS, "txt%d" % i))
    open(os.path.join(WORK, "txt%d.log" % i), "w", encoding="utf-8").write(t)
    return (i, "ok" if ok else "fail")
with ThreadPoolExecutor(max_workers=3) as ex:
    for i, s in ex.map(build_chunk, range(CH)):
        print("   块 %d: %s" % (i, s), flush=True)

# ---------- 3) 合并 ----------
print("[3/3] 合并…", flush=True)
gjs = sorted(glob.glob(os.path.join(GRAPHS, "*", "graph.json")))
merged_dir = os.path.join(WORK, "merged", "graphify-out")
os.makedirs(merged_dir, exist_ok=True)
out = os.path.join(merged_dir, "graph.json")
r = subprocess.run([EXE, "merge-graphs"] + gjs + ["--out", out], capture_output=True, timeout=3600, env=ENV)
print("   merge rc=%d ｜ 分图 %d" % (r.returncode, len(gjs)), flush=True)
d0 = json.load(open(out, encoding="utf-8"))
print("   合并后：节点 %d ｜ 边 %d" % (len(d0.get("nodes", [])), len(d0.get("links", []))), flush=True)

# 归一
st = CAN.canonicalize(out, out)
print("   归一: %s" % json.dumps(st, ensure_ascii=False), flush=True)

# 命名
for attempt in range(4):
    t0 = time.time()
    subprocess.run([EXE, "label", os.path.dirname(merged_dir), "--model", "MiniMax-M2.5",
                    "--batch-size", "12", "--max-concurrency", "1"],
                   capture_output=True, timeout=7200, env=ENV, cwd=os.path.dirname(merged_dir))
    d1 = json.load(open(out, encoding="utf-8"))
    named = {n.get("community_name") for n in d1.get("nodes", []) if n.get("community_name") and not str(n.get("community_name")).startswith("Community ")}
    print("   命名尝试 %d: %.0fs ｜ 社区 %d" % (attempt+1, time.time()-t0, len(named)), flush=True)
    if len(named) >= 200:
        break
    time.sleep(30)

# 导出
subprocess.run([EXE, "export", "html", "--graph", out, "--node-limit", "5000",
                "--out", os.path.join(WORK, "merged", "graph.html")], capture_output=True, timeout=3600, env=ENV)
d2 = json.load(open(out, encoding="utf-8"))
named = {n.get("community_name") for n in d2.get("nodes", []) if n.get("community_name") and not str(n.get("community_name")).startswith("Community ")}
stats = {"nodes": len(d2.get("nodes", [])), "links": len(d2.get("links", [])),
         "communities": len(named), "code_files": len(codes), "text_files": len(texts),
         "graphs": len(gjs), "canonicalize": st,
         "built_at": time.strftime("%Y-%m-%d %H:%M")}
json.dump(stats, open(os.path.join(WORK, "ahl_graph_stats.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n★ AHL 图谱完成:", json.dumps(stats, ensure_ascii=False), flush=True)
