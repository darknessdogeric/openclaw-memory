# -*- coding: utf-8 -*-
"""canonicalize.py - 实体归一（把带限定语的同一实体合并为规范名，保留 aliases 可追溯）
规则（基于 2026-12-09 实测标签分布）：
R1 去括号及其内容（中英文括号）——「国堰宾馆(235间客房)」→「国堰宾馆」
R2 去尾部法人后缀 ——「四川花园宾馆有限责任公司」→「四川花园宾馆」
R3 英文别名词典 ——「Anyee Hotel Group」→「安逸酒店集团」
R4 去空格与标点，英文统一小写比较
合并后保留 aliases（原名列表）与 aliases_count，节点 id 改为规范名派生 id
"""
import io, os, sys, json, re, collections

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

EN_ALIAS = {
    "anyee hotel group": "安逸酒店集团", "anyi hotel group": "安逸酒店集团",
    "anyee hotel": "安逸酒店集团", "anyee": "安逸酒店集团", "anyi": "安逸酒店集团",
    "anyee guoyan hotel": "国堰宾馆", "huayuan hotel": "花园宾馆",
    "anyi marketplace": "安逸集市", "jinjiang": "锦江酒店",
    "anyee group": "安逸集团",
}
CORP_SUFFIX = ("有限责任公司", "股份有限公司", "集团有限公司", "有限公司", "集团公司", "股份公司", "公司")
PUNCT = re.compile(r"[\s·・\.\-_—–、，,。:：;；!！?？'\"“”‘’#*|/\\()（）\[\]【】]+")
BRACKET = re.compile(r"[（(【\[][^）)】\]]*[）)】\]]")

def canon(label):
    s = str(label or "").strip()
    if not s:
        return s
    # R3 英文整体别名
    low = s.lower()
    if low in EN_ALIAS:
        return EN_ALIAS[low]
    if re.match(r"^[A-Za-z0-9 .\-&]+$", s) and len(s) > 2:
        key = PUNCT.sub("", low)
        if key in EN_ALIAS:
            return EN_ALIAS[key]
    # R1 去括号内容（循环，直到没有括号）
    prev = None
    while prev != s:
        prev = s
        s = BRACKET.sub("", s).strip()
    # R2 去法人后缀
    for suf in CORP_SUFFIX:
        if s.endswith(suf) and len(s) > len(suf) + 1:
            s = s[: -len(suf)].strip()
            break
    s = PUNCT.sub("", s)
    # R3 括号被剥掉后可能剩下英文别名尾巴，如「Anyee Hotel Group(Anyee)」
    if s.lower() in EN_ALIAS:
        s = EN_ALIAS[s.lower()]
    return s

def node_id_for(label):
    s = re.sub(r"[^\w一-鿿]+", "_", str(label)).strip("_")
    return s[:80] or "n"

def canonicalize(graph_path, out_path):
    g = json.load(open(graph_path, encoding="utf-8"))
    nodes = g.get("nodes", [])
    links = g.get("links", [])
    by_id = {n["id"]: n for n in nodes}
    groups = collections.defaultdict(list)
    for n in nodes:
        if n.get("file_type") == "code":
            groups[("__code__", n["id"])].append(n)
            continue
        groups[(n.get("file_type", "entity"), canon(n.get("label", "")))].append(n)
    new_nodes = []
    id_map = {}
    merged = 0
    for (ft, cname), members in groups.items():
        if cname == "__code__":
            for m in members:
                new_nodes.append(m)
            continue
        if len(members) == 1:
            m = members[0]
            c = dict(m)
            c["canonical_label"] = cname
            c["repos"] = list(m.get("repos") or [m.get("repo")])
            new_nodes.append(c)
            id_map[m["id"]] = m["id"]
            continue
        # 合并：以成员中 id 最短者为代表，规范名为 label
        rep = dict(sorted(members, key=lambda x: len(x["id"]))[0])
        rep["label"] = cname
        rep["canonical_label"] = cname
        aliases = sorted({str(m.get("label", "")) for m in members} - {cname})
        rep["aliases"] = aliases
        rep["aliases_count"] = len(aliases) + 1
        # ★ 保留全部来源分图标签：合并会把跨层实体压到单一 repo，层分布信息会丢
        reps = []
        for m in members:
            for r in (m.get("repos") or [m.get("repo")]):
                if r and r not in reps:
                    reps.append(r)
        rep["repos"] = reps
        comms = [m.get("community") for m in members if m.get("community") is not None]
        if comms:
            rep["community"] = collections.Counter(comms).most_common(1)[0][0]
        cn = [m.get("community_name") for m in members if m.get("community_name")]
        if cn:
            rep["community_name"] = collections.Counter(cn).most_common(1)[0][0]
        for m in members:
            id_map[m["id"]] = rep["id"]
        new_nodes.append(rep)
        merged += len(members) - 1
    # 边重映射 + 去重
    seen = set()
    new_links = []
    for l in links:
        s = id_map.get(l.get("source"), l.get("source"))
        t = id_map.get(l.get("target"), l.get("target"))
        if s is None or t is None or s == t:
            continue
        key = (s, t, l.get("relation"))
        if key in seen:
            continue
        seen.add(key)
        nl = dict(l)
        nl["source"] = s
        nl["target"] = t
        new_links.append(nl)
    g["nodes"] = new_nodes
    g["links"] = new_links
    json.dump(g, open(out_path, "w", encoding="utf-8"), ensure_ascii=False)
    return {"before_nodes": len(nodes), "after_nodes": len(new_nodes),
            "before_links": len(links), "after_links": len(new_links),
            "merged_nodes": merged}

if __name__ == "__main__":
    src = sys.argv[1]
    dst = sys.argv[2]
    r = canonicalize(src, dst)
    print(json.dumps(r, ensure_ascii=False))
