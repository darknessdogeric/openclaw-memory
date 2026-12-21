# -*- coding: utf-8 -*-
"""kb_registry.py — 多知识库治理：唯一权威清单 ＋ 盘点 ＋ 重复检测

用法:
    python toolbox/kb_registry.py            # 打印台账
    python toolbox/kb_registry.py --json     # JSON 输出
    python toolbox/kb_registry.py --scan     # 扫描磁盘现状并与注册表比对（找漂移）
    python toolbox/kb_registry.py --scan --fix-hint   # 附处置建议

为什么存在（2026-12-15）：
    Eric 指出「你的状态是只有 anyi 一个 KB，但我让你建过酒店行业专业 KB」。
    根因不是忘记报，而是**治理结构本身有三个缺陷**：
      D1 现状指针 refresh_status_pointer.py 硬编码只数 anyi-ops-kb 一个目录
         → 报出来的「KB 2463 件」永远只是 5 个库中的 1 个
      D2 磁盘上并存 4 个酒店行业知识载体（Hotel-Industry-KB / knowledge/hotel-industry
         / knowledge/hotel-standards / universal-kb/02_酒店行业）+ anyi-ops-kb 内的
         01_酒店行业 目录 → 没有角色定义，人和机器都无法判断「哪个是正本」
      D3 anyi/anyi-ops-kb 是 anyi-ops-kb 的历史分叉副本，其中 34 件在主库无等价内容
         → 真实的丢失风险（美团充电宝合作全案 13 件 ＋ 2026 国庆酒店全景小红书 9 图 HTML）
    本文件是唯一权威清单；C89 断言会盯住它与磁盘的一致性。

治理原则（2026-12-15 立规）：
    G1 一个知识载体只能有一个角色（正本 / 归档 / 历史 / 重复 / 冻结），不得含混
    G2 任何 KB 状态必须可由本脚本复算，不得手写计数
    G3 重复副本一律归档不删除，但**独有内容必须先回迁主库**
    G4 酒店行业知识按「地图坐标系（Hotel-Industry-KB）→ 安逸口径与数据（anyi-ops-kb/01_酒店行业）
       → 通用标准（knowledge/hotel-standards）→ 外部研判归档（universal-kb/02_酒店行业）」分层，
       跨层不做同题材复制，只做链接
    G8 每个正本载体必须在知识图谱里有对应分图（断言 C89 盯注册表↔磁盘，C90 盯图谱覆盖）
       —— 图谱是 agent 遍历用的基础设施，缺覆盖＝我的检索能力有盲区
    G9 新增/变更内容必须自动进图：kb_graph_sync.py 按内容哈希检测 → 只重建变更目录 → 增量收口；
       cron 作业「知识图谱增量同步」每半小时跑一次；断言 C91 盯「待入库超 2 小时」
"""

import io, os, sys, re, json, hashlib, time

# 知识图谱正本（2026-12-15 起）：agent 遍历用的基础设施
GRAPH_PACKAGE = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15"
GRAPH_GRAPH = os.path.join(GRAPH_PACKAGE, "安逸知识图谱_graph_v2.3.json")
GRAPH_REPORT = os.path.join(GRAPH_PACKAGE, "安逸知识图谱_图谱报告_v2.3.md")
GRAPH_SKILL = "skills/graphify"

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 自动入库链路（2026-12-15 立规 G9）
GRAPH_SYNC_TOOL = os.path.join(ROOT, "toolbox", "kb_graph_sync.py")
GRAPH_SYNC_STATE = os.path.join(ROOT, "output", "graphify_anyi", "kb_graph_state.json")
GRAPH_SYNC_JOB = "eda708ea-5a23-451d-84e7-28fa064a7468"  # cron「知识图谱增量同步」

