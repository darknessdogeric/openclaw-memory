# -*- coding: utf-8 -*-
"""corpus_health.py v1.1 - 语料体检（分层阈值）
v1.1 修正：近似去重按语料层分阈值 —— 流水账/日报类（同模板）用严阈值，判「模板相似」不判「内容重复」；
         eval 扫描纳入 .json（评测基线是 json，之前被扩展名过滤漏掉）
"""
import hashlib
import io, os, sys, re, json, zlib, collections, argparse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

K = 32; SHINGLE = 5; MAX_SH = 320; BANDS = 8
THRESH_DOC = 0.70      # 知识文档：近似重复判定
MIN_SH = 40            # 最小规模守卫：两侧 shingle 数都需达到，否则不判重复（避免极短文件伪重复）
THRESH_LOG = 0.88      # 流水账/日报：模板相似不算重复
MERSENNE = (1 << 61) - 1
MULTS = [1000003 + i * 7919 for i in range(K)]
ADDS = [i * 104729 + 17 for i in range(K)]

def shingles(text, k=SHINGLE):
    s = re.sub(r"\s+", "", text)
    if len(s) <= k:
        return {s} if s else set()
    n = len(s) - k + 1
    step = max(1, n // MAX_SH)
    return {s[i:i+k] for i in range(0, n, step)[:MAX_SH]}

def minhash(shs):
    # ★ 2026-12-18 修（真 bug）：原实现用 crc32 & 0x7FFFFFFF 作 base —— 只有 31 位熵，
    #   却拿去喂 61 位空间的置换。min 值因此几乎完全由「各文件里 crc32 最小的那个 shingle」
    #   决定：两个内容毫无关系的文件只要共有一个 crc32 很小的 shingle，32 个置换的最小值
    #   就全部相同，Jaccard 估计恒为 1.0000。
    #   实测：eval/.last_scan.json 与 memory/dreaming/light/2026-08-26.md 真实 Jaccard
    #   仅 0.0125（交集 4／并集 319），minhash 估计却是 1.0000 —— 由此 C80 的语料重复率
    #   与 C81 的评测隔离判定全部失真。
    #   修法：base 换成 64 位强散列（blake2b），置换用质数模（% MERSENNE）而非位掩码。
    base = [int.from_bytes(hashlib.blake2b(sh.encode("utf-8"), digest_size=8).digest(), "big") & MERSENNE
            for sh in shs]
    sig = [MERSENNE] * K
    for h in base:
        for i in range(K):
            v = (h * MULTS[i] + ADDS[i]) % MERSENNE
            if v < sig[i]:
                sig[i] = v
    return sig

def jaccard(a, b):
    return sum(1 for x, y in zip(a, b) if x == y) / float(K)

def collect_text_files(roots, exts=(".md", ".txt", ".json"), limit_bytes=1_200_000, max_files=9000):
    # ★ 2026-12-15 排除 graphify-out：图谱构建缓存（cache/ast、cache/semantic 下 299+ 件
    #   哈希命名 JSON）内容高度相似，但它是工具中间产物、不是语料。
    #   不排除会把 C80 语料重复率从 0.152 虚抬到 0.200（2026-12-15 实测）。
    files = []
    for root in roots:
        if not os.path.isdir(root):
            continue
        for b, ds, fs in os.walk(root):
            ds[:] = [x for x in ds if x not in (".git", "node_modules", "output", "_archive",
                                               "site-packages", "__pycache__", ".openclaw", "skills", "graphify-out")]
            for f in fs:
                if os.path.splitext(f)[1].lower() not in exts:
                    continue
                p = os.path.join(b, f)
                try:
                    if os.path.getsize(p) > limit_bytes:
                        continue
                except Exception:
                    continue
                files.append(p)
    return sorted(set(files))[:max_files]

def is_loglike(path):
    b = os.path.basename(path).lower()
    if b.startswith("20") and "-" in b:          # 2026-05-02.md / 2026-09-06-dashboard.md
        return True
    if "dashboard" in b or "会话记录" in b or "hb" in b.split(".")[0][:3]:
        return True
    return False

shingles_cache = {}

def is_registry_like(path):
    """清单/登记类文件（路径清单、注册表、基线列表）：由语料派生，内容出现在语料里是设计使然，
    不算「评测样本被语料包含」→ 评测隔离检查豁免此类"""
    try:
        t = open(path, encoding="utf-8", errors="replace").read()
    except Exception:
        return False
    lines = [l.strip() for l in t.split("\n") if l.strip()]
    if not lines:
        return False
    pathish = sum(1 for l in lines if ("\\" in l or "/" in l) and len(l) < 220)
    ratio = pathish / float(len(lines))
    if ratio >= 0.6:
        return True
    base = os.path.basename(path).lower()
    if any(k in base for k in ("索引", "清单", "目录", "总览", "moc", "index", "manifest", "vault", "目录树")):
        return True
    if path.endswith(".json"):
        try:
            d = json.loads(t)
        except Exception:
            return False
        if isinstance(d, dict):
            for k in ("files", "paths", "items", "list"):
                if k in d and isinstance(d[k], list) and d[k] and all(isinstance(x, str) for x in d[k]):
                    return True
    return False

def build_index(files):
    sigs = {}
    for p in files:
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        shs = shingles(t)
        if len(shs) < 3:
            continue
        shingles_cache[p] = shs
        sigs[p] = minhash(shs)
    return sigs

def lsh_bands(sig):
    r = K // BANDS
    return [zlib.crc32((str(bi) + "|" + "|".join(str(x) for x in sig[bi*r:(bi+1)*r])).encode("utf-8"))
            for bi in range(BANDS)]

def find_dup(sigs, thresh):
    buckets = collections.defaultdict(list)
    for p, s in sigs.items():
        for key in lsh_bands(s):
            buckets[key].append(p)
    pairs = set()
    for key, lst in buckets.items():
        if len(lst) < 2 or len(lst) > 80:
            continue
        for i in range(len(lst)):
            for j in range(i+1, len(lst)):
                a, b = lst[i], lst[j]
                if a > b: a, b = b, a
                pairs.add((a, b))
    out = []
    for a, b in pairs:
        j = jaccard(sigs[a], sigs[b])
        if j >= thresh:
            out.append((a, b, round(j, 3)))
    out.sort(key=lambda x: -x[2])
    return out

def group_dups(pairs):
    adj = collections.defaultdict(set)
    for a, b, j in pairs:
        adj[a].add(b); adj[b].add(a)
    seen = set(); groups = []
    for n in list(adj):
        if n in seen: continue
        stack = [n]; comp = []; seen.add(n)
        while stack:
            x = stack.pop(); comp.append(x)
            for y in adj[x]:
                if y not in seen:
                    seen.add(y); stack.append(y)
        if len(comp) > 1:
            groups.append(sorted(comp))
    groups.sort(key=len, reverse=True)
    return groups

PROV = re.compile(r"(source_file|来源|出处|原始文件|凭据|as[-_ ]?of|as_of|定版|版本号|v\d+\.\d+)", re.I)
STRUCT = re.compile(r"^#{1,3}\s|^\|.*\|$|^\d+\.\s|^- ", re.M)

def analyze(files, eval_files=()):
    sigs = build_index(files)
    doc_pairs = [(a, b, j) for a, b, j in find_dup(sigs, THRESH_DOC)
                 if not (is_loglike(a) and is_loglike(b))]
    log_pairs = [(a, b, j) for a, b, j in find_dup(sigs, THRESH_LOG)]
    doc_groups = group_dups(doc_pairs)
    dup_files = set()
    for g in doc_groups:
        dup_files.update(g)
    fam = collections.defaultdict(list)
    for p in files:
        stem = re.sub(r"[\s_（）()\[\]]+", "", os.path.splitext(os.path.basename(p))[0])
        stem = re.sub(r"[-—]?\d{4}[-.]?\d{2}[-.]?\d{2}.*$", "", stem)
        stem = re.sub(r"[vV]?\d+(\.\d+)*", "", stem).strip("_- ")
        if len(stem) >= 3:
            fam[stem].append(p)
    fams = {k: v for k, v in fam.items() if len(v) > 1}
    prov = struct = tot = 0
    for p in files:
        try:
            t = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        tot += 1
        if PROV.search(t[:4000]):
            prov += 1
        if len(STRUCT.findall(t)) >= 3:
            struct += 1
    esigs = build_index(eval_files) if eval_files else {}
    contaminated = []
    skipped_registry = []
    for ep, es in esigs.items():
        if is_registry_like(ep):
            skipped_registry.append(ep)
            continue
        for p, s in sigs.items():
            if min(len(shingles_cache.get(ep, ())), 40) < MIN_SH or len(shingles_cache.get(p, ())) < MIN_SH:
                continue
            if jaccard(es, s) >= THRESH_DOC:
                contaminated.append((ep, p, round(jaccard(es, s), 3)))
                break
    return {
        "files": len(files), "indexed": len(sigs),
        "dup_groups": len(doc_groups), "dup_files": len(dup_files),
        "dup_ratio": round(len(dup_files) / max(1, len(files)), 4),
        "dup_top_groups": [[os.path.basename(x) for x in g] for g in doc_groups[:40]],
        "log_dup_groups": len(group_dups(log_pairs)),
        "version_families": len(fams),
        "version_family_top": sorted([[k, len(v)] for k, v in fams.items()], key=lambda x: -x[1])[:25],
        "provenance_ratio": round(prov / max(1, tot), 4),
        "structured_ratio": round(struct / max(1, tot), 4),
        "eval_files": len(eval_files), "eval_contaminated": len(contaminated),
        "eval_registry_skipped": [os.path.basename(x) for x in skipped_registry],
        "eval_contaminated_examples": [[os.path.basename(a), os.path.basename(b), c] for a, b, c in contaminated[:20]],
        "thresholds": {"doc": THRESH_DOC, "log": THRESH_LOG, "K": K},
        "dims": {
            "纯净度": "近似重复文件 %.2f%%（知识文档层 J≥%.2f；流水账层 J≥%.2f 另计）" % (
                100*len(dup_files)/max(1,len(files)), THRESH_DOC, THRESH_LOG),
            "多样性": "版本族 %d 个（同物多版）" % len(fams),
            "溯源率": "带来源/凭据/时点字段 %.1f%%" % (100*prov/max(1,tot)),
            "可学性": "有结构化骨架 %.1f%%" % (100*struct/max(1,tot)),
            "评测隔离": "评测集 %d 个，与语料重合 %d 个" % (len(eval_files), len(contaminated)),
        },
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", nargs="+", required=True)
    ap.add_argument("--out", default=None)
    ap.add_argument("--eval-roots", nargs="*", default=[])
    args = ap.parse_args()
    files = collect_text_files(args.roots)
    ev = collect_text_files(args.eval_roots) if args.eval_roots else []
    print("语料 %d 个 ｜ 评测 %d 个" % (len(files), len(ev)), flush=True)
    res = analyze(files, ev)
    print(json.dumps(res["dims"], ensure_ascii=False, indent=1))
    print("重复组 %d ｜ 重复文件 %d ｜ 版本族 %d ｜ 流水账模板组 %d" %
          (res["dup_groups"], res["dup_files"], res["version_families"], res["log_dup_groups"]))
    if args.out:
        os.makedirs(os.path.dirname(args.out), exist_ok=True)
        json.dump(res, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("已写", args.out)

if __name__ == "__main__":
    main()
