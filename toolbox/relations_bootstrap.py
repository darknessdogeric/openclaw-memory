# -*- coding: utf-8 -*-
"""relations_bootstrap.py —— 建立第一类关系型资产（玩家图谱关系表）并接入体系

2026-12-19 · Eric「你决定，因为我要的是你的效率」
背景：评估判定全文建图性价比低（$7.44 + 每次 30–90 分钟 + 93% 边是共现 + 实际不用），
      图谱应收窄为「关系型资产库」—— 只对**关系本身是知识**的对象建图。

第一类关系型资产 = **玩家图谱**（集团 ↔ 所有制 ↔ 业态 ↔ 规模 ↔ 区域 ↔ 品牌）
做法：从 Hotel-Industry-KB/03-05 三份玩家图谱**抽取**成**结构化关系表**（一行一玩家）
      —— 同一行的多个字段被抽取后会形成「同行共现边」，那才是真正的关系边
      （散文全文抽取只有 6.7% 跨文件边，结构化关系表则是天然的关系型语料）。
缺失字段**留空**（不编造）。
"""
import io
import os
import sys
import re
import json
import time

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\B166ER-openclaw\workspace"
HK = os.path.join(ROOT, "Hotel-Industry-KB")
OUTDIR = os.path.join(ROOT, "relations", "玩家图谱")
os.makedirs(OUTDIR, exist_ok=True)

# 玩家名白名单：含这些词才是「玩家实体」，其余是属性小节/非实体标题
PLAYER_KW = ("集团", "酒店", "旅业", "国际", "Club", "Hotel", "Resort", "公寓", "民宿", "度假")

# (文件, 所有制, 标题层级) —— 层级决定「什么算玩家」：
#   03/04：玩家在 ### 级且标题带数字编号（`1.1 中国旅游集团`）；### 级里也有属性小节 → 再用名称白名单滤
#   05：玩家在 ## 级（`## 一、万豪国际`），### 级全是属性小节（基本信息/品牌矩阵…）→ 只取 ## 级
SOURCES = [
    ("03-国资酒店玩家图谱.md", "国资", 3),
    ("04-民营酒管玩家图谱.md", "民营", 3),
    ("05-外资酒管玩家图谱.md", "外资", 2),
]
# 05 里"其他国际品牌/总体模式/启示/变化/意义"不是玩家
SKIP_TITLES = ("其他国际品牌", "总体模式", "启示", "可能变化", "意义", "核心要点", "小结",
              # 属性小节（05 的 ### 级）与类别/非实体标题
              "基本信息", "品牌矩阵", "中国市场布局", "商业模式", "核心护城河", "在华挑战",
              "在华重点", "在华策略", "在华特点", "AnYi 对标", "其他",
              "民宿连锁", "服务式公寓", "差异矩阵", "营地", "长住", "集装箱")
FIELD_PAT = re.compile(r"^-\s*\*{0,2}([^:：*]{2,14})\*{0,2}\s*[:：]\s*(.+?)\s*$")
SCALE_KEYS = ("酒店总数", "资产规模", "客房数", "家酒店", "规模", "开业", "客房")
HEAD_KEYS = ("总部", "区域", "布局")
BRAND_KEYS = ("品牌", "核心品牌", "代表品牌")
ASSET_KEYS = ("资产", "重资产", "轻资产", "物业")


def clean(name):
    n = name.strip()
    n = re.sub(r"^[一二三四五六七八九十]+[、.]\s*", "", n)   # 去中文序号前缀
    n = re.sub(r"^\d+(\.\d+)*[\.、]?\s*", "", n)     # 去数字编号前缀（`1 中国旅游集团` / `1.1 名称` 两种形态）
    n = n.strip(" #`\t")                                  # 只去首尾的 # 与 ``` 残留（保留中间空格）
    n = re.sub(r"[（(].*?[)）]", "", n)          # 去括号注释
    n = re.sub(r"[⭐★]+.*$", "", n)               # 去星级
    n = n.split("/")[0].split("（")[0].strip()
    n = re.sub(r"\s+", " ", n)
    return n


def extract(fname, own, level):
    """从被压平（多个标题挤在一行）的玩家图谱文件里抽玩家。

    ★ 2026-12-19 实测：03/04/05 的行不是「标题独占一行」，而是
      `--- ## 一、央企级国资酒店（中国旅游集团 / 中化 / 五矿 等） ### 1.1 中国旅游集团（CTG, HK: 0308） **基本信息**`
      这样一行 → **行首正则匹配不到任何标题**（第一次抽取得到 0 个玩家）。
      正确做法：按 `#{2,3}` 在全文上切分，再逐块判定是不是玩家。
    """
    p = os.path.join(HK, fname)
    if not os.path.exists(p):
        return []
    text = open(p, encoding="utf-8", errors="replace").read()
    split_rx = r"(?=###\s)" if level == 3 else r"(?=##(?!#)\s)"
    chunks = re.split(split_rx, text)
    out = []
    for i in range(1, len(chunks)):
        blk = chunks[i]
        head_line = blk.split("\n")[0]
        # ★ lookahead 切分不消耗字符 → 块首仍带 `### ` / `## ` 标记，必须先剥掉
        head_line = re.sub(r"^#{2,3}\s*", "", head_line)
        head_line = re.split(r"\s+(?:-{3,}|\*\*)", head_line)[0].strip()
        nm = clean(head_line)
        if not nm or len(nm) < 2:
            continue
        if any(s in nm for s in SKIP_TITLES):
            continue
        if level == 3:
            # 03/04：玩家必须带数字编号（`1.1 中国旅游集团`），分类标题（`一、央企级国资酒店`）跳过
            if not re.match(r"^\d", head_line):
                continue
            # ★ 白名单滤属性小节与政策小节（基本信息/品牌矩阵/关键政策时间线…）
            if not any(kw in nm for kw in PLAYER_KW):
                continue
        cur = {"name": nm, "own": own, "src": fname, "head": "", "scale": "",
               "brand": "", "asset": "", "listing": ""}
        out.append(cur)
        for l in blk.split("\n")[1:]:
            fm = FIELD_PAT.match(l.strip())
            if not fm:
                continue
            k, v = fm.group(1).strip(), re.sub(r"\*\*", "", fm.group(2).strip())
            if any(s in k for s in HEAD_KEYS) and not cur["head"]:
                cur["head"] = v[:40]
            elif any(s in k for s in SCALE_KEYS) and not cur["scale"]:
                cur["scale"] = v[:40]
            elif any(s in k for s in BRAND_KEYS) and not cur["brand"]:
                cur["brand"] = v[:40]
            elif any(s in k for s in ASSET_KEYS) and not cur["asset"]:
                cur["asset"] = v[:40]
            elif ("上市" in k or "代码" in k or "证券" in k) and not cur["listing"]:
                cur["listing"] = v[:40]
    return out