# ---------------------------------------------------------------------------
# 唯一权威清单：每个知识载体的角色与定位
# role: canonical(正本) | archive(归档/只读) | legacy(历史，停更) | duplicate(重复副本) | working(工作区)
# ---------------------------------------------------------------------------
REGISTRY = [
    {
        "id": "anyi-ops-kb",
        "graph_scope": "full",    # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "subdirs",   # 按一级子目录各建一个分图
        "path": "anyi-ops-kb",
        "role": "canonical",
        "layer": "集团",
        "title": "安逸集团知识库主库",
        "scope": "安逸集团制度 / 项目 / 战略 / 全域商业市场认知（含 01_酒店行业 口径与数据层）",
        "note": "主库。酒店行业知识在本库的 00_全域商业市场认知/01_酒店行业/ 下，是「安逸口径与可取数据」那一层。",
    },
    {
        "id": "Hotel-Industry-KB",
        "graph_scope": "full",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "Hotel-Industry-KB",
        "role": "canonical",
        "layer": "行业",
        "title": "酒店知识体系根（四层架构：行业通用 / 集团 / 单店 / 业务产品线）",
        "scope": "酒店行业知识体系的物理根（2026-07-25 建，2026-12-19 升级为层级架构）：A_行业通用层（地图坐标系·方法论与信源·行业基准·外部研判只读·市场细分·专题）／B_集团层（安逸酒店集团·中旅酒店平级）／C_单店层（每店一册，15 家）／D_业务产品线层（智能化·存量改造与盘活·渠道新零售·合作拓展·熊猫专列·治理例行）",
        "note": "Eric 2026-08 指令建设的行业专业 KB，是酒店行业的「坐标系层」，与 anyi-ops-kb 的「口径与数据层」互补，不重叠。",
    },
    {
        "id": "knowledge-hotel-industry",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "knowledge/hotel-industry",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店行业职能知识（九大职能）",
        "scope": "industry-overview / hotel-groups / development / operations / financials / marketing / hr / fb / technology",
        "note": "2026-07-11 停更的早期英文框架层，九大职能骨架仍可作检索入口；现行结论以 Hotel-Industry-KB 与 anyi-ops-kb 为准。",
    },
    {
        "id": "knowledge-hotel-standards",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "knowledge/hotel-standards",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店运营标准（SOP 骨架）",
        "scope": "general / front-office / housekeeping / fb / sales-marketing / finance / hr / engineering / security",
        "note": "2026-07-11 停更的部门标准骨架层；使用时须核对是否与现行国标与集团制度冲突。",
    },
    {
        "id": "knowledge-bashu-culture",
        "graph_scope": "none",    # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "knowledge/bashu-culture",
        "role": "legacy",
        "layer": "文化",
        "title": "巴蜀文化知识（纹样/民俗）",
        "scope": "国堰文创与文化主题酒店的纹样、民俗、地方叙事素材",
        "note": "2026-08-30 停更；纹样检索另有《纹样设计速查手册》正本（pattern-design-cn 技能）。",
    },
    {
        "id": "universal-kb",
        "graph_scope": "full",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "subdirs",   # 按一级子目录各建一个分图
        "path": "universal-kb",
        "role": "archive",
        "layer": "外部",
        "title": "通用行业知识库（第三方洞察归档）",
        "scope": "中国历史 / 酒店行业 / 文旅景区综合 / 信源体系；其中 02_酒店行业 收外部研判原文与 MICE/TMC/RFP 等专题",
        "note": "只读归档层：外部机构研判原文、数据核对报告、专题调研。引用须标「未定版 · 第三方」。",
    },
    {
        "id": "AnYi-KB",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "AnYi-KB",
        "role": "archive",
        "layer": "集团",
        "title": "安逸集团旧版结构化 KB",
        "scope": "00_总览 / 01_集团基础 / 02_战略框架 / 03_行业地图 / 06_会议专题 / 07_Eric工作流 / 08_产出物库",
        "note": "2026-08-30 后停更，是 anyi-ops-kb 的前身结构。保留作历史对照，不再写入。",
    },
    {
        "id": "anyi-ops-kb-fork",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "none",   # 不建图（原因见 note 栏）
        "path": "anyi/anyi-ops-kb",
        "role": "duplicate",
        "layer": "集团",
        "title": "anyi-ops-kb 历史分叉副本",
        "scope": "anyi-ops-kb 的旧快照（1,188 件）",
        "note": "2026-12-15 查出：其中 34 件在主库无等价内容（含美团充电宝合作全案 13 件、2026 国庆酒店全景小红书 9 图 HTML）→ 须先回迁主库再归档。",
    },
    {
        "id": "relations-player-graph",
        "path": "relations/玩家图谱",
        "role": "canonical",
        "layer": "关系",
        "title": "玩家图谱（关系型资产 · 第一类）",
        "scope": "集团 ↔ 所有制 ↔ 业态 ↔ 规模 ↔ 区域 ↔ 品牌 的结构化关系表（关系本身即知识，故建图）",
        "graph_policy": "whole",
        "graph_scope": "relations",
        "note": "2026-12-19 建：图谱收窄为「关系型资产库」的第一类。结构化关系表（同行共现＝真实关系边），与散文全文抽取不同（后者跨文件边仅 6.7%）。生成器 toolbox/relations_bootstrap.py",
    },
    {
        "id": "memory-hotel-industry",
        "graph_scope": "full",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "memory/hotel-industry",
        "role": "canonical",
        "layer": "行业",
        "title": "酒店行业专题研究（案例库 ＋ 存量改造方法论）",
        "scope": "cases（中外改造案例 14 件）／sub-topics（存量改造 26 件，含 checklists 与 decision-trees）／cross-cutting（AI 垂直嵌入八阶段）／reports",
        "note": "2026-12-15 治理盘点新发现（此前连我自己的指针都没报过）：与 Hotel-Industry-KB 不重复 —— 前者是地图坐标系与玩家图谱，本库是案例与存量改造方法论（含决策树与清单模板）。属行业专业 KB 的组成部分。",
    },
    {
        "id": "relations-partner-archive",
        "graph_scope": "relations",    # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
        "graph_policy": "whole",   # 整个目录建一个分图
        "path": "relations/联营方",
        "role": "canonical",
        "layer": "关系",
        "title": "联营方档案（关系型资产 · 需求侧）",
        "scope": "联营方的可核验落地、权属与授权链、资质有效期、单店模型与合作方式、风险标注",
        "note": "2026-12-19 建：单店空间联营模式的需求侧档案库（relations 级），范式源自潇游科技供应商档案"
    },
    {
        "id": "trae-outputs",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
        "graph_policy": "whole",   # 整个目录建一个分图
        "path": "trae-outputs",
        "role": "archive",
        "layer": "外部",
        "title": "Trae 工作区导入件（外部产出归档区）",
        "scope": "Trae IDE 工作区（D:/treaworkspace）产出的知识类 md 导入件，一律带 source / as_of / 未定版标注；由 toolbox/trae_sync.py 自动入库",
        "note": "2026-12-21 建：Trae→B166ER 同步管线的接收端。导入件一律标「未定版」，不得作为定版依据；交付类（docx/png/pdf）只出归档建议，不自动搬 —— 归档位置是后果性决策，交人裁决。role=archive 而非 canonical：① 源在 Trae 工作区（我只读那边），此处是只读副本；② 按 2026-12-19 决策「全文建图停止，只对 relations 级建图」，本载体不建图 —— 若标 canonical 会与断言 C90「正本载体必须有分图」冲突，且等于把全文建图悄悄扩回来。",
    },
    {
        "id": "relations-idle-space",
        "graph_scope": "relations",    # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
        "graph_policy": "whole",   # 整个目录建一个分图
        "path": "relations/闲置空间",
        "role": "canonical",
        "layer": "关系",
        "title": "闲置空间台账（关系型资产 · 供给侧）",
        "scope": "单店闲置／低效空间的物理·合规·商业画像；填完即出业态白名单，再据此做定向寻访",
        "note": "2026-12-19 建：单店空间联营模式的供给侧结构化台账（relations 级）"
    },
    {
        "id": "memory-hotel-industry-cn",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "whole",   # 整个目录建一个分图
        "path": "memory/酒店行业",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店行业中文早期笔记（2 件）",
        "scope": "2026-08-01 的中文酒店行业笔记",
        "note": "体量极小的早期中文笔记，2026-08-01 后停更；已被 memory/hotel-industry 与 Hotel-Industry-KB 覆盖，保留备查。",
    },
    {
        "id": "obsidian-vault-knowledge",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "none",   # 不建图（原因见 note 栏）
        "path": "obsidian-vault",
        "role": "archive",
        "layer": "发布",
        "title": "Obsidian 发布库（对外可见层）",
        "scope": "10-我为你生成的/知识库（111 件）／20-我们共同维护的/知识库索引（12 件）／50-外部接入/02-安逸集团知识库（17 件）",
        "note": "发布与共享层，非知识正本；引用前须回查 anyi-ops-kb 原始件。注意：含安逸集团内部信息，**不得外流**。",
    },
    {
        "id": "knowledge-container",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "none",   # 不建图（原因见 note 栏）
        "path": "knowledge",
        "role": "working",
        "layer": "容器",
        "title": "knowledge 容器（三个历史子库的父目录）",
        "scope": "下辖 knowledge/hotel-industry、knowledge/hotel-standards、knowledge/bashu-culture 三个子库（各自单独立册）",
        "note": "容器本身不再单独承载内容，登记它是为了让「knowledge」这个顶层名字不再被误判为未注册目录。子库角色见各自条目。",
    },
    {
        "id": "memory-topic-kb",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "none",   # 不建图（原因见 note 栏）
        "path": "memory",
        "role": "legacy",
        "layer": "记忆",
        "title": "memory 顶层主题知识库（单文件）与 memory/hotel/ 子库",
        "scope": "memory/ 顶层 100+ 个主题单文件（酒店行业 V9.0、收益管理 v5、新媒体 v2、酒店 AI 应用、集团品牌模型…）＋ memory/hotel/（38 件，含 hotel-industry-knowledge-base-v7）",
        "note": "2026-12-15 补登记（此前注册表只管目录，漏了单文件）。**只把酒店主场的 5 个单文件 ＋ memory/hotel/ 建图** —— 其余多为 2026-03～07 的主题快照与日志，成本高、噪声大、时效低。引用前先看文件日期。",
    },
    {
        "id": "memory-hotel",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
        "path": "memory/hotel",
        "role": "legacy",
        "layer": "行业",
        "title": "memory/hotel/ 子库（酒店行业 v7 专题库）",
        "scope": "hotel-industry-knowledge-base-v7.md 等酒店行业专题单文件（97.6 KB，2026-12-01）",
        "graph_policy": "whole",   # 整个目录建一个分图
        "note": "memory 顶层 1,818 件不整体建图（成本高、噪声大、含大量日志）；只建本目录与 memory/hotel-industry。",
    },
    {
        "id": "openclaw-knowledge",
        "graph_scope": "none",   # relations=关系型资产（自动建图并受 2h SLA 守）｜full=全文载体（**不再自动重建**，按需）｜none=不建图
                "graph_policy": "none",   # 不建图（原因见 note 栏）
        "path": ".openclaw/knowledge",
        "role": "working",
        "layer": "系统",
        "title": "OpenClaw 运行时知识目录",
        "scope": "skills_index.md 与运行时生成的技能副本",
        "note": "系统自动维护目录，由 OpenClaw 自身管理，不属于人工 KB 治理范围。",
    },
]

