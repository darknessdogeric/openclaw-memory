# -*- coding: utf-8 -*-
"""gen_arch_index.py —— 生成酒店知识体系的导航层（架构索引）

2026-12-19 · Eric「你应该做类似的架构管理而不是平行管理」
目的：让四层架构**立刻可用可查**（检索时先定位层与实体，再去真实位置），
      而不依赖物理搬迁（1,302 件搬迁需专门窗口，见总表第四节）。

产出（真实路径 Hotel-Industry-KB/ 下）：
  00_酒店知识体系导航.md        ← 根索引：四层总览 ＋ 怎么用
  A_行业通用层/00_索引.md
  B_集团层/00_索引.md
  C_单店层/00_索引.md
  D_业务产品线层/00_索引.md
"""
import io
import os
import sys
import time
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\B166ER-openclaw\workspace"
HK = os.path.join(ROOT, "Hotel-Industry-KB")
sys.path.insert(0, os.path.join(ROOT, "toolbox"))
import kb_taxonomy as TX  # noqa: E402

TIER_CN = {
    "industry": ("A_行业通用层", "行业通用层",
                 "跨集团、跨单店：回答「这个行业由谁构成、怎么算、别人怎么看」"),
    "group": ("B_集团层", "集团层",
              "各酒店集团平级：回答「这一家的制度、战略、经营、资产盘子」"),
    "store": ("C_单店层", "单店层",
              "每店一册，以「店」为知识单元：回答「这一家店的改造、经营、资产、客群」"),
    "product": ("D_业务产品线层", "业务产品线层",
                "跨单店的项目与业务：回答「这类事怎么做」"),
}
ORDER = ["industry", "group", "store", "product"]


def count(rel):
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    if os.path.isfile(p):
        return 1
    if not os.path.isdir(p):
        return 0
    n = 0
    for b, ds, fs in os.walk(p):
        ds[:] = [d for d in ds if d not in (".git", "graphify-out", "node_modules", "__pycache__")]
        n += len(fs)
    return n


