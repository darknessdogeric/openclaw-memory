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
"""
import io, os, sys, re, json, hashlib, time

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------------------------------------------------------------------
# 唯一权威清单：每个知识载体的角色与定位
# role: canonical(正本) | archive(归档/只读) | legacy(历史，停更) | duplicate(重复副本) | working(工作区)
# ---------------------------------------------------------------------------
REGISTRY = [
    {
        "id": "anyi-ops-kb",
        "path": "anyi-ops-kb",
        "role": "canonical",
        "layer": "集团",
        "title": "安逸集团知识库主库",
        "scope": "安逸集团制度 / 项目 / 战略 / 全域商业市场认知（含 01_酒店行业 口径与数据层）",
        "note": "主库。酒店行业知识在本库的 00_全域商业市场认知/01_酒店行业/ 下，是「安逸口径与可取数据」那一层。",
    },
    {
        "id": "Hotel-Industry-KB",
        "path": "Hotel-Industry-KB",
        "role": "canonical",
        "layer": "行业",
        "title": "酒店行业专业知识库（地图坐标系）",
        "scope": "按所有制 × 业务模式 × 服务等级 × 地理文化四轴建立的全行业地图坐标系：玩家图谱、行业史、中国特色变量、未来趋势与 AI 重构",
        "note": "Eric 2026-08 指令建设的行业专业 KB，是酒店行业的「坐标系层」，与 anyi-ops-kb 的「口径与数据层」互补，不重叠。",
    },
    {
        "id": "knowledge-hotel-industry",
        "path": "knowledge/hotel-industry",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店行业职能知识（九大职能）",
        "scope": "industry-overview / hotel-groups / development / operations / financials / marketing / hr / fb / technology",
        "note": "2026-07-11 停更的早期英文框架层，九大职能骨架仍可作检索入口；现行结论以 Hotel-Industry-KB 与 anyi-ops-kb 为准。",
    },
    {
        "id": "knowledge-hotel-standards",
        "path": "knowledge/hotel-standards",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店运营标准（SOP 骨架）",
        "scope": "general / front-office / housekeeping / fb / sales-marketing / finance / hr / engineering / security",
        "note": "2026-07-11 停更的部门标准骨架层；使用时须核对是否与现行国标与集团制度冲突。",
    },
    {
        "id": "knowledge-bashu-culture",
        "path": "knowledge/bashu-culture",
        "role": "legacy",
        "layer": "文化",
        "title": "巴蜀文化知识（纹样/民俗）",
        "scope": "国堰文创与文化主题酒店的纹样、民俗、地方叙事素材",
        "note": "2026-08-30 停更；纹样检索另有《纹样设计速查手册》正本（pattern-design-cn 技能）。",
    },
    {
        "id": "universal-kb",
        "path": "universal-kb",
        "role": "archive",
        "layer": "外部",
        "title": "通用行业知识库（第三方洞察归档）",
        "scope": "中国历史 / 酒店行业 / 文旅景区综合 / 信源体系；其中 02_酒店行业 收外部研判原文与 MICE/TMC/RFP 等专题",
        "note": "只读归档层：外部机构研判原文、数据核对报告、专题调研。引用须标「未定版 · 第三方」。",
    },
    {
        "id": "AnYi-KB",
        "path": "AnYi-KB",
        "role": "archive",
        "layer": "集团",
        "title": "安逸集团旧版结构化 KB",
        "scope": "00_总览 / 01_集团基础 / 02_战略框架 / 03_行业地图 / 06_会议专题 / 07_Eric工作流 / 08_产出物库",
        "note": "2026-08-30 后停更，是 anyi-ops-kb 的前身结构。保留作历史对照，不再写入。",
    },
    {
        "id": "anyi-ops-kb-fork",
        "path": "anyi/anyi-ops-kb",
        "role": "duplicate",
        "layer": "集团",
        "title": "anyi-ops-kb 历史分叉副本",
        "scope": "anyi-ops-kb 的旧快照（1,188 件）",
        "note": "2026-12-15 查出：其中 34 件在主库无等价内容（含美团充电宝合作全案 13 件、2026 国庆酒店全景小红书 9 图 HTML）→ 须先回迁主库再归档。",
    },
    {
        "id": "memory-hotel-industry",
        "path": "memory/hotel-industry",
        "role": "canonical",
        "layer": "行业",
        "title": "酒店行业专题研究（案例库 ＋ 存量改造方法论）",
        "scope": "cases（中外改造案例 14 件）／sub-topics（存量改造 26 件，含 checklists 与 decision-trees）／cross-cutting（AI 垂直嵌入八阶段）／reports",
        "note": "2026-12-15 治理盘点新发现（此前连我自己的指针都没报过）：与 Hotel-Industry-KB 不重复 —— 前者是地图坐标系与玩家图谱，本库是案例与存量改造方法论（含决策树与清单模板）。属行业专业 KB 的组成部分。",
    },
    {
        "id": "memory-hotel-industry-cn",
        "path": "memory/酒店行业",
        "role": "legacy",
        "layer": "行业",
        "title": "酒店行业中文早期笔记（2 件）",
        "scope": "2026-08-01 的中文酒店行业笔记",
        "note": "体量极小的早期中文笔记，2026-08-01 后停更；已被 memory/hotel-industry 与 Hotel-Industry-KB 覆盖，保留备查。",
    },
    {
        "id": "obsidian-vault-knowledge",
        "path": "obsidian-vault",
        "role": "archive",
        "layer": "发布",
        "title": "Obsidian 发布库（对外可见层）",
        "scope": "10-我为你生成的/知识库（111 件）／20-我们共同维护的/知识库索引（12 件）／50-外部接入/02-安逸集团知识库（17 件）",
        "note": "发布与共享层，非知识正本；引用前须回查 anyi-ops-kb 原始件。注意：含安逸集团内部信息，**不得外流**。",
    },
    {
        "id": "knowledge-container",
        "path": "knowledge",
        "role": "working",
        "layer": "容器",
        "title": "knowledge 容器（三个历史子库的父目录）",
        "scope": "下辖 knowledge/hotel-industry、knowledge/hotel-standards、knowledge/bashu-culture 三个子库（各自单独立册）",
        "note": "容器本身不再单独承载内容，登记它是为了让「knowledge」这个顶层名字不再被误判为未注册目录。子库角色见各自条目。",
    },
    {
        "id": "openclaw-knowledge",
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