# 不纳入人工治理的路径（备份/临时/副本镜像）
EXCLUDE_DIR_NAMES = {
    ".git", "node_modules", "__pycache__", ".venv", "venv", "site-packages",
    ".backups", "_archive", "archive", ".tmp", ".cache", ".npm",
}

# 明确不纳入「知识载体」治理的命中目录（工具资产/模板资产，不是知识库）
NON_KB_ALLOW = {
    "skills\\knowledge-base",            # 技能资产（knowledge-base 技能本体）
    "skills/knowledge-base",
    "output/epo/design-templates/html-ppt-knowledge-arch-blueprint",  # 设计模板资产
    "output\\epo\\design-templates\\html-ppt-knowledge-arch-blueprint",
    "open-design-repo/design-templates/html-ppt-knowledge-arch-blueprint",  # 设计模板资产（另一处）
    "open-design-repo\\design-templates\\html-ppt-knowledge-arch-blueprint",
}


def _hash(path):
    try:
        return hashlib.md5(open(path, "rb").read()).hexdigest()
    except Exception:
        return ""


def scan_one(base):
    """扫描一个 KB 目录，返回统计。"""
    files, bytes_total, newest = 0, 0, 0.0
    exts = {}
    for b, ds, fs in os.walk(base):
        ds[:] = [d for d in ds if d not in EXCLUDE_DIR_NAMES and not d.startswith(".")]
        for f in fs:
            fp = os.path.join(b, f)
            try:
                sz = os.path.getsize(fp)
                mt = os.path.getmtime(fp)
            except Exception:
                continue
            files += 1
            bytes_total += sz
            if mt > newest:
                newest = mt
            e = os.path.splitext(f)[1].lower() or "(无扩展名)"
            exts[e] = exts.get(e, 0) + 1
    return {
        "files": files,
        "bytes": bytes_total,
        "newest": time.strftime("%Y-%m-%d", time.localtime(newest)) if newest else "",
        "exts": exts,
    }


