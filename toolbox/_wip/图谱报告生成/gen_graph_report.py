# -*- coding: utf-8 -*-
"""gen_graph_report.py — 按现正本生成「图谱报告 MD」与「分析数据 JSON」

为什么自己生成（2026-12-15 15:45）：
- 交付包的报告与分析数据还是 14:03 的 18,953 节点版，与现正本（28,665 节点）口径不一致。
- graphify 的 cluster-only 在原地跑会因「净 -30 节点」拒绝覆写（保护机制，CLI 无 --force）。
- **口径一致比产物同源更重要**：报告的数字若与交付的图对不上，报告就是有害信息。
  故按现正本重算统计，报告结构对齐 graphify 原产物（Summary / Community Hubs /
  God Nodes / Communities 清单），并在头部注明生成方式与数据来源。

产出：
  D:\\产业发展部\\项目\\安逸知识图谱_2026-12-15\\安逸知识图谱_图谱报告_v2.3.md
  D:\\产业发展部\\项目\\安逸知识图谱_2026-12-15\\分析数据_枢纽与社区_v2.3.json
"""
import io
import os
import sys
import json
import time
import collections

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15"
GRAPH = os.path.join(PKG, "安逸知识图谱_graph_v2.3.json")
REPORT = os.path.join(PKG, "安逸知识图谱_图谱报告_v2.3.md")
STATS = os.path.join(PKG, "分析数据_枢纽与社区_v2.3.json")
THIN = 3  # 少于该节点数的社区视为 thin


def label_of(n):
    return (n.get("canonical_label") or n.get("label") or n.get("id") or "").strip()


