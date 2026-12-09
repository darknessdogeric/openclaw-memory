# -*- coding: utf-8 -*-
"""analyze_v21.py - v2.1 分析 ＋ 报告生成（口径对照三层）
"""
import io, os, sys, json, glob, collections, datetime
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"

HOTELS = ("华龙","花园","总府","国堰","川宾","茶山","乐山","古尔沟","天府山庄","锦宾","新良")
LAYER = {
    "行业层": ["产发·酒店行业研判","产发·行业观点","产发·外部相关资料","产发·新业态服务商调研","KB·04_行业研究","KB·04_情报","KB·10_政策追踪"],
    "集团层": ["产发·重要文件","产发·十五五规划","产发·综合汇报材料","产发·给董事长的单独汇报","产发·意见建议","产发·安逸集团集团组织架构","产发·集团制度与授权体系","KB·01_集团文件","KB·00_安逸集团知识库总览","KB·00_全域商业市场认知","KB·12_战略研究"],
    "单店层": ["酒店·华龙","酒店·花园","酒店·总府","酒店·国堰","酒店·川宾","酒店·茶山","酒店·乐山","酒店·古尔沟","酒店·锦宾","酒店·天府山庄","产发·酒店调研及会议纪要","产发·酒店摸排","产发·改造测算","项目·单店资料","产发·项目"],
    "方法层": ["KB·04_方法论","KB·11_方法论","KB·06_调研","KB·08_培训手册","产发·数智化","产发·战略与改革"],
}
CODE_NOISE = {"os","io","sys","re","json","glob","shutil","subprocess","openpyxl","docx","docx_oxml",
              "docx_oxml_ns","docx_shared","self","None","True","False","print","len","open","str","int","dict","list"}

def block(dd):
    if not dd: return "未知"
    if "旗下酒店" in dd:
        for k in HOTELS:
            if k in dd: return "酒店·" + k
        return "酒店·其他"
    if "anyi-ops-kb" in dd:
        if any(k in dd for k in HOTELS): return "项目·单店资料"
        seg = [x for x in dd.replace("/", "\\").split("\\") if x]
        for x in seg:
            if x[:2].isdigit(): return "KB·" + x
        return "KB·其他"
    if any(k in dd for k in HOTELS): return "项目·单店资料"
    seg = [x for x in dd.replace("/", "\\").split("\\") if x]
    for x in reversed(seg):
        if x and x not in ("产业发展部","D:"): return "产发·" + x
    return "产发·其他"

def layer_of(b):
    for L, bs in LAYER.items():
        if b in bs: return L
    return "其他"

def sanitize(p):
    return (p.replace(":", "").replace("\\", "__").replace(" ", "_")
             .replace("(", "").replace(")", "").replace(".", "_"))[-90:]