def fork_diff():
    """比对 anyi-ops-kb 与其分叉副本，找出副本独有（主库无等价）的内容。"""
    a = os.path.join(ROOT, "anyi-ops-kb")
    b = os.path.join(ROOT, "anyi", "anyi-ops-kb")
    if not (os.path.isdir(a) and os.path.isdir(b)):
        return None
    amap = {}
    for root, ds, fs in os.walk(a):
        ds[:] = [d for d in ds if d not in EXCLUDE_DIR_NAMES and not d.startswith(".")]
        for f in fs:
            fp = os.path.join(root, f)
            try:
                amap[_hash(fp) + "|" + str(os.path.getsize(fp))] = os.path.relpath(fp, a)
            except Exception:
                pass
    only_b, same = [], 0
    for root, ds, fs in os.walk(b):
        ds[:] = [d for d in ds if d not in EXCLUDE_DIR_NAMES and not d.startswith(".")]
        for f in fs:
            fp = os.path.join(root, f)
            try:
                key = _hash(fp) + "|" + str(os.path.getsize(fp))
            except Exception:
                continue
            if key in amap:
                same += 1
            else:
                only_b.append(os.path.relpath(fp, b))
    return {"only_in_fork": sorted(only_b), "count_only_in_fork": len(only_b), "identical": same}


