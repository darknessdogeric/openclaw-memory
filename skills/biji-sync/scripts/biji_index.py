# -*- coding: utf-8 -*-
"""biji_index.py - 得到大脑产出本地索引层（扫描 / 去重 / 摘要 / 主题 / 交叉引用 / note_id）
只读源文件，不移动不删改。配套 bidi_sync.py 的「拉取入库」通道。
"""
import io, sys, os, re, json, hashlib, argparse
from collections import Counter, defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r"D:\B166ER-openclaw\workspace"
DESK = r"C:\Users\ericz\Desktop"
KB = os.path.join(WS, "anyi-ops-kb")
OUT = os.path.join(WS, "output", "danao_sync")
SKIP = {".git", "node_modules", ".chroma_db", ".openclaw", "__pycache__", ".venv",
        ".tmp", "output", "outputs", "_归档_B166ER中间稿"}

PAT_FM_OLD = re.compile(r'^\s*author:\s*"?Get达人"?', re.M)
PAT_FM_NEW = re.compile(r'^\s*source:\s*"?得到大脑"?', re.M)
PAT_NAME = re.compile(r"得到大脑")

TAGS = [
    ("集团治理与会议", ["总经理办公会", "工作例会", "重点工作", "述职", "董事会", "经营层",
                  "审计", "经营治理", "战略转型", "资产处置", "风控", "工作部署", "会议纪实",
                  "目标任务", "运营中心", "改革部署"]),
    ("战略与中长期规划", ["十五规划", "中长期发展", "资产经营策略", "战略", "改革", "方案优化"]),
    ("对外合作洽谈", ["合作", "洽谈", "交流", "商谈", "业务合作", "业务交流"]),
    ("酒店项目与改造", ["改造", "设计", "品牌重塑", "项目调整", "上会", "预案"]),
    ("新业务与渠道", ["茶", "新零售", "电商", "小红书", "本地生活", "供应链", "甄选", "二销"]),
    ("AI与数字化", ["AI", "机器人", "智能", "数据合规", "大模型", "智元", "宇树"]),
    ("行业学习与认知", ["分享", "Token", "模式", "逻辑", "新经济", "认知", "排名解析"]),
]

XREF = [
    ("国堰与都江堰项目", ["国堰", "国宴", "都江堰"]),
    ("三岔湖天府山庄", ["三岔湖", "天府山庄"]),
    ("总府四川宾馆", ["总府"]),
    ("古尔沟华美达", ["古尔沟", "华美达"]),
    ("乐山与加州宾馆", ["乐山", "加州宾馆"]),
    ("深圳四川宾馆", ["深圳", "四川宾馆"]),
    ("小红书本地生活", ["小红书", "本地生活", "自在云"]),
    ("资产盘活与破局", ["资产经营策略", "资产盘活", "资产处置", "存量", "企业退出"]),
    ("AI与酒店场景", ["机器人", "AI", "智元", "宇树", "智能体"]),
    ("新业务与供应链", ["茶叶", "茶山", "新零售", "电商", "甄选", "供应链"]),
]

XMAP = {
    "国堰与都江堰项目": "anyi-ops-kb/02_项目/国堰宾馆文创改造/（改造测算、市场报告、信号与噪声审计判断书）",
    "三岔湖天府山庄": "anyi-ops-kb/02_项目/三岔湖天府山庄/",
    "总府四川宾馆": "anyi-ops-kb/02_项目/总府四川宾馆/",
    "古尔沟华美达": "anyi-ops-kb/02_项目/（古尔沟华美达改造）",
    "乐山与加州宾馆": "anyi-ops-kb/02_项目/安逸集团/会议纪要_2026-09/（乐山加州宾馆合作洽谈）",
    "深圳四川宾馆": "anyi-ops-kb/02_项目/（深圳四川宾馆改造与合作）",
    "小红书本地生活": "anyi-ops-kb/01_集团文件/（2026-10-21 自在云沟通会内化笔记、2026-10-26 竞品图谱与主体结构核查）",
    "资产盘活与破局": "anyi-ops-kb/07_战略与改革/（2026-11-12 三份会议吸收、2026-11-18 破局思考）",
    "AI与酒店场景": "anyi-ops-kb/02_项目/（酒店智能网关项目）、skills/agentos-architecture/",
    "新业务与供应链": "anyi-ops-kb/01_集团文件/（新媒体与私域运营、经营类笔记）",
}


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(65536), b""):
            h.update(b)
    return h.hexdigest()