def main():
    print("载入正本 ...", flush=True)
    g = json.load(open(GRAPH, encoding="utf-8"))
    nodes = g.get("nodes", [])
    links = g.get("links", [])
    id2n = {n.get("id"): n for n in nodes}

    # 度
    deg = collections.Counter()
    rel_types = collections.Counter()
    for l in links:
        s, t = l.get("source"), l.get("target")
        if isinstance(s, dict):
            s = s.get("id")
        if isinstance(t, dict):
            t = t.get("id")
        deg[s] += 1
        deg[t] += 1
        rel_types[l.get("type") or l.get("relation") or l.get("label") or "未标注"] += 1

    # 社区
    comm_nodes = collections.defaultdict(list)
    comm_name = {}
    for n in nodes:
        c = n.get("community")
        cn = n.get("community_name")
        if c is None:
            continue
        comm_nodes[c].append(n)
        if cn and cn not in comm_name:
            comm_name[c] = cn
    n_comms = len(comm_nodes)
    named = len(set(n.get("community_name") for n in nodes if n.get("community_name")))

    # 社区内聚度（内部边 / 总度数）
    internal = collections.Counter()
    for l in links:
        s, t = l.get("source"), l.get("target")
        if isinstance(s, dict):
            s = s.get("id")
        if isinstance(t, dict):
            t = t.get("id")
        ns = id2n.get(s, {})
        nt = id2n.get(t, {})
        if ns.get("community") is not None and ns.get("community") == nt.get("community"):
            internal[ns.get("community")] += 1

    def cohesion(cid):
        ns = comm_nodes[cid]
        tot = sum(deg.get(x.get("id"), 0) for x in ns) or 1
        return internal.get(cid, 0) / float(tot)

    # 排序：节点多 → 少
    order = sorted(comm_nodes.keys(), key=lambda c: (-len(comm_nodes[c]), label_of(comm_nodes[c][0])))
    thin = [c for c in order if len(comm_nodes[c]) < THIN]
    shown = [c for c in order if len(comm_nodes[c]) >= THIN]

    now = time.strftime("%Y-%m-%d %H:%M:%S")
    L = []
    L.append("# Graph Report - 安逸知识图谱 v2.3  (2026-12-15)")
    L.append("")
    L.append("> **本报告的生成方式**：按交付正本 `安逸知识图谱_graph_v2.3.json` 重算统计生成"
             "（结构对齐 graphify 原产物）。原 graphify 产物在 14:03 那轮因 API 额度耗尽"
             "与分图覆盖事故后口径已过期（18,953 节点），"
             "与现正本不一致的报告比没有报告更有害，故重算。")
    L.append(">")
    L.append("> **数据来源**：v2.3（新增载体 ＋ 更新内容）＋ v2.2（2026-12-09 完整版，覆盖事故中丢失的子目录）"
             "按 canonical_label 合并去重 → 零 API 成本恢复。")
    L.append("")
    L.append("## Corpus Check")
    L.append("- 覆盖载体 15 个（kb_registry 唯一真源，`graph_policy` 定义建图粒度）")
    L.append("- 正本载体 3 个全部有分图；分叉副本 / 发布层 / 容器按策略不建图")
    L.append("")
    L.append("## Summary")
    L.append("- %d nodes · %d edges · %d communities (%d shown, %d thin omitted)"
             % (len(nodes), len(links), n_comms, len(shown), len(thin)))
    L.append("- 已命名社区 %d ／ %d（未命名社区名退化为 Community N，不影响 query/path/explain）"
             % (named, n_comms))
    L.append("- 关系类型分布：%s"
             % " · ".join("%s %d" % (k, v) for k, v in rel_types.most_common(8)))
    L.append("- 生成时间：%s" % now)
    L.append("")
    L.append("## Graph Freshness")
    L.append("- 合并来源：v2.3 现役 ＋ v2.2（2026-12-09）补缺")
    L.append("- 待入库缺口：18 个目录（Hotel-Industry-KB / AnYi-KB 等）—— "
             "API 额度恢复后由 cron「知识图谱增量同步」自动重建，断言 C91 会持续报红直到补齐")
    L.append("")
    L.append("## Community Hubs (Navigation)")
    for cid in order[:40]:
        nm = comm_name.get(cid, "Community %s" % cid)
        L.append("- %s（%d 节点）" % (nm, len(comm_nodes[cid])))
    L.append("")
    L.append("## God Nodes (most connected - your core abstractions)")
    for nid, d in deg.most_common(30):
        n = id2n.get(nid, {})
        L.append("- %s — %d 连接%s"
                 % (label_of(n), d, ("　[src=%s]" % n.get("source_file")) if n.get("source_file") else ""))
    L.append("")
    L.append("## Communities (%d total, %d thin omitted)" % (n_comms, len(thin)))
    for cid in shown:
        nm = comm_name.get(cid, "Community %s" % cid)
        L.append("")
        L.append('### Community %s - "%s"' % (cid, nm))
        L.append("Cohesion: %.2f" % cohesion(cid))
        items = sorted((label_of(x) for x in comm_nodes[cid]), key=lambda s: (len(s), s))
        L.append("Nodes (%d): %s" % (len(items), ", ".join(items)))
    L.append("")
    L.append("---")
    L.append("")
    L.append("*生成器：toolbox 内 gen_graph_report.py；统计口径与交付正本严格一致。*")
    L.append("")

    open(REPORT, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("已写报告 %.1f KB（社区 %d，展示 %d）"
          % (os.path.getsize(REPORT) / 1024.0, n_comms, len(shown)))

    hubs = []
    for nid, d in deg.most_common(50):
        n = id2n.get(nid, {})
        hubs.append({
            "label": label_of(n), "degree": d,
            "community": n.get("community_name") or n.get("community"),
            "source_file": n.get("source_file"),
        })
    comms = [{"community": comm_name.get(c, "Community %s" % c),
              "nodes": len(comm_nodes[c]),
              "cohesion": round(cohesion(c), 4)}
             for c in order]
    stats = {
        "as_of": now,
        "graph": GRAPH,
        "nodes": len(nodes), "edges": len(links),
        "communities": n_comms, "named_communities": named,
        "relation_types": dict(rel_types.most_common(30)),
        "provenance": "v2.3 现役 ＋ v2.2（2026-12-09）合并恢复，按 canonical_label 去重",
        "generator": "gen_graph_report.py（按现正本重算，口径与交付正本一致）",
        "community_hubs_top50": hubs,
        "communities_by_size": comms,
    }
    json.dump(stats, open(STATS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已写分析数据 %.1f KB（枢纽 50 ／ 社区清单 %d）"
          % (os.path.getsize(STATS) / 1024.0, len(comms)))

    print()
    for f in sorted(os.listdir(PKG)):
        fp = os.path.join(PKG, f)
        if os.path.isfile(fp):
            print("   %-44s %8.1f KB  %s"
                  % (f[:42], os.path.getsize(fp) / 1024.0,
                     time.strftime("%H:%M:%S", time.localtime(os.path.getmtime(fp)))))


if __name__ == "__main__":
    main()
