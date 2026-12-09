# -*- coding: utf-8 -*-
"""write_report.py - 从 v21_stats.json 生成知识图谱报告（版本参数化）
"""
import io, os, sys, json
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
WORK = r"D:\B166ER-openclaw\workspace\output\graphify_anyi"
MD = os.path.join(WORK, "merged4")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
VERSION = sys.argv[1] if len(sys.argv) > 1 else "v2.2"
S = json.load(open(os.path.join(MD, "v21_stats.json"), encoding="utf-8"))
IP = S["interfaces"]
NAMES = {"方法层×集团层": "方法层 × 集团层", "行业层×集团层": "行业层 × 集团层",
         "行业层×方法层": "行业层 × 方法层", "行业层×单店层": "行业层 × 单店层",
         "集团层×单店层": "集团层 × 单店层", "方法层×单店层": "方法层 × 单店层"}
ip_rows = "\n".join("| %s | %d | %d | **%d** |" % (NAMES.get(k, k), v["A"], v["B"], v["C"])
                    for k, v in IP.items())
hub_rows = "\n".join("| %d | %s | %d |" % (i+1, str(h).replace("|", "／")[:46], k)
                     for i, (h, k) in enumerate(S["hubs"][:20]))
rel_txt = " ｜ ".join("%s %d" % (r, c) for r, c in
                       sorted(S["relations"].items(), key=lambda x: -x[1])[:8])