def main():
    reg = TX.build_registry()
    ents = defaultdict(lambda: defaultdict(list))
    for src, v in reg.items():
        ents[v["tier"]][v["entity"]].append((src, v))

    # ── 根索引 ──
    L = []
    A = L.append
    A("---")
    A("title: 酒店知识体系 · 导航索引（架构管理层）")
    A("date: 2026-12-19")
    A("author: B166ER")
    A("truth_source: toolbox/kb_taxonomy.py（归属登记唯一真源｜断言 C101 守护）")
    A("status: 生效（物理归集分批执行中 B1–B4，本索引先让架构可用）")
    A("---")
    A("")
    A("# 酒店知识体系 · 导航索引")
    A("")
    A("> **用法**：先在本页定位**层与实体**，再去该层的真实位置取件 —— **不要凭目录名猜归属**。")
    A("> 归属登记的机器可读版：`toolbox/kb_taxonomy.py`；守门断言：**C101**。")
    A("")
    A("---")
    A("")
    A("## 一、四层结构（层级轴 A/B/C/D，与本库专题编号轴 `00-/20-/30-/40-` 正交）")
    A("")
    A("```")
    A("A_行业通用层  跨集团跨单店：地图坐标系｜方法论与信源｜行业基准｜外部研判(只读)｜案例库｜市场细分｜专题")
    A("     ↓ 行业视角向下覆盖")
    A("B_集团层      各酒店集团平级：安逸酒店集团 ‖ 中旅酒店")
    A("     ↓ 集团视角向下覆盖")
    A("C_单店层      每店一册，以「店」为知识单元")
    A("     ↓ 跨店适用的方法上提行业层")
    A("D_业务产品线层 跨单店的项目与业务")
    A("```")
    A("")
    tot_src = sum(len(v) for v in ents.values())
    tot_files = sum(count(k) for k in reg)
    A("**规模**：%d 个来源目录 / %d 件，已全部归属（%s）" % (
        tot_src, tot_files,
        " ｜ ".join("%s %d" % (TIER_CN[t][1], len(ents[t])) for t in ORDER)))
    A("")
    A("---")
    A("")
    A("## 二、逐层导航")
    A("")
    for t in ORDER:
        d, cn, desc = TIER_CN[t]
        A("### %s · %s（%d 个实体）" % (d, cn, len(ents[t])))
        A("")
        A("> %s" % desc)
        A("")
        A("| 实体 | 件数 | 真实位置 | 归属依据 |")
        A("|---|---:|---|---|")
        for ent in sorted(ents[t]):
            srcs = sorted(ents[t][ent])
            n = sum(count(s) for s, _ in srcs)
            note = srcs[0][1]["note"]
            A("| **%s** | %d | `%s` | %s |" % (ent, n, srcs[0][0], note[:44]))
            if len(srcs) > 1:
                for s, _ in srcs[1:]:
                    A("| 〃 | %d | `%s` | 同实体多来源目录 |" % (count(s), s))
        A("")
        A("→ 详见 [`%s/00_索引.md`](./%s/00_索引.md)" % (d, d))
        A("")

    A("---")
    A("")
    A("## 三、三条跨层纪律（不可破）")
    A("")
    A("1. **单店知识只归单店层**；跨店适用的方法论归行业层，**不复制到每个单店**（跨层只链接不复制）")
    A("2. **集团层与单店层不互抄**：集团制度在集团层，单店经营数据在单店层")
    A("3. **行业层不出现任何一家集团的内部口径**（外部原文除外，且标只读）")
    A("")
    A("---")
    A("")
    A("## 四、现状与下一步")
    A("")
    A("| 项 | 状态 |")
    A("|---|---|")
    A("| 归属登记（%d 个目录） | ✅ 已完成 · 真源 `toolbox/kb_taxonomy.py` |" % tot_src)
    A("| 架构守护（断言 C101） | ✅ 四条不变量：tier 合法／实体不重名／目标同族／02_项目 无未登记目录 |")
    A("| 注册表角色升级 | ✅ `Hotel-Industry-KB` → 酒店知识体系根 |")
    A("| 四层骨架 ＋ 本导航层 | ✅ 已建 |")
    A("| 物理归集（%d 件） | ⏳ 分批 B1–B4：单店 → 集团 → 业务线 → 行业层 |" % tot_files)
    A("")
    A("**为什么分批**：本仓库 `.git` 约 **5.9 GB / 16,122 跟踪文件**，一次搬迁 1,000+ 件会产生巨量 rename 记录，"
      "且全库 grep 已实测需分钟级 —— **影响面评估与搬迁本身都需要专门窗口与专用工具**，不宜顺手做。")
    A("")
    A("*生成：" + time.strftime("%Y-%m-%d %H:%M:%S") + "｜真源：`toolbox/kb_taxonomy.py`｜守门：断言 C101*")
    out = os.path.join(HK, "00_酒店知识体系导航.md")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("已写:", out, "%.1f KB" % (os.path.getsize(out) / 1024.0))

    # ── 各层索引 ──
    for t in ORDER:
        d, cn, desc = TIER_CN[t]
        p = os.path.join(HK, d)
        os.makedirs(p, exist_ok=True)
        M = []
        B = M.append
        B("---")
        B("title: " + d + " · 索引")
        B("date: 2026-12-19")
        B("author: B166ER")
        B("truth_source: toolbox/kb_taxonomy.py")
        B("---")
        B("")
        B("# " + d)
        B("")
        B("> %s" % desc)
        B("")
        B("| 实体 | 件数 | 真实位置 | 归属依据 |")
        B("|---|---:|---|---|")
        for ent in sorted(ents[t]):
            srcs = sorted(ents[t][ent])
            n = sum(count(s) for s, _ in srcs)
            B("| **%s** | %d | `%s` | %s |" % (ent, n, srcs[0][0], srcs[0][1]["note"][:60]))
            for s, _ in srcs[1:]:
                B("| 〃 | %d | `%s` | 同实体多来源目录 |" % (count(s), s))
        B("")
        B("← 返回 [酒店知识体系导航](../00_酒店知识体系导航.md)")
        fp = os.path.join(p, "00_索引.md")
        open(fp, "w", encoding="utf-8", newline="\n").write("\n".join(M))
        print("已写:", os.path.relpath(fp, HK), "%.1f KB" % (os.path.getsize(fp) / 1024.0))


if __name__ == "__main__":
    main()