def main():
    rows = []
    for f, own, lv in SOURCES:
        got = extract(f, own, lv)
        print("%-34s 抽到 %2d 个候选" % (f, len(got)))
        rows.extend(got)
    # 去重（同名）
    seen = set()
    uniq = []
    for r in rows:
        if r["name"] in seen or len(r["name"]) < 3:
            continue
        seen.add(r["name"])
        uniq.append(r)
    print("去重后 %d 个玩家" % len(uniq))

    L = []
    A = L.append
    A("---")
    A("title: 玩家图谱 · 关系表（第一类关系型资产）")
    A("date: 2026-12-19")
    A("author: B166ER")
    A("tier: relations")
    A("asset_class: 玩家图谱（集团 × 所有制 × 业态 × 规模 × 区域 × 品牌）")
    A("truth_source: Hotel-Industry-KB/03-05（抽取生成，字段缺失留空不编造）")
    A("status: v1.0")
    A("---")
    A("")
    A("# 玩家图谱 · 关系表 v1.0")
    A("")
    A("> **这是关系型资产，不是散文**：同一行里的多个字段会被语义抽取连成「同行共现边」——"
      "那才是玩家之间的**真实关系**（同所有制、同业态、同区域、同规模档）。")
    A("> 对照：全文散文的抽取里**跨文件边只占 6.7%**，而结构化关系表的边天然是关系型的。")
    A("> **字段缺失一律留空**（不编造）；本表由 `toolbox/relations_bootstrap.py` 从 `03/04/05` 抽取生成。")
    A("")
    A("## 一、关系表")
    A("")
    A("| 玩家 | 所有制 | 总部/区域 | 规模 | 资产模式 | 代表品牌 | 上市/代码 | 来源 |")
    A("|---|---|---|---|---|---|---|---|")
    for r in sorted(uniq, key=lambda x: (x["own"], x["name"])):
        A("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            r["name"], r["own"], r["head"], r["scale"], r["asset"], r["brand"],
            r["listing"], r["src"].replace(".md", "")))
    A("")
    A("## 二、关系维度（这张表承载哪几种关系）")
    A("")
    A("| 关系 | 两端 | 语义 | 用途 |")
    A("|---|---|---|---|")
    A("| 同所有制 | 玩家 ↔ 玩家 | 同属央企／省市国资／民营／外资 | **对标池**：谁是可比对象 |")
    A("| 同业态 | 玩家 ↔ 玩家 | 重资产持有 vs 轻资产输出 | **模式选择**：我该走哪条路 |")
    A("| 同区域 | 玩家 ↔ 玩家 | 同一地理市场的竞争与借鉴 | **区域打法** |")
    A("| 规模可比 | 玩家 ↔ 玩家 | 同量级酒店数 | **对标强度** |")
    A("| 玩家 ↔ 品牌 | 集团 ↔ 子品牌 | 品牌矩阵归属 | **品牌组合与授权** |")
    A("| 玩家 ↔ 安逸 | 玩家 ↔ 安逸集团 | 对标/借鉴/差异 | **AnYi 定位与差距** |")
    A("")
    A("## 三、维护规则")
    A("")
    A("1. **只加关系，不加散文** —— 本表每行是一个玩家的关系位；解释性内容留在 `03/04/05` 原文")
    A("2. **字段缺失留空** —— 不编造规模、区域、上市代码；宁可空着等人补")
    A("3. **来源必须可回查** —— 每行标注来源文件")
    A("4. **本表是 relations 级载体** —— 触发 2 小时入库 SLA（断言 C91 守这一类）")
    A("")
    A("*生成：" + time.strftime("%Y-%m-%d %H:%M:%S") + "｜抽取自 Hotel-Industry-KB/03-05｜守门：断言 C91/C102*")

    out = os.path.join(OUTDIR, "玩家图谱_关系表_v1.0.md")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    print("已写:", out, "%.1f KB ｜ %d 行玩家" % (os.path.getsize(out) / 1024.0, len(uniq)))

    # 机器可读版
    js = {"asset": "玩家图谱", "tier": "relations", "as_of": time.strftime("%Y-%m-%d %H:%M:%S"),
          "players": uniq}
    jp = os.path.join(OUTDIR, "玩家图谱_关系表_v1.0.json")
    json.dump(js, open(jp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("已写:", jp)


if __name__ == "__main__":
    main()