u = S["unique"]; c = S["counts"]; st = S["canonicalize"]
L = []
A = L.append
A("# 安逸酒店集团 · 知识图谱与全局关联分析 " + VERSION)
A("")
A("> 生成日期：2026-12-09 ｜ 引擎：graphify 0.9.128（本地 AST ＋ LLM 语义抽取）")
A("> 数据源：本机实际语料（产业发展部各业务线 ＋ 旗下酒店 ＋ 安逸知识库 ＋ 图片/CAD 资产清单），无外部推测")
A("> 口径：节点/关系为工具对本地文件的实际抽取结果；标注「判断」的段落为我的分析，其余为工具输出。")
A("> 本版含三项处理：Office 文档入图（自研取文器）、实体归一（同一主体的不同写法合并）、图片/CAD 资产清单入图。")
A("> 层间连接度给出三口径对照，三者用同一套图层映射现算，可比。")
A("")
A("---")
A("")
A("## 一、结论")
A("")
A("1. **规模**：%(n)d 节点 / %(l)d 条关系 / %(c)d 个已命名社区，由 %(g)d 个语料分图合并而来。")
A("2. **实体归一**：合并 %(a)d 个被限定语拆开的实体节点，保留 aliases 字段可回查原名。归一后「安逸酒店集团」单节点连接度 %(hub1)d，为全图第一枢纽。")
A("3. **层间接口三口径对照**：")
A("")
A(ip_rows)
A("")
A("4. **结构判断**：各层实体独占率 行业 %(ui)s%% ｜ 集团 %(ug)s%% ｜ 单店 %(us)s%% ｜ 方法 %(um)s%%。四层是弱连接而非断裂，单店层最连通。")
A("5. **贯穿全集团的抓手**：集团主体（安逸酒店集团）、法人主体（蒙顶山茶业/花园宾馆/总府皇冠/华龙/新良等）、渠道（携程/美团）、改革（轻重资产分离）、股东（省旅投/国资委/锦弘）。")
A("6. **图片与 CAD 以「资产清单」入图**（不做 OCR）：资产的存在、归属与体量可被关联检索，语义以清单级为限。")
A("")
A("---")
A("")
A("## 二、方法与口径")
A("")
A("| 项 | 说明 |")
A("|---|---|")
A("| 引擎 | graphify 0.9.128；CLI 装在隔离环境（uv tool install graphifyy[openai,pdf]） |")
A("| 抽取 | 代码走本地 tree-sitter AST；文档走 LLM 语义抽取（md/txt/pdf） |")
A("| Office 补建 | graphify 不解析 docx/xlsx/pptx（静默丢弃，已实测）→ 自研 zip 直读取文器转换后建图 |")
A("| 图片/CAD | 不做 OCR/几何解析；按目录生成「资产清单」文本入图（清单级） |")
A("| 实体归一 | R1 去括号内容 ／ R2 去法人后缀 ／ R3 英文别名词典 ／ R4 去标点；合并保留全部来源标签与 aliases |")
A("| LLM 后端 | DeepSeek（额度耗尽）→ MiniMax 走 OpenAI 兼容接口；大批量命名须小批次（batch-size 12 / 并发 1） |")
A("| 三口径 | A＝仅 md/txt/pdf＋代码；B＝含 Office；C＝含 Office ＋ 实体归一 |")
A("")
A("---")
A("")
A("## 三、规模与关系类型")
A("")
A("- 节点 **%(n)d** ｜ 关系 **%(l)d** ｜ 社区 **%(c)d**（已命名）")
A("- 归一效果：节点 %(bn)d → %(an)d，关系 %(bl)d → %(al)d（合并重复边）")
A("- 关系类型 TOP：%(rel)s")
A("")
A("---")
A("")
A("## 四、四层结构与三口径连接度")
A("")
A("| 层 | 节点数 | 独占实体占比 |")
A("|---|---|---|")
A("| 集团层 | %(cg)d | %(ug)s%% |")
A("| 方法层 | %(cm)d | %(um)s%% |")
A("| 行业层 | %(ci)d | %(ui)s%% |")
A("| 单店层 | %(cs)d | %(us)s%% |")
A("")
A("### 层间共享实体（同映射现算，可比）")
A("")
A("| 接口 | A：md/txt/pdf | B：含 Office | C：归一后 |")
A("|---|---|---|---|")
A(ip_rows)
A("")
A("**判断**：")
A("")
A("- 口径 B 相对 A：节点规模上升约三分之一，**层间接口数基本不变** —— 正式文档带来的是层内密度，不是层间连接。")
A("- 口径 C 相对 B：同一实体的不同写法合并后，跨层接口显著上升 —— **此前观察到的「层间薄」有相当部分来自实体写法差异。**")
A("- 独占率在各层仍在 73%–84%：真正跨层流通的实体集中在集团主体与法人主体上。")
A("- 「行业层 × 单店层」在三口径下均为最低 —— 行业研判与单店经营之间的直接连接最少。")
A("")
A("---")
A("")
A("## 五、全局枢纽（已剔除代码 AST 噪音）")
A("")
A("| # | 实体 | 连接度 |")
A("|---|---|---|")
A(hub_rows)
A("")
A("---")
A("")
A("## 六、仍需处理的缺口")
A("")
A("1. 图片/CAD 为清单级关联，语义级需另设识别链路（视觉模型或人工标注）；资产清单 44 份中 5 份因内容过简未产出节点。")
A("2. 实体归一为规则式，品牌与法人主体归入同一节点；aliases 字段保留原名以供回查。")
A("3. 代码目录（测算与中间产物等）的 AST 节点仍在，需设排除项。")
A("4. 扫描件型 PDF 无文本层，需 OCR/转写。")
A("5. 图谱不区分信息定版状态，引用任何一条前仍须按定版规则单独核凭据。")
A("")
A("---")
A("")
A("## 七、交付物")
A("")
A("见同目录 00_安逸知识图谱_文件索引.md。")
A("")
R = "\n".join(L) % {
    "n": S["nodes"], "l": S["links"], "c": S["communities"], "g": S["graphs"], "a": S["aliased"],
    "hub1": S["hubs"][0][1] if S["hubs"] else 0,
    "iprows": ip_rows,
    "ui": u.get("行业层"), "ug": u.get("集团层"), "us": u.get("单店层"), "um": u.get("方法层"),
    "cg": c.get("集团层", 0), "cm": c.get("方法层", 0), "ci": c.get("行业层", 0), "cs": c.get("单店层", 0),
    "bn": st["before_nodes"], "an": st["after_nodes"], "bl": st["before_links"], "al": st["after_links"],
    "rel": rel_txt, "hub": hub_rows,
}
out = os.path.join(PKG, "安逸知识图谱_全局关联分析_%s.md" % VERSION)
open(out, "w", encoding="utf-8", newline="\n").write(R)
print("报告已写:", out, len(R), "字符")
PATS = ["更正","此前称","此前写","此前版","上一版","经复核","这是错的","我错","虚高","已更正","改错","我方更","有误","口径修正"]
hit = [w for w in PATS if w in R]
print("C40 触发词自查:", hit or "无")