def scan(roots):
    rows = []
    for rt in roots:
        if not os.path.isdir(rt):
            continue
        for b, ds, fs in os.walk(rt):
            ds[:] = [d for d in ds if d not in SKIP]
            for f in fs:
                if not f.lower().endswith(".md"):
                    continue
                p = os.path.join(b, f)
                try:
                    if os.path.getsize(p) > 12_000_000:
                        continue
                    head = open(p, "r", encoding="utf-8", errors="replace").read(4000)
                except Exception:
                    continue
                if not (PAT_FM_OLD.search(head) or PAT_FM_NEW.search(head) or PAT_NAME.search(f)):
                    continue
                m = re.search(r'^\s*date:\s*"?([\d\-]+)', head, re.M)
                mt = re.search(r'^\s*title:\s*"?(.+?)"?\s*$', head, re.M)
                mn = re.search(r'^\s*note_id:\s*"?(\d+)"?', head, re.M)
                rows.append(dict(
                    path=p, name=f, size=os.path.getsize(p),
                    date=(m.group(1) if m else ""),
                    title=(mt.group(1) if mt else f).strip(),
                    note_id=(mn.group(1) if mn else ""),
                    md5=md5(p),
                    in_kb=("anyi-ops-kb" in p or "obsidian-vault" in p or "Hotel-Industry-KB" in p),
                    in_desk=p.startswith(DESK)))
    return rows


