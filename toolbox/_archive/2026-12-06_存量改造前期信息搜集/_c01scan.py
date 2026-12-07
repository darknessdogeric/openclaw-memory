import os, json
ROOT = os.getcwd()
SI = os.path.join(ROOT, "eval")
base_path = os.path.join(SI, "encoding_baseline_2026-11-17.json")
known = {}
if os.path.exists(base_path):
    bj = json.load(open(base_path, encoding="utf-8"))
    for it in bj.get("items", []):
        known[it["path"]] = it.get("ufffd", 0)
def _md_files(base):
    for dp, dn, fn in os.walk(base):
        for f in fn:
            if f.lower().endswith((".md", ".txt")):
                yield os.path.join(dp, f)
cur = {}
for base in [SI, os.path.join(ROOT, "anyi-ops-kb"), os.path.join(ROOT, "memory")]:
    if not os.path.isdir(base): continue
    for p in _md_files(base):
        rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
        try:
            t = open(p, "rb").read().decode("utf-8")
            n = t.count("�")
        except UnicodeDecodeError as e:
            n = 1000
        cur[rel] = n
for rel, n in sorted(cur.items()):
    k = known.get(rel)
    if k is None:
        if n > 0:
            print("!! 新增且损坏:", rel, "ufffd=", n)
    else:
        if n > k:
            print("!! 增量损坏:", rel, k, "->", n)
print("--- 扫描完成 ---")