def _norm_path(p):
    """路径归一化为正斜杠（Windows 下 normpath 会产生反斜杠，导致注册表与磁盘比对错位）。"""
    return str(p).replace("\\", "/").rstrip("/")


def graph_freshness():
    """图谱新鲜度：哪些建图目录有待入库变更（治理规则 G9）。返回 (待入库目录数, 指纹表更新时间)"""
    import importlib.util as _ilu
    if not os.path.exists(GRAPH_SYNC_TOOL):
        return None, ""
    try:
        _sp = _ilu.spec_from_file_location("kbgs_reg", GRAPH_SYNC_TOOL)
        _m = _ilu.module_from_spec(_sp)
        _sp.loader.exec_module(_m)
        _st = _m.load_state()
        _ch, _det = _m.detect(_st)
        return len(_ch), _st.get("updated_at", "")
    except Exception:
        return None, ""


def graph_coverage():
    """图谱覆盖：每个正本载体是否在 graphs/ 下有分图（治理规则 G8）。"""
    graphs = os.path.join(ROOT, "output", "graphify_anyi", "graphs")
    have = set(os.listdir(graphs)) if os.path.isdir(graphs) else set()

    def _tag(p):
        return (str(p).replace(":", "").replace("\\", "__").replace("/", "__")
                .replace(" ", "_").replace("(", "").replace(")", "")
                .replace(".", "_"))[-90:]

    out = {}
    for e in REGISTRY:
        if e.get("role") != "canonical":
            continue
        abs_p = os.path.join(ROOT, e["path"])
        cands = [_tag(abs_p)]
        if os.path.isdir(abs_p):
            for d in os.listdir(abs_p):
                dp = os.path.join(abs_p, d)
                if os.path.isdir(dp):
                    cands.append(_tag(dp))
        out[e["id"]] = any(c in have for c in cands)
    return out