def analyze(graph_path):
    d = json.load(open(graph_path, encoding="utf-8"))
    nodes, links = d.get("nodes", []), d.get("links", [])
    lab = {n["id"]: n.get("label", n["id"]) for n in nodes}
    ft = {n["id"]: n.get("file_type") for n in nodes}
    # 分图 → 原目录
    dirs = set()
    for f in ("status.json", "resume_status.json", "office_status.json", "office_retry2.json"):
        p = os.path.join(WORK, f)
        if os.path.exists(p):
            for x in json.load(open(p, encoding="utf-8")):
                if x.get("dir"): dirs.add(x["dir"])
    name2dir = {sanitize(x): x for x in dirs}
    tag2dir = {}
    # 优先：按合并时的输入清单序号映射标签（与分图集合后续增减解耦）
    for f in ("merge_inputs_A.json", "merge_inputs_B.json"):
        mp = os.path.join(WORK, "merged4", f)
        if not os.path.exists(mp):
            continue
        try:
            lst = json.load(open(mp, encoding="utf-8"))
        except Exception:
            continue
        for i, gpath in enumerate(lst):
            tag = "graphify_anyi_graphs" if i == 0 else "graphify_anyi_graphs-%d" % (i + 1)
            bn = os.path.basename(os.path.dirname(gpath))
            tag2dir.setdefault(tag, name2dir.get(bn, bn))
    if tag2dir:
        for n in nodes:
            rp_ = n.get("repo")
            if rp_ and rp_ not in tag2dir:
                tag2dir[rp_] = "未知"
    for g in glob.glob(os.path.join(WORK, "graphs", "*", "graph.json")) + \
             glob.glob(os.path.join(WORK, "graphs_office", "*", "graph.json")):
        bn = os.path.basename(os.path.dirname(g))
        try:
            sub = json.load(open(g, encoding="utf-8"))
        except Exception:
            continue
        ids = [n["id"] for n in sub.get("nodes", [])]
        if not ids: continue
        for n in nodes:
            if "::" in n["id"] and n["id"].endswith("::" + ids[0]):
                tag = n.get("repo") or n["id"].split("::")[0]
                tag2dir.setdefault(tag, name2dir.get(bn, bn))
                break
    nblk = {}; cnt = collections.Counter()
    nblocks = {}
    for n in nodes:
        repos = n.get("repos") or [n.get("repo")]
        bl = set()
        for rp_ in repos:
            if rp_:
                bl.add(layer_of(block(tag2dir.get(rp_, ""))))
        bl = bl or {"未知"}
        nblocks[n["id"]] = bl
        for L in bl:
            cnt[L] += 1
        nblk[n["id"]] = sorted(bl)[0]
    ents = collections.defaultdict(set)
    for n in nodes:
        nm = str(lab.get(n["id"], ""))
        if nm and len(nm) > 1 and nm not in CODE_NOISE:
            for L in nblocks.get(n["id"], {"?"}):
                ents[nm].add(L)
    pairs = [("方法层","集团层"),("行业层","集团层"),("行业层","方法层"),
             ("行业层","单店层"),("集团层","单店层"),("方法层","单店层")]
    V1 = {"方法层×集团层":49,"行业层×集团层":124,"行业层×方法层":49,
          "行业层×单店层":32,"集团层×单店层":89,"方法层×单店层":68}
    V0 = {"方法层×集团层":64,"行业层×集团层":52,"行业层×方法层":43,
          "行业层×单店层":23,"集团层×单店层":12,"方法层×单店层":7}
    ip = {}
    for a, b in pairs:
        k = "%s×%s" % (a, b)
        ip[k] = len({x for x, v in ents.items() if a in v and b in v})
    uniq = {}
    for L in LAYER:
        tot = sum(1 for v in ents.values() if L in v)
        only = sum(1 for v in ents.values() if v == {L})
        uniq[L] = round(100.0*only/max(1,tot), 1)
    deg = collections.Counter()
    for l in links:
        deg[l["source"]] += 1; deg[l["target"]] += 1
    hubs = [(nid, k) for nid, k in deg.most_common() if ft.get(nid) != "code" and str(lab.get(nid,"")) not in CODE_NOISE]
    rel = collections.Counter(l.get("relation") for l in links)
    named = {n.get("community_name") for n in nodes if n.get("community_name") and not str(n.get("community_name")).startswith("Community ")}
    aliased = sum(1 for n in nodes if n.get("aliases_count", 1) > 1)
    return {"d": d, "nodes": nodes, "links": links, "lab": lab, "cnt": cnt, "ip": ip,
            "uniq": uniq, "hubs": hubs[:40], "rel": rel, "named": named,
            "V0": V0, "V1": V1, "aliased": aliased, "nblk": nblk, "ents": ents}

if __name__ == "__main__":
    gp = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MD, "graphify-out", "graph.json")
    A = analyze(gp)
    d = A["d"]
    print("节点 %d ｜ 边 %d ｜ 已命名社区 %d ｜ 含别名合并节点 %d" %
          (len(A["nodes"]), len(A["links"]), len(A["named"]), A["aliased"]))
    print("\n=== 层间共享实体：三层口径对照 ===")
    for k in A["ip"]:
        print("   %-16s md/txt/pdf=%3d  含Office=%3d  归一后=%3d" % (k, A["V0"][k], A["V1"][k], A["ip"][k]))
    print("\n=== 独占率 ===")
    for L, v in A["uniq"].items():
        print("   %-6s %s%%" % (L, v))
    print("\n=== 枢纽 TOP 20 ===")
    for nid, k in A["hubs"][:20]:
        print("   %3d  %s" % (k, str(A["lab"].get(nid, ""))[:50]))
    json.dump({"ip": A["ip"], "uniq": A["uniq"], "counts": dict(A["cnt"]),
               "hubs": [[A["lab"].get(n), k] for n, k in A["hubs"]],
               "relations": dict(A["rel"]), "nodes": len(A["nodes"]),
               "links": len(A["links"]), "communities": len(A["named"]),
               "aliased": A["aliased"], "V0": A["V0"], "V1": A["V1"]},
              open(os.path.join(MD, "analysis_v21.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\n已写 analysis_v21.json")
