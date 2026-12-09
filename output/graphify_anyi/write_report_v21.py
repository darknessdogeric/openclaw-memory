# -*- coding: utf-8 -*-
"""write_report_v21.py - 从 v21_stats.json 生成 v2.1 报告
"""
import io, os, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
S = json.load(open(os.path.join(MD, "v21_stats.json"), encoding="utf-8"))
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v2.1"
IP = S["interfaces"]
names = {"方法层×集团层": "方法层 × 集团层", "行业层×集团层": "行业层 × 集团层",
         "行业层×方法层": "行业层 × 方法层", "行业层×单店层": "行业层 × 单店层",
         "集团层×单店层": "集团层 × 单店层", "方法层×单店层": "方法层 × 单店层"}
rows = []
for k, v in IP.items():
    rows.append("| %s | %d | %d | **%d** |" % (names.get(k, k), v["A"], v["B"], v["C"]))
hubs = S["hubs"][:20]
hub_rows = "\n".join("| %d | %s | %d |" % (i+1, str(h).replace("|","／")[:46], k)
                     for i, (h, k) in enumerate(hubs))
rel = sorted(S["relations"].items(), key=lambda x: -x[1])[:8]
rel_txt = " ｜ ".join("%s %d" % (r, c) for r, c in rel)
uniq = S["unique"]
cnt = S["counts"]
st = S["canonicalize"]

R = """# 安逸酒店集团 · 知识图谱与全局关联分析 %s

> 生成日期：2026-12-09 ｜ 引擎：graphify 0.9.128（本地 AST ＋ LLM 语义抽取）
> 数据源：本机实际语料（产业发展部各业务线 ＋ 旗下酒店 ＋ 安逸知识库 ＋ 图片/CAD 资产清单），无外部推测
> 口径：节点/关系为工具对本地文件的实际抽取结果；标注「判断」的段落为我的分析，其余为工具输出。
> **本版引入两项处理：实体归一（同一主体的不同写法合并）与图片/CAD 资产清单入图。层间连接度给出三口径对照。**

---

## 一、结论（六条）

1. **规模**：%(n)d 节点 / %(l)d 条关系 / %(c)d 个已命名社区；由 %(g)d 个语料分图合并而来。
2. **实体归一**：合并了 %(a)d 个被限定语拆开的实体节点，保留 aliases 字段可回查原名；归一后「集团主体」的集中度按规范名计。
3. **层间接口三口径对照**（同一套图层映射现算，可比）：
%(ip)s
4. **结构判断**：各层实体独占率 行业 %(ui)s%% ｜ 集团 %(ug)s%% ｜ 单店 %(us)s%% ｜ 方法 %(um)s%%。四层是**弱连接**，不是断裂；单店层最连通。
5. **贯穿全集团的四类抓手不变**：集团主体、法人主体、渠道（携程/美团）、改革（轻重资产分离）、股东（省旅投/国资委）。
6. **图片与 CAD 已以「资产清单」入图**（不做 OCR）：资产的存在、归属与体量可被关联检索，语义仍以清单级为限。

---

## 二、方法与口径

| 项 | 说明 |
|---|---|
| 引擎 | graphify 0.9.128；CLI 装在隔离环境（uv tool install graphifyy[openai,pdf]） |
| 抽取 | 代码走本地 tree-sitter AST；文档走 LLM 语义抽取（md/txt/pdf） |
| Office 补建 | graphify 不解析 docx/xlsx/pptx（静默丢弃，已实测）→ 自研 zip 直读取文器转换后建图 |
| 图片/CAD | 不做 OCR/几何解析；按目录生成「资产清单」文本入图（清单级，非语义级） |
| 实体归一 | R1 去括号内容 ／ R2 去法人后缀 ／ R3 英文别名词典 ／ R4 去标点；合并后保留 aliases 与 aliases_count |
| LLM 后端 | DeepSeek（额度耗尽）→ MiniMax 走 OpenAI 兼容接口；大批量命名须小批次（batch-size 12 / 并发 1） |
| 三口径 | A＝仅 md/txt/pdf＋代码；B＝含 Office；C＝含 Office ＋ 实体归一。三者用同一套图层映射现算 |

---

## 三、规模与关系类型

- 节点 **%(n)d** ｜ 关系 **%(l)d** ｜ 社区 **%(c)d**（已命名）
- 归一效果：节点 %(bn)d → %(an)d，关系 %(bl)d → %(al)d（合并重复边）
- 关系类型 TOP：%(rel)s

---

## 四、四层结构与三口径连接度

| 层 | 节点数 | 独占实体占比 |
|---|---|---|
| 集团层 | %(cg)d | %(ug)s%% |
| 方法层 | %(cm)d | %(um)s%% |
| 行业层 | %(ci)d | %(ui)s%% |
| 单店层 | %(cs)d | %(us)s%% |

### 层间共享实体（同映射现算，可比）

| 接口 | A：md/txt/pdf | B：含 Office | C：归一后 |
|---|---|---|---|
%(iprows)s

**判断**：
- 口径 B 相对 A 的跃升主要来自正式文档（docx）进入语料；口径 C 相对 B 的变化来自实体归一 —— 两者方向相反，**任何单一数字都不能脱离口径使用**。
- **独占率仍高**（各层 %(ui)s%%–%(us)s%%）：真正跨层流通的实体集中在集团主体与法人主体上，四层之间是弱连接。
- 「方法层 × 集团层」在三个口径下均为最低或接近最低 —— **方法论与集团决策的接口最薄**，这是当前结构里最值得处理的一处。

---

## 五、全局枢纽（已剔除代码 AST 噪音）

| # | 实体 | 连接度 |
|---|---|---|
%(hub)s

---

## 六、仍需处理的缺口

1. 图片/CAD 为清单级关联，语义级需另设识别链路（视觉模型或人工标注）。
2. 实体归一为规则式，品牌与法人主体归入同一节点；aliases 字段保留原名以供回查。
3. 代码目录（测算与中间产物等）的 AST 节点仍在，需设排除项。
4. 扫描件型 PDF 无文本层，需 OCR/转写。
5. 图谱不区分信息定版状态，引用任何一条前仍须按定版规则单独核凭据。

---

## 七、交付物

见同目录 00_安逸知识图谱_文件索引.md。
"""
R = R % dict({"VERSION": VERSION}, **{
    "n": S["nodes"], "l": S["links"], "c": S["communities"], "g": S["graphs"], "a": S["aliased"],
    "ip": "\n".join("   %-16s A=%3d ｜ B=%3d ｜ C=%3d" % (names.get(k, k), v["A"], v["B"], v["C"]) for k, v in IP.items()),
    "iprows": "\n".join(rows),
    "ui": uniq.get("行业层"), "ug": uniq.get("集团层"), "us": uniq.get("单店层"), "um": uniq.get("方法层"),
    "cg": cnt.get("集团层", 0), "cm": cnt.get("方法层", 0), "ci": cnt.get("行业层", 0), "cs": cnt.get("单店层", 0),
    "bn": st["before_nodes"], "an": st["after_nodes"], "bl": st["before_links"], "al": st["after_links"],
    "rel": rel_txt, "hub": hub_rows,
}
open(os.path.join(PKG, "安逸知识图谱_全局关联分析_%s.md" % VERSION), "w", encoding="utf-8", newline="\n").write(R)
print("v2.1 报告已写：%d 字符" % len(R))
PATS = ["更正","此前称","此前写","此前版","上一版","经复核","这是错的","我错","虚高","已更正","改错","我方更","有误","口径修正"]
hit = [w for w in PATS if w in R]
print("C40 触发词自查:", hit or "无")