def build(scan=False):
    rows = []
    for e in REGISTRY:
        p = os.path.join(ROOT, e["path"])
        r = dict(e)
        r["exists"] = os.path.isdir(p)
        r["abs"] = p
        if scan and r["exists"]:
            r.update(scan_one(p))
        rows.append(r)
    return rows


def fmt(rows, fork=None):
    NL = chr(10)
    L = []
    L.append("KB 注册表 · 知识载体总览（唯一权威清单）")
    L.append("=" * 96)
    L.append("%-26s %-9s %-5s %8s %10s %s" % ("ID", "角色", "层", "文件数", "大小", "标题"))
    L.append("-" * 96)
    role_cn = {"canonical": "正本", "archive": "归档", "legacy": "历史(停更)",
               "duplicate": "重复副本", "working": "工作区"}
    for r in rows:
        L.append("%-26s %-9s %-5s %8s %10s %s" % (
            r["id"], role_cn.get(r["role"], r["role"]), r.get("layer", ""),
            r.get("files", "-"), ("%.1f MB" % (r["bytes"] / 1048576.0)) if "bytes" in r else "-",
            r.get("title", "")))
    L.append("-" * 96)
    L.append("注：角色定义见 toolbox/kb_registry.py 头部；引用前先看 role 栏 —— canonical 才是正本。")
    L.append("")
    L.append("逐库说明")
    L.append("-" * 96)
    for r in rows:
        L.append("◆ %s（%s）" % (r["title"], role_cn.get(r["role"], r["role"])))
        L.append("   路径  : %s" % r["path"])
        L.append("   范围  : %s" % r.get("scope", ""))
        if r.get("note"):
            L.append("   要点  : %s" % r["note"])
        L.append("")
    if fork:
        L.append("★ 分叉副本差异（anyi-ops-kb vs anyi/anyi-ops-kb）")
        L.append("-" * 96)
        L.append("   副本独有且主库无等价内容: %d 件（真实丢失风险，须先回迁主库）" % fork["count_only_in_fork"])
        L.append("   内容完全相同: %d 件" % fork["identical"])
        for x in fork["only_in_fork"][:40]:
            L.append("     · %s" % x)
        L.append("")
    return NL.join(L)


def main():
    scan = "--scan" in sys.argv
    rows = build(scan=scan)
    if "--json" in sys.argv:
        fork = fork_diff()
        print(json.dumps({"registry": rows, "fork_diff": fork}, ensure_ascii=False, indent=1))
        return 0
    fork = fork_diff() if scan else None
    print(fmt(rows, fork))
    # 漂移检测：磁盘上存在但未注册的 KB 目录
    if scan:
        known = {_norm_path(e["path"]) for e in REGISTRY}
        drift = []
        for b, ds, fs in os.walk(ROOT):
            ds[:] = [d for d in ds if d not in EXCLUDE_DIR_NAMES]
            rel = os.path.relpath(b, ROOT)
            if rel == ".":
                continue
            depth = rel.count(os.sep)
            if depth > 2:
                ds[:] = []
                continue
            low = b.lower()
            if (re.search(r"(^kb$|knowledge|hotel-industry|酒店行业|行业kb|知识库)", low)
                    or low.endswith("-kb") or low.endswith("_kb")):
                nr = _norm_path(rel)
                if nr in {_norm_path(x) for x in NON_KB_ALLOW}:
                    continue
                if nr not in known and not any(nr.startswith(k + "/") for k in known):
                    drift.append(rel)
        if drift:
            print("★ 漂移：磁盘上存在但未注册的 KB 目录（须裁决归属）")
            for d in sorted(set(drift)):
                print("   ", d)
            print("")
        else:
            print("✓ 漂移检测：无未注册的 KB 目录")
            print("")
    return 0


if __name__ == "__main__":
    sys.exit(main())