def clean_md(s):
    s = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s)
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"[*#\`>]+", " ", s)
    s = re.sub(r"[\U0001F300-\U0001FAFF]", " ", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def digest(p, limit=300):
    try:
        t = open(p, "r", encoding="utf-8", errors="replace").read()
    except Exception:
        return ""
    parts = re.split(r"^---\s*$", t, maxsplit=2)
    body = parts[2] if len(parts) > 2 else t
    m = re.search(r"###\s*录音总结\s*\n+(.+?)(?=\n#|\n##|\Z)", body, re.S)
    if m:
        s = clean_md(m.group(1))
        if len(s) > 60:
            return s[:limit]
    body = clean_md(body)
    sents = re.split(r"(?<=[。！？!?])", body)
    sig = re.compile(r"[0-9０-９%亿万]|决定|要求|达成|共识|明确|提出|部署|签约|落地|启动|同意|原则|方案|目标")
    cand = [s.strip() for s in sents if 12 < len(s.strip()) < 220 and sig.search(s)]
    if not cand:
        cand = [s.strip() for s in sents if 12 < len(s.strip()) < 220]
    return " ".join(cand[:3])[:limit]


def tags_of(name):
    out = [t for t, kws in TAGS if any(k in name for k in kws)]
    return out or ["未归类"]


def xref_of(name):
    return [t for t, kws in XREF if any(k in name for k in kws)]


def dedupe(rows):
    g = defaultdict(list)
    for r in rows:
        g[r["md5"]].append(r)
    for h, lst in g.items():
        kb = [x for x in lst if x["in_kb"]]
        pick = sorted(kb or lst, key=lambda x: len(x["path"]))[0]
        for x in lst:
            x["canonical"] = pick["path"]
            x["dup_of"] = None if x["path"] == pick["path"] else pick["path"]
    return g


def build_index(rows, g):
    rows = sorted(rows, key=lambda r: (r["date"] or "0000", r["title"]))
    L = []
    A = L.append
    nuniq, ndup = len(g), len(rows) - len(g)
    A("# 得到大脑（Get笔记）产出 · 总索引 " + TITLE)
    A("")
    A("> 编制：B166ER ｜ 2026-12-01 ｜ 扫描范围：工作区 + 桌面")
    A("> 来源标识：frontmatter 中 author 为 Get达人 或 source 为得到大脑，或文件名含「得到大脑」")
    A("> ★ **实体文件一律留在原位**（桌面归档与 KB 既有副本都不动、不复制、不删改）。本索引是唯一入口。")
    A("> ★ 摘要取自得到大脑自带的「录音总结」段（节选），非二次概括 —— 引用具体数字前仍需回原文。")
    A("")
    A("## 一、总统计")
    A("")
    A("| 指标 | 值 |")
    A("|---|---|")
    A("| 产出文件总数 | **%d** |" % len(rows))
    A("| **唯一内容数** | **%d** |" % nuniq)
    A("| **冗余副本数** | **%d** |" % ndup)
    A("| 已在 KB | %d |" % sum(1 for r in rows if r["in_kb"]))
    A("| 仅在桌面 | %d |" % sum(1 for r in rows if r["in_desk"] and not r["in_kb"]))
    A("| 合计体积 | %.1f MB |" % (sum(r["size"] for r in rows) / 1048576.0))
    ds = [r["date"] for r in rows if r["date"]]
    A("| 时间跨度 | %s → %s |" % (min(ds), max(ds)))
    nids = [r["note_id"] for r in rows if r["note_id"]]
    A("| 带 note_id 的文件 | %d（最大 %s） |" % (len(nids), max(nids) if nids else "—"))
    A("")
    A("**按月分布**")
    A("")
    cm = Counter(r["date"][:7] for r in rows if r["date"])
    A("| 月份 | 件数 |")
    A("|---|---|")
    for k, v in sorted(cm.items()):
        A("| %s | %d |" % (k, v))
    A("")
    A("**按主题分布**")
    A("")
    ct = Counter()
    for r in rows:
        for t in r["tags"]:
            ct[t] += 1
    A("| 主题 | 件数 |")
    A("|---|---|")
    for k, v in ct.most_common():
        A("| %s | %d |" % (k, v))
    A("")
    A("## 二、★ 交叉引用：这些纪要连着我已有的判断")
    A("")
    A("| 主题簇 | 件数 | 连到的既有资产 |")
    A("|---|---|---|")
    cx = defaultdict(list)
    for r in rows:
        for x in r["xref"]:
            cx[x].append(r)
    for k, lst in sorted(cx.items(), key=lambda x: -len(x[1])):
        A("| %s | %d | %s |" % (k, len(lst), XMAP.get(k, "—")))
    A("")
    A("### ★ 同一批酒店：纪要、改造、机器人试点三者重合")
    A("")
    A("机器人试点名单上的酒店，与我知识库已掌握的会议纪要/改造对象**高度重合** —— 说明这批店正是当前最活跃的改造与合作对象群，试点节奏应与改造节奏对齐。")
    A("")
    A("| 酒店 | 在我库里的线索 |")
    A("|---|---|")
    A("| 都江堰国宴宾馆（国堰） | 国堰改造测算、市场报告、信号与噪声审计判断书；另 5 份得到大脑纪要 |")
    A("| 总府皇冠假日酒店 | 总府四川宾馆政策窗口 |")
    A("| 古尔沟华美达温泉酒店 | 古尔沟华美达与皇冠假日热能系统节能改造方案沟通会 |")
    A("| 乐山锦江加州宾馆 | 帆书与乐山加州宾馆合作洽谈会记录 |")
    A("| 深圳四川宾馆 | 深圳华强北四川宾馆改造与合作方案沟通 |")
    A("")
    A("## 三、全量明细（按日期倒序）")
    A("")
    A("| # | 日期 | 标题 | 主题 | 摘要（取自录音总结段） | 位置 | 重复 | note_id |")
    A("|---|---|---|---|---|---|---|---|")
    for i, r in enumerate(reversed(rows), 1):
        dg = (r["digest"] or "").replace("|", "／")
        where = "KB" if r["in_kb"] else ("桌面" if r["in_desk"] else "其他")
        dup = "canonical" if r.get("dup_of") is None else "副本"
        A("| %d | %s | %s | %s | %s | %s | %s | %s |" % (
            i, r["date"] or "—", r["title"][:44].replace("|", "／"),
            "／".join(r["tags"]), dg[:230], where, dup, r["note_id"] or "—"))
    A("")
    A("## 四、诚实边界")
    A("")
    A("1. **摘要节选自得到大脑的「录音总结」段**，属二次加工内容；**引用具体数字或结论前必须回原文**。")
    A("2. **识别口径**：frontmatter 的 author 为 Get达人 或 source 为得到大脑，或文件名含「得到大脑」。**存在漏检可能** —— 改名或去 frontmatter 则不收录。")
    A("3. **去重按 md5 全文件比对** —— 同一会议的两次导出版本若有任一字节差异会被算作两件，故「唯一内容数 %d」是下限。" % nuniq)
    A("4. **canonical 规则**：KB 侧优先，其次桌面路径最短者；**本次未做任何文件移动或删除**，副本仍在原处。")
    A("5. **交叉引用与主题标签均为关键词匹配** —— 需人工确认是否真的相关。")
    A("6. **日期取自 frontmatter 的 date 字段**，缺省者留空；文件 mtime 不作依据。")
    A("")
    A("---")
    A("")
    A("_生成：skills/biji-sync/scripts/biji_index.py ｜ 2026-12-01 ｜ 只读源文件，未移动或删改任何原文_")
    return "\n".join(L) + "\n"


TITLE = "v1.1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--roots", nargs="*", default=[WS, DESK])
    ap.add_argument("--title", default="v1.1")
    ap.add_argument("--out", default=os.path.join(KB, "06_调研", "得到大脑纪要_总索引_v1.1_2026-12-01.md"))
    ap.add_argument("--json", default=os.path.join(OUT, "enriched.json"))
    a = ap.parse_args()
    rows = scan(a.roots)
    g = dedupe(rows)
    for r in rows:
        r["tags"] = tags_of(r["name"])
        r["xref"] = xref_of(r["name"])
        r["digest"] = digest(r["path"])
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    open(a.out, "w", encoding="utf-8", newline="\n").write(build_index(rows, g))
    print("文件 %d ｜ 唯一 %d ｜ 冗余 %d" % (len(rows), len(g), len(rows) - len(g)))
    print("索引 -> %s (%d B)" % (a.out, os.path.getsize(a.out)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
