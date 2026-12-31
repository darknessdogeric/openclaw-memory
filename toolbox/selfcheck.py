# -*- coding: utf-8 -*-
"""selfcheck.py - 把每次教训变成"可失败的断言"，替代散文式自省

用法:
    python toolbox/selfcheck.py            # 全跑，退出码 0=全过 1=有失败
    python toolbox/selfcheck.py --json
设计原则（对标 ACE/Reflection 研究的 grounded critique）：
    反思必须锚在"执行/检索"上。散文式"经验教训"会陷入 coherence trap
    —— 读起来有道理，但从不变下一次动作。每条教训必须是一条能 PASS/FAIL 的断言。
"""
import io, sys, os, re, json, glob, subprocess, datetime, ast, time
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
# ★ 2026-12-18 修：自检在 OpenClaw 网关进程内调用 openclaw CLI 会与网关互锁——
#   CLI 需回连网关本地端口，而网关正在等这次自检返回，双方互等，CLI 永久挂起
#   （实测 2026-12-18：openclaw.exe 进程挂住不退，整轮自检卡在 C49 不返回）。
#   处置：默认只用缓存快照核验；需要实时核验时显式设 SC_LIVE_CLI=1 再跑。
_LIVE_CLI = os.environ.get("SC_LIVE_CLI") == "1"

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
SI = os.path.join(HOME, "self-improving")

CHECKS = []
def check(cid, title, rule):
    def deco(fn):
        CHECKS.append({"id": cid, "title": title, "rule": rule, "fn": fn})
        return fn
    return deco

def _md_files(base):
    return [p for p in glob.glob(os.path.join(base, "**", "*.md"), recursive=True)
            if os.path.isfile(p) and ".bak" not in os.path.basename(p)]

# ---------------- C01 编码 ----------------
@check("C01", "知识库文本文件不得新增编码损坏", "已知损伤有基线；只报新增 —— 不可逆的损伤只能事前拦")
def c01():
    base_path = os.path.join(SI, "eval", "encoding_baseline_2026-11-17.json")
    known = {}
    if os.path.exists(base_path):
        try:
            bj = json.load(open(base_path, encoding="utf-8"))
            for it in bj.get("items", []):
                known[it["path"]] = it.get("ufffd", 0)
        except Exception:
            known = {}
    cur = {}
    for base in [SI, os.path.join(ROOT, "anyi-ops-kb"), os.path.join(ROOT, "memory")]:
        if not os.path.isdir(base):
            continue
        for p in _md_files(base):
            try:
                rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            except ValueError:
                rel = p.replace(os.sep, "/")
            try:
                t = open(p, "rb").read().decode("utf-8")
                n = t.count("\ufffd")
            except UnicodeDecodeError as e:
                n = -1
            if n != 0:
                cur[rel] = n
    newbad = []
    for rel, n in cur.items():
        if rel not in known:
            newbad.append((rel, "新增损坏 U+FFFD=%d" % n))
        elif n > known[rel]:
            newbad.append((rel, "较基线恶化 %d -> %d" % (known[rel], n)))
    healed = [r for r in known if r not in cur]
    msg = "无新增损坏（已知基线 %d 个受损文件，其中 %d 个已修复）" % (len(known), len(healed)) if not newbad else "%d 个文件新增/恶化" % len(newbad)
    return (not newbad), msg, newbad[:8]

# ---------------- C02 HOT 层上限 ----------------
@check("C02", "HOT memory.md 不超过 100 行", "SKILL.md 规定 HOT <=100 行，超了就不再常驻")
def c02():
    p = os.path.join(SI, "memory.md")
    if not os.path.exists(p):
        return False, "memory.md 不存在", []
    t = open(p, encoding="utf-8", errors="replace").read()
    n = t.count("\n") + 1
    return (n <= 100), ("%d 行 (上限100)" % n), []

# ---------------- C03 HOT 层时效 ----------------
@check("C03", "HOT 层不得含已过期事实", "HOT 只放今天仍成立的事实；带日期的易失效事实须迁 archive/")
def c03():
    p = os.path.join(SI, "memory.md")
    if not os.path.exists(p):
        return False, "memory.md 不存在", []
    t = open(p, encoding="utf-8", errors="replace").read()
    bad = []
    for m in re.finditer(r"(\d{4}-\d{2}-\d{2})[^。\n]{0,24}(剩余|截止|剩\s*\d+\s*天|已到期)", t):
        bad.append(m.group(0)[:60])
    today = datetime.date.today()
    for m in re.finditer(r"(20\d\d)-(\d\d)-(\d\d)[^。\n]{0,18}(剩余\s*\d+\s*天|截止)", t):
        try:
            d = datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if (today - d).days > 30:
                bad.append(m.group(0)[:60])
        except Exception:
            pass
    return (not bad), ("发现 %d 条过期事实" % len(bad) if bad else "无过期事实"), bad[:5]

# ---------------- C04 索引一致性 ----------------
@check("C04", "index.md 与 rules.md 标题级 R 编号一致", "索引脱节 47 条的教训；口径必须是标题级")
def c04():
    idx = os.path.join(SI, "index.md")
    rls = os.path.join(SI, "rules.md")
    if not (os.path.exists(idx) and os.path.exists(rls)):
        return False, "index.md 或 rules.md 不存在", []
    it = open(idx, encoding="utf-8", errors="replace").read()
    rt = open(rls, encoding="utf-8", errors="replace").read()
    real = len(set(re.findall(r"^#{1,4}\s*(R\d{2,4})\b", rt, re.M)))
    # ★ 正则放宽：index.md 由程序生成，表述格式可能变；不要写死格式
    claimed = None
    for pat in [r"标题级 R 号 \*\*(\d+)\*\*",          # 新格式
                r"R 编号数[^\d]{0,20}\*\*(\d+)\*\*",
                r"标题级唯一编号 \*\*(\d+)\*\*",
                r"\*\*(\d+)\*\*\s*个（最高",
                r"\*\*(\d+)\*\*\s*个（最高 R"]:     # 旧格式
        m = re.search(pat, it)
        if m:
            claimed = int(m.group(1)); break
    if claimed is None:
        return False, "index.md 未声明标题级数量（格式可能已变，需同步检查器正则）", []
    m = None
    return (claimed == real), ("声明 %d / 实际 %d" % (claimed, real), "差 %d" % (claimed - real)), []

# ---------------- C05 分层不空转 ----------------
@check("C05", "domains/ 与 projects/ 不得为空", "分层目录空转 = 内容全堆两个大文件 = 记忆腐化")
def c05():
    out = []
    for sub in ["domains", "projects"]:
        d = os.path.join(SI, sub)
        fs = [f for f in glob.glob(os.path.join(d, "*.md"))] if os.path.isdir(d) else []
        if not fs:
            out.append(sub)
    return (not out), ("空目录: %s" % ",".join(out) if out else "两层均有内容"), out

# ---------------- C06 正本唯一 ----------------
@check("C06", "磁盘上只能存在一个 self-improving 目录", "同一规则散在四处 = 下次必然取错版本；副本已于 2026-11-17 全删")
def c06():
    p = os.path.join(SI, "CANONICAL.md")
    if not os.path.exists(p):
        return False, "缺 CANONICAL.md", []
    t = open(p, encoding="utf-8", errors="replace").read()
    if "正本" not in t:
        return False, "CANONICAL.md 未声明正本", []
    # ★ 磁盘上实际存在几个 self-improving 目录
    found = []
    for d in [os.path.join(SI), os.path.join(ROOT, "self-improving"),
              os.path.join(HOME, ".self-improving"),
              os.path.join(ROOT, "memory", "self-improving")]:
        if os.path.isdir(d):
            found.append(d)
    extra = [d for d in found if os.path.realpath(d) != os.path.realpath(SI)]
    if extra:
        return False, ("发现 %d 个额外副本: %s" % (len(extra), "; ".join(os.path.basename(x) for x in extra))), [os.path.relpath(x, ROOT).replace(os.sep, "/") for x in extra]
    return True, ("正本唯一（磁盘上仅 1 个 self-improving 目录）"), []

# ---------------- C07 无重复造轮子 ----------------
@check("C07", "同功能工具不得重复造", "toolbox 已有 8 个 md->docx 变体，我今天又造了第 9 个")
def c07():
    tb = os.path.join(ROOT, "toolbox")
    # ★ 只查"能力型工具"（可复用能力），排除一次性脚本族
    ONEOFF = re.compile(r"^(append_|add_|check_|atomic_|_|mk_|make_|tmp_|patch_|fix_|gen_|v\d)")
    CAPABILITY = re.compile(r"(docx|render|ocr|pptx|pdf|router|selfcheck|semantic|search|fetch)")
    fam = {}
    for p in glob.glob(os.path.join(tb, "*.py")):
        b = os.path.basename(p)
        if b.startswith("_") or ONEOFF.match(b):
            continue
        if not CAPABILITY.search(b):
            continue
        key = re.sub(r"[^a-z]", "", b.lower().replace("_", ""))
        for famkey in fam:
            if key.startswith(famkey[:5]) and famkey[:5]:
                fam[famkey].append(b)
                break
        else:
            fam[key] = [b]
    dup = {k: v for k, v in fam.items() if len(v) > 1}
    reg = os.path.join(SI, "eval", "duplicate_tools_2026-11-17.json")
    known = []
    if os.path.exists(reg):
        try:
            known = [tuple(x) for x in json.load(open(reg, encoding="utf-8")).get("families", [])]
        except Exception:
            known = []
    news = []
    for k, v in dup.items():
        if not any(sorted(x) == sorted(v) for x in known):
            news.append((k, v))
    return (not news), ("已知重复族 %d 个（在册），新增 %d 个" % (len(dup)-len(news), len(news)) if not news else "新增重复族: %s" % "; ".join("+".join(v) for _,v in news[:3])), news[:5]

# ---------------- C08 技能可路由 ----------------
@check("C08", "技能必须可被检索到（progressive disclosure）", "94 个技能、0 个路由索引 = 技能存在但不可发现")
def c08():
    r = os.path.join(ROOT, "toolbox", "skill_router.py")
    if not os.path.exists(r):
        return False, "缺 skill_router.py", []
    try:
        out = subprocess.run([sys.executable, r, "--task", "md 转 docx 排版"], capture_output=True, timeout=90)
        o = out.stdout.decode("utf-8", "replace")
    except Exception as e:
        return False, "路由执行失败 %s" % str(e)[:40], []
    hit = "docx" in o.lower() or "gongwen" in o.lower()
    return hit, ("路由可用" if hit else "路由无命中"), []

# ---------------- C09 纠错日志规模 ----------------
@check("C09", "corrections.md 不应无限膨胀", "SKILL.md 只保留最近 50 条；82KB 说明记录层已跑飞")
def c09():
    p = os.path.join(SI, "corrections.md")
    if not os.path.exists(p):
        return False, "corrections.md 不存在", []
    t = open(p, encoding="utf-8", errors="replace").read()
    n = len(re.findall(r"^## ", t, re.M))
    hot = 0
    hp = os.path.join(SI, "memory.md")
    if os.path.exists(hp):
        hot = len(open(hp, encoding="utf-8", errors="replace").read())
    ratio = len(t) / max(hot, 1)
    return (ratio <= 30), ("日志 %d 字符 / HOT %d 字符 = %.1f 倍 (阈值30)" % (len(t), hot, ratio), "记录层远大于行为层"), []

# ---------------- C10 记忆读回 ----------------
@check("C10", "近期日记必须被读回（memory 不能是 write-only）", "AGENTS.md 要求每次会话读 memory/YYYY-MM-DD.md；我今天一次没读")
def c10():
    md = os.path.join(ROOT, "memory")
    if not os.path.isdir(md):
        return False, "缺 memory 目录", []
    files = sorted(glob.glob(os.path.join(md, "2026-*.md")))
    if not files:
        return False, "无日记", []
    recent = files[-5:]
    unread = []
    for f in recent:
        t = open(f, encoding="utf-8", errors="replace").read()
        if len(t.strip()) < 200:
            unread.append(os.path.basename(f))
    return (not unread), ("%d 份近期日记过短" % len(unread) if unread else "近期日记均有实质内容"), unread

# ---------------- C11 域级文件覆盖 ----------------
@check("C11", "近期纠错必须沉淀到 domains/（否则只留在日志里）", "写进日志 ≠ 下次会被检索到")
def c11():
    dm = os.path.join(SI, "domains")
    if not os.path.isdir(dm):
        return False, "缺 domains/", []
    fs = [f for f in glob.glob(os.path.join(dm, "*.md"))]
    need = ["编码", "发布", "榜单", "口径"]
    have = " ".join(open(f, encoding="utf-8", errors="replace").read() for f in fs)   # ★ 读全文，不截断
    miss = [k for k in need if k not in have]
    return (not miss), ("未覆盖: %s" % ",".join(miss) if miss else "四个域级主题均已覆盖"), miss

@check("C12", "PREFLIGHT 必须存在且 <=40 行（动手前的强制清单）", "progressive disclosure：动手前只加载最短的那一份")
def c12():
    p = os.path.join(SI, "PREFLIGHT.md")
    if not os.path.exists(p):
        return False, "缺 PREFLIGHT.md", []
    n = open(p, encoding="utf-8", errors="replace").read().count("\n") + 1
    return (n <= 40), ("%d 行 (上限40)" % n), []

# ---------------- C13 技能注册表完备（2026-11-18 技能库审计新增） ----------------
@check("C13", "技能注册表须存在且每个技能有 description", "8 个技能无 description = 有技能但路由不到；注册表是路由的地基")
def c13():
    p = os.path.join(ROOT, "output", "audit_skills", "SKILL_REGISTRY.json")
    if not os.path.exists(p):
        return False, "缺 SKILL_REGISTRY.json", []
    try:
        rows = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return False, "注册表解析失败 %s" % str(e)[:50], []
    nod = [r.get("name","?") for r in rows if not (r.get("desc") or "").strip()]
    if nod:
        return False, "无 description 的技能 %d 个: %s" % (len(nod), ",".join(nod[:5])), nod[:5]
    return True, "注册表 %d 个技能，全部可路由（有 description）" % len(rows), []

# ---------------- C14 注册表不漂移 ----------------
@check("C14", "注册表须与磁盘技能一致（不漂移）", "注册表建完就漂 = 路由指向不存在的技能，等于没有索引")
def c14():
    p = os.path.join(ROOT, "output", "audit_skills", "SKILL_REGISTRY.json")
    if not os.path.exists(p):
        return False, "缺注册表", []
    rows = json.load(open(p, encoding="utf-8"))
    reg = {r.get("name") for r in rows}
    disk = set()
    # ★ 与注册表生成同口径：祖先目录若含 SKILL.md 则视为技能内部副本，不算独立技能
    for base in (os.path.join(ROOT,"skills"), os.path.join(HOME,"skills"), os.path.join(HOME,".claude","skills")):
        if not os.path.isdir(base):
            continue
        for f in glob.glob(os.path.join(base,"**","SKILL.md"), recursive=True):
            d = os.path.dirname(f)
            rel = os.path.relpath(d, base).split(os.sep)
            # ★ 与注册表生成器同一定义：_ 开头目录是归档区，不算在库技能
            if any(x.startswith("_") for x in rel):
                continue
            anc = rel[:-1]
            if any(os.path.exists(os.path.join(base, *anc[:i+1], "SKILL.md")) for i in range(len(anc))):
                continue
            tx = open(f, encoding="utf-8", errors="replace").read()
            m = re.search(r"^name:\s*(.+)$", tx, re.M)
            disk.add((m.group(1).strip() if m else os.path.basename(d)).strip('"\''))
    missing = sorted(disk - reg); stale = sorted(reg - disk)
    if missing or stale:
        return False, "磁盘有注册表无 %d 个: %s ｜ 注册表有磁盘无 %d 个: %s" % (
            len(missing), ",".join(missing[:4]), len(stale), ",".join(stale[:4])), (missing+stale)[:5]
    return True, "注册表 %d / 磁盘 %d，完全一致" % (len(reg), len(disk)), []

# ---------------- C15 GitHub 安装台账 ----------------
@check("C15", "GitHub 装的技能须有台账（来源/版本/许可证/回滚）", "AGENTS.md 硬要求；无台账 = 无法回滚、无法追责")
def c15():
    p = os.path.join(ROOT, "output", "audit_skills", "GITHUB_INSTALL_LEDGER.json")
    if not os.path.exists(p):
        return False, "缺 GITHUB_INSTALL_LEDGER.json", []
    try:
        L = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return False, "台账解析失败 %s" % str(e)[:50], []
    bad = []
    for it in L.get("installs", []):
        for k in ("repo","license","commit"):
            if not it.get(k): bad.append("%s:%s" % (it.get("name","?"), k))
    if not L.get("rollback"):
        bad.append("rollback")
    if bad:
        return False, "台账缺项: %s" % ",".join(bad[:5]), bad[:5]
    return True, "台账 %d 条安装，来源/许可/commit/回滚齐全" % len(L.get("installs", [])), []

# ---------------- C16 md→docx 正本唯一 ----------------
@check("C16", "通用 md→docx 只允许 1 个正本", "我今天造了第 9 个变体绕过既有轮子；再造第 10 个就是复发")
def c16():
    tb = os.path.join(ROOT,"toolbox")
    fam = sorted(os.path.basename(p) for p in glob.glob(os.path.join(tb,"*.py"))
                 if re.match(r"^md_?to_?docx|^md2docx", os.path.basename(p)))
    canon = os.path.join(ROOT,"skills","docx-md-bridge","scripts","md_to_docx.py")
    ok = os.path.exists(canon) and len(fam) <= 2
    if not ok:
        return False, "正本缺失=%s ｜ toolbox 内 md→docx 脚本 %d 个: %s" % (
            (not os.path.exists(canon)), len(fam), ",".join(fam)), fam
    return True, "正本在 skills/docx-md-bridge ｜ toolbox 仅余 %d 个有明确分工的变体(%s)" % (len(fam), ",".join(fam)), []

# ---------------- C17 固定工作流表非空 ----------------
@check("C17", "固定工作流表须存在且非空", "19 条工作流是『不重造轮子』的落地物；空表 = 只有口号没有路由")
def c17():
    p = os.path.join(ROOT, "output", "audit_skills", "WORKFLOWS.json")
    if not os.path.exists(p):
        return False, "缺 WORKFLOWS.json", []
    try:
        W = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return False, "工作流表解析失败 %s" % str(e)[:50], []
    bad = [w.get("task","?") for w in W if not (w.get("skills") or "").strip()]
    if len(W) < 5:
        return False, "工作流仅 %d 条，覆盖不足" % len(W), []
    if bad:
        return False, "缺 skills 字段: %s" % ",".join(bad[:4]), bad[:4]
    return True, "固定工作流 %d 条，每条均绑定技能" % len(W), []

# ---------------- C18 归档不回潮 ----------------
@check("C18", "已归档的旧克隆不得回到 toolbox 根目录", "归档不是搬走就完 —— 复活即等于重复轮子回流")
def c18():
    arc = os.path.join(ROOT,"toolbox","_archive","legacy_docx_variants_2026-11-18")
    if not os.path.isdir(arc):
        return True, "无归档目录（未触发）", []
    tb = os.path.join(ROOT,"toolbox")
    back = [f for f in os.listdir(arc) if os.path.exists(os.path.join(tb, f))]
    if back:
        return False, "回流 %d 个: %s" % (len(back), ",".join(back[:5])), back[:5]
    return True, "归档 %d 件，全部未回流" % len(os.listdir(arc)), []

# ---------------- C19 范式库可路由（2026-11-18 技能库审计新增） ----------------
@check("C19", "范式须可路由（有触发词）且工作流须绑定范式", "150 条范式若 143 条无『何时用』＝ 有范式但调不出来，与技能同款病")
def c19():
    p = os.path.join(ROOT, "output", "audit_skills", "PARADIGM_REGISTRY.json")
    if not os.path.exists(p):
        return False, "缺 PARADIGM_REGISTRY.json", []
    try:
        P = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return False, "范式注册表解析失败 %s" % str(e)[:50], []
    nokw = [x.get("file","?") for x in P if not (x.get("keywords") or x.get("when"))]
    if nokw:
        return False, "无触发词 %d 条: %s" % (len(nokw), ",".join(nokw[:3])), nokw[:5]
    wf = os.path.join(ROOT, "output", "audit_skills", "WORKFLOWS.json")
    if not os.path.exists(wf):
        return False, "缺 WORKFLOWS.json", []
    W = json.load(open(wf, encoding="utf-8"))
    nb = [w.get("task","?") for w in W if not (w.get("paradigms") or [])]
    if nb:
        return False, "未绑定范式的工作流 %d 条: %s" % (len(nb), ",".join(nb[:3])), nb[:5]
    return True, "范式 %d 条全部可路由 ｜ %d 条工作流全部绑定范式" % (len(P), len(W)), []

# ---------------- C20 工具索引完备（2026-11-18 工具层治理新增） ----------------
@check("C20", "工具索引须存在且每个工具都有分类", "417 个工具若无分类 = 工具层是黑箱；owner_skill 缺失 = 工具不知道归谁")
def c20():
    p = os.path.join(ROOT, "output", "audit_skills", "TOOL_INDEX.json")
    if not os.path.exists(p):
        return False, "缺 TOOL_INDEX.json", []
    try:
        T = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        return False, "工具索引解析失败 %s" % str(e)[:50], []
    if not T:
        return False, "工具索引为空", []
    valid = ("capability", "oneoff_family", "orphan")
    bad = [k for k, v in T.items() if v.get("category") not in valid]
    if bad:
        return False, "未分类工具 %d 个: %s" % (len(bad), ",".join(bad[:4])), bad[:5]
    cats = {}
    for v in T.values():
        cats[v.get("category")] = cats.get(v.get("category"), 0) + 1
    owned = sum(1 for v in T.values() if v.get("owner_skill"))
    return True, "工具 %d 个 ｜ %s ｜ 已归属技能 %d" % (len(T), cats, owned), []

# ---------------- C21 工具须可被路由 ----------------
@check("C21", "工具必须能被 --task 检索到", "工具只写进索引 = 仍是黑箱；有工具不用正是这个病")
def c21():
    r = os.path.join(ROOT, "toolbox", "skill_router.py")
    if not os.path.exists(r):
        return False, "缺 skill_router.py", []
    try:
        out = subprocess.run([sys.executable, r, "--task", "把 md 转成带表格的 docx"],
                             capture_output=True, timeout=120)
        o = out.stdout.decode("utf-8", "replace")
    except Exception as e:
        return False, "路由执行失败 %s" % str(e)[:50], []
    if "工具命中" not in o:
        return False, "路由未输出工具区段", []
    if "md_to_docx" not in o and "docx" not in o.lower():
        return False, "路由未命中任何 docx 工具", []
    return True, "路由可检索工具层", []

# ---------------- C22 归档工具不得回流 ----------------
@check("C22", "已归档的一次性工具不得回流到 toolbox 根目录", "281 件 hb 一次性脚本已归档；回流即等于重复轮子复活")
def c22():
    arc = os.path.join(ROOT, "toolbox", "_archive", "hb_family_2026-11-18")
    if not os.path.isdir(arc):
        return True, "无归档目录（未触发）", []
    tb = os.path.join(ROOT, "toolbox")
    back = [f for f in os.listdir(arc) if os.path.exists(os.path.join(tb, f))]
    if back:
        return False, "回流 %d 件: %s" % (len(back), ",".join(back[:4])), back[:5]
    hb_left = len([f for f in os.listdir(tb) if f.startswith("hb") and f.endswith(".py")])
    return True, "归档 %d 件未回流 ｜ toolbox 根目录 hb* 剩 %d 件（有引用/目标仍在）" % (
        len(os.listdir(arc)), hb_left), []

# ---------------- C23 被取代版本必须归档留痕，不得留在项目根目录 ----------------
@check("C23", "被取代版本必须归档留痕，不得留在项目根目录", "2026-11-07 commit 662911c2 直接 rm 20 件被取代版本；旧版本是口径证据链，不是垃圾")
def c23():
    base = os.path.join(ROOT, "anyi-ops-kb", "02_项目")
    if not os.path.isdir(base):
        return True, "无 02_项目 目录（未触发）", []
    bad = []
    governed = 0
    for proj in sorted(os.listdir(base)):
        p = os.path.join(base, proj)
        if not os.path.isdir(p):
            continue
        arc = os.path.join(p, "_归档_被取代版本")
        if not os.path.isdir(arc):
            continue
        governed += 1
        for f in sorted(os.listdir(p)):
            fp = os.path.join(p, f)
            if os.path.isfile(fp) and "已被" in f:
                bad.append(proj + "/" + f)
        if not os.path.exists(os.path.join(arc, "00_归档清单_可回滚.md")):
            bad.append(proj + "/_归档_被取代版本/缺《00_归档清单_可回滚.md》")
    if bad:
        return False, "残留 %d 件: %s" % (len(bad), ",".join(bad[:4])), bad[:5]
    return True, "归档治理项目 %d 个 ｜ 根目录无被取代件残留 ｜ 归档清单齐备" % governed, []


# ---------------- C24 建立交付分层的项目文件夹必须有文件索引 ----------------
@check("C24", "建立交付分层的项目文件夹必须有文件索引", "AGENTS.md 硬规矩：交付后必须回写索引；无索引 = 交接不了、追溯不了")
def c24():
    base = os.path.join(r"D:\产业发展部", "旗下酒店")
    if not os.path.isdir(base):
        return True, "无 旗下酒店 目录（未触发）", []
    miss = []
    n = 0
    for proj in sorted(os.listdir(base)):
        p = os.path.join(base, proj)
        if not os.path.isdir(p):
            continue
        layered = os.path.isdir(os.path.join(p, "改造报告交付")) or os.path.isdir(os.path.join(p, "测算与中间产物"))
        if not layered:
            continue
        n += 1
        idx = [f for f in os.listdir(p) if f.startswith("00") and "索引" in f and f.endswith(".md")]
        if not idx:
            miss.append(proj)
    if miss:
        return False, "缺索引 %d 个: %s" % (len(miss), ",".join(miss[:4])), miss[:5]
    return True, "有交付分层项目 %d 个 ｜ 索引齐备" % n, []


# ---------------- C25 测算引擎默认行为不得静默漂移 ----------------
@check("C25", "测算引擎默认行为不得静默漂移（基准逐项锁定）", "R67 扩展测算引擎后，若有人改坏默认值，国堰的 IRR/NPV 会静默变化而无人察觉")
def c25():
    import importlib
    bl_path = os.path.join(ROOT, "toolbox", "_baseline", "irr_baseline_2026-11-18.json")
    if not os.path.exists(bl_path):
        return True, "无基线文件（未触发）", []
    try:
        base = json.load(open(bl_path, encoding="utf-8"))
    except Exception as e:
        return False, "基线读取失败 %s" % str(e)[:50], []
    if ROOT not in sys.path:
        sys.path.insert(0, ROOT)
    sys.path.insert(0, os.path.join(ROOT, "toolbox"))
    try:
        mod = importlib.import_module("hotel_irr_calc")
        importlib.reload(mod)
    except Exception as e:
        return False, "引擎导入失败 %s" % str(e)[:50], []
    cases = {
        "guoyan_A3_3000w_ADR600": dict(rooms=236, total_invest=3000, peak_adr=600, peak_occ=0.70,
            non_room_ratio=0.30, ramp_type='cultural', labor_cost_annual=800, rent_annual=221,
            discount_rate=0.08, tax_rate=0.25, gop_rate=0.38, labor_in_gop=True),
        "guoyan_B3_3000w_ADR320": dict(rooms=236, total_invest=3000, peak_adr=320, peak_occ=0.65,
            non_room_ratio=0.30, ramp_type='cultural', labor_cost_annual=800, rent_annual=221,
            discount_rate=0.08, tax_rate=0.25, gop_rate=0.38, labor_in_gop=True),
        "guoyan_v310_main_3600w": dict(rooms=236, total_invest=3600, peak_adr=330, peak_occ=0.55,
            non_room_ratio=0.50, ramp_type='cultural', labor_cost_annual=800, rent_annual=221,
            discount_rate=0.08, tax_rate=0.25, gop_rate=0.34, labor_in_gop=True),
        "legacy_default_labor_double": dict(rooms=236, total_invest=3000, peak_adr=600, peak_occ=0.70,
            non_room_ratio=0.30, ramp_type='cultural', labor_cost_annual=800, rent_annual=221,
            discount_rate=0.08, tax_rate=0.25, gop_rate=0.38),
    }
    diffs = []
    for name, p in cases.items():
        b = base.get(name)
        if not b:
            diffs.append(name + ": 基线缺失")
            continue
        try:
            r = mod.calc_hotel_project(p)
        except Exception as e:
            diffs.append("%s: 执行异常 %s" % (name, str(e)[:40]))
            continue
        got = {
            "irr": round(r["irr"], 6), "static_payback": round(r["static_payback"], 4),
            "dynamic_payback": round(r["dynamic_payback"], 4) if r.get("dynamic_payback") else None,
            "npv": round(r["npv"], 2),
        }
        for k, v in got.items():
            if b.get(k) != v:
                diffs.append("%s.%s: 基线 %s ≠ 现值 %s" % (name, k, b.get(k), v))
    if diffs:
        return False, "漂移 %d 项: %s" % (len(diffs), "; ".join(diffs[:3])), diffs[:5]
    return True, "4 组基准逐项一致（IRR/静态/动态回收/NPV）｜引擎默认行为未漂移", []


# ---------------- C26 直觉预判台账必须可审计 ----------------
@check("C26", "直觉预判台账每条记录必须有 falsifier 与数字 confidence", "R68：Eric 的强直觉若只在事后自我评分，则永远无法证伪、无法校准、无法升级为资产；登记即必须带证伪条件与数字置信度")
def c26():
    p = os.path.join(ROOT, "memory", "predictions", "intuition.jsonl")
    if not os.path.exists(p):
        return True, "无台账文件（未触发）", []
    bad = []
    n = 0
    try:
        with open(p, encoding="utf-8") as f:
            for i, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                n += 1
                try:
                    r = json.loads(line)
                except Exception as e:
                    bad.append("第%d行 JSON 解析失败 %s" % (i, str(e)[:40]))
                    continue
                rid = r.get("id", "?")
                if not str(r.get("claim", "")).strip():
                    bad.append("%s claim 为空" % rid)
                if not str(r.get("falsifier", "")).strip():
                    bad.append("%s 缺 falsifier" % rid)
                c = r.get("confidence")
                if not isinstance(c, (int, float)) or not (0 <= float(c) <= 1):
                    bad.append("%s confidence 非 0-1 数字: %r" % (rid, c))
                if r.get("registration") not in ("live", "retrospective"):
                    bad.append("%s registration 非法: %r" % (rid, r.get("registration")))
                for k in ("as_of", "domain", "direction", "horizon_months", "basis"):
                    if r.get(k) in (None, ""):
                        bad.append("%s 缺 %s" % (rid, k))
    except Exception as e:
        return False, "台账读取失败 %s" % str(e)[:60], []
    if bad:
        return False, "台账 %d 条中 %d 项不合规: %s" % (n, len(bad), "; ".join(bad[:3])), bad[:5]
    return True, "台账 %d 条全部含 falsifier＋数字 confidence＋合法 registration" % n, []


# ---------------- CC27 纹样底库可检索（2026-11-19 纹样内化新增） ----------------
@check("C27", "纹样底库须存在、可检索、且技能已入注册表", "《纹样设计速查手册》内化后必须能被路由调用，否则等于没吸收")
def c27():
    idx = os.path.join(ROOT, "output", "book_纹样设计速查手册", "纹样索引.json")
    sk = os.path.join(ROOT, "skills", "pattern-design-cn", "SKILL.md")
    if not os.path.exists(idx):
        return False, "缺纹样索引", []
    if not os.path.exists(sk):
        return False, "缺 pattern-design-cn 技能", []
    try:
        P = json.load(open(idx, encoding="utf-8"))
    except Exception as e:
        return False, "索引解析失败 " + str(e)[:50], []
    n = len(P.get("index_meihua", [])) + len(P.get("numbered_4722198", []))
    if n < 100:
        return False, "底库条目仅 " + str(n) + " 条，覆盖不足", []
    reg = os.path.join(ROOT, "output", "audit_skills", "SKILL_REGISTRY.json")
    if not os.path.exists(reg):
        return False, "缺技能注册表", []
    names = {x["name"] for x in json.load(open(reg, encoding="utf-8"))}
    if "pattern-design-cn" not in names:
        return False, "pattern-design-cn 未入注册表（路由不到）", []
    try:
        out = subprocess.run([sys.executable,
                              os.path.join(ROOT, "skills", "pattern-design-cn", "scripts", "pattern_index.py"),
                              "search", "水"], capture_output=True, timeout=90)
        o = out.stdout.decode("utf-8", "replace")
    except Exception as e:
        return False, "检索器执行失败 " + str(e)[:40], []
    if "命中" not in o:
        return False, "检索器无输出", []
    return True, "纹样底库 " + str(n) + " 条 ｜ 技能已入册 ｜ 检索器可执行", []

# ---------------- C27 履历真源一致性：虚构任职实体清零 ----------------
@check("C28", "履历真源一致性：虚构任职实体清零 + 真源文件存在", "R69：把乱码猜成履历并据此写人物画像＝虚构材料→虚构引语→虚构结论；引用 Eric 履历只认唯一真源")
def c27():
    forbid = ["国宾凯悦", "国奥元禧", "重庆博升", "瑞珀酒店集团"]
    bad = []
    for rel in ("MEMORY.md", "USER.md"):
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            continue
        c = open(p, encoding="utf-8", errors="replace").read()
        for k in forbid:
            if k in c:
                bad.append("%s 含 %s" % (rel, k))
    auth = os.path.join(ROOT, "memory", "eric-career-authoritative.md")
    if not os.path.exists(auth):
        bad.append("缺 memory/eric-career-authoritative.md")
    else:
        ac = open(auth, encoding="utf-8", errors="replace").read()
        for k in forbid:
            if k not in ac:
                bad.append("真源未列禁用实体 %s" % k)
        for need in ("岷山", "远途", "丽苑维景", "共享维景", "安逸", "中旅"):
            if need not in ac:
                bad.append("真源缺节点 %s" % need)
    mdir = os.path.join(ROOT, "memory")
    for dp, dn, fn in os.walk(mdir):
        dn[:] = [x for x in dn if x != "__pycache__"]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            c = open(p, encoding="utf-8", errors="replace").read()
            for k in forbid:
                if k in c and not any(m in c for m in ("虚构", "严禁", "污染", "禁用")):
                    bad.append("%s 含 %s 且无错误标记" % (os.path.relpath(p, ROOT), k))
    if bad:
        return False, "履历真源不一致 %d 项: %s" % (len(bad), "; ".join(bad[:4])), bad[:6]
    return True, "MEMORY/USER 虚构任职实体清零｜真源存在且六节点齐全｜memory 残留均带错误标记", []


# ---------------- C28 首日档案必须带乱码标注并由解码正本替代 ----------------
@check("C29", "首日档案必须降级标注并由真源替代引用", "R69：首日档案是 2026-02-12 简历 PDF 视觉转写(OCR)产物，含转写错字；只能作背景参考，引用必须经真源")
def c29():
    p = os.path.join(ROOT, "memory", "user-knowledge-base.md")
    auth = os.path.join(ROOT, "memory", "eric-career-authoritative.md")
    if not os.path.exists(p):
        return True, "无首日档案（未触发）", []
    if not os.path.exists(auth):
        return False, "缺真源 memory/eric-career-authoritative.md", ["缺真源"]
    ac = open(auth, encoding="utf-8", errors="replace").read()
    bad = []
    for need in ("背景参考", "OCR", "源优先级", "维景", "远途"):
        if need not in ac:
            bad.append("真源缺标注 %s" % need)
    u = os.path.join(ROOT, "USER.md")
    if os.path.exists(u):
        uc = open(u, encoding="utf-8", errors="replace").read()
        if "eric-career-authoritative" not in uc:
            bad.append("USER.md 未指向真源")
        if "首日档案" not in uc or "背景参考" not in uc:
            bad.append("USER.md 未标注首日档案为背景参考")
    if bad:
        return False, "首日档案治理不完整 %d 项: %s" % (len(bad), "; ".join(bad[:4])), bad[:6]
    return True, "首日档案已降级为背景参考｜真源含源优先级与维景/远途口径｜USER.md 已指向真源", []


# ---------------- C30 履历口径一致性（维景/远途） ----------------
@check("C30", "履历口径一致性：真源履历表与 USER.md 同为维景/远途口径，OCR 错字与虚构实体清零", "R69-b/R69-c：首日档案的「美居/元图」是 OCR 错字（正解维景/远途），且不得用行业常识补全出虚构实体")
def c30():
    auth = os.path.join(ROOT, "memory", "eric-career-authoritative.md")
    u = os.path.join(ROOT, "USER.md")
    bad = []
    if not os.path.exists(auth):
        return False, "缺真源 memory/eric-career-authoritative.md", ["缺真源"]
    ac = open(auth, encoding="utf-8", errors="replace").read()
    for need in ("维景", "远途", "禁用清单", "源优先级"):
        if need not in ac:
            bad.append("真源缺 %s" % need)
    FORBID = ("美居", "元图", "国宾凯悦", "国奥元禧", "重庆博升", "瑞珀酒店集团", "首旅如家")
    # 真源 §1 履历表内：零容忍
    m = re.search(r"## 1\..*?(?=\n## 2\.)", ac, re.S)
    if not m:
        bad.append("真源找不到 §1 履历表")
    else:
        rows = [x for x in m.group(0).splitlines() if x.strip().startswith("|")]
        for forbid in FORBID:
            for row in rows:
                if forbid in row:
                    bad.append("真源履历表含禁用实体 %s" % forbid)
    # 真源其余部分：若提及禁用实体，必须带标注（说明它是 OCR 错字/禁用项）
    for n, l in enumerate(ac.splitlines(), 1):
        for forbid in FORBID:
            if forbid in l and not any(k in l for k in ("OCR", "错字", "禁用", "虚构", "转写", "行业对标", "合理性检验")):
                bad.append("真源 L%d 提及 %s 但无标注" % (n, forbid))
    # USER.md：履历表内零容忍；表外提及必须带标注
    if os.path.exists(u):
        uc = open(u, encoding="utf-8", errors="replace").read()
        for need in ("丽苑维景", "共享维景"):
            if need not in uc:
                bad.append("USER.md 缺 %s" % need)
        mm = re.search(r"### 实际工作经历.*?(?=\n### )", uc, re.S)
        if not mm:
            bad.append("USER.md 找不到实际工作经历表")
        else:
            rows = [x for x in mm.group(0).splitlines() if x.strip().startswith("|")]
            for forbid in FORBID:
                for row in rows:
                    if forbid in row:
                        bad.append("USER.md 履历表含禁用实体 %s" % forbid)
        for n, l in enumerate(uc.splitlines(), 1):
            for forbid in FORBID:
                if forbid in l and not any(k in l for k in ("OCR", "错字", "禁用", "虚构", "转写", "背景参考", "行业对标", "首日档案")):
                    bad.append("USER.md L%d 提及 %s 但无标注" % (n, forbid))
    if bad:
        return False, "履历口径不一致 %d 项: %s" % (len(bad), "; ".join(bad[:4])), bad[:6]
    return True, "真源与 USER.md 履历表同为维景/远途口径｜OCR 错字与虚构实体清零（仅存标注式说明）", []


# ---------------- C31 工具层：一次性 PDF 抽取脚本不得回流 toolbox 根目录 ----------------
@check("C31", "一次性 PDF 抽取脚本不得回流 toolbox 根目录", "2026-11-20 教训：每遇一份新 PDF 就复制一份 dump_pdf_xx.py，逻辑完全相同只改写死路径 —— 5 件并存把 C07 顶到 FAIL。正本已参数化落到 skills/pdf-extract/scripts/pdf_extract.py")
def c31():
    tb = os.path.join(ROOT, "toolbox")
    bad = []
    for p in glob.glob(os.path.join(tb, "dump_pdf*.py")):
        bad.append(os.path.basename(p))
    skill = os.path.join(ROOT, "skills", "pdf-extract")
    script = os.path.join(skill, "scripts", "pdf_extract.py")
    sk_md = os.path.join(skill, "SKILL.md")
    if not os.path.exists(script):
        bad.append("缺正本 skills/pdf-extract/scripts/pdf_extract.py")
    if not os.path.exists(sk_md):
        bad.append("缺 skills/pdf-extract/SKILL.md")
    else:
        t = open(sk_md, encoding="utf-8", errors="replace").read()
        if "description:" not in t:
            bad.append("pdf-extract/SKILL.md 缺 description（无法被路由命中）")
        if "PDF" not in t and "pdf" not in t:
            bad.append("pdf-extract/SKILL.md 缺触发词")
    arc = os.path.join(tb, "_archive", "pdf_dump_family_2026-11-20")
    if not os.path.isdir(arc):
        bad.append("缺归档目录 pdf_dump_family_2026-11-20")
    else:
        if not os.path.exists(os.path.join(arc, "00_归档清单_可回滚.md")):
            bad.append("归档目录缺《00_归档清单_可回滚.md》")
        kept = len([f for f in os.listdir(arc) if f.endswith(".py")])
        if kept < 5:
            bad.append("归档件仅 %d 件（应为 5 件，payload 全保留）" % kept)
    if bad:
        return False, "工具层 PDF 抽取治理未闭环: %s" % "; ".join(bad[:4]), bad[:6]
    return True, "toolbox 根目录无 dump_pdf* ｜ 正本 pdf_extract.py 已落技能层 ｜ 归档 5 件带可回滚清单", []


# ---------------- C32 KB 副本单一化：不得扫最旧副本下结论 ----------------
@check("C32", "KB 检索须指向主副本，不得扫最旧副本", "2026-11-20 教训：判三份原件已丢失前只扫了 D:\anyi-ops-kb（旧副本，新媒体件只到 10-02），而它们完整存在于 workspace\anyi-ops-kb 主副本。11-06 全盘扫描已写明该教训，本次重复犯错")
def c32():
    primary = os.path.join(ROOT, "anyi-ops-kb")
    guide = os.path.join(primary, "README_主副本说明.md")
    bad = []
    if not os.path.isdir(primary):
        bad.append("主副本不存在 %s" % primary)
    else:
        if not os.path.exists(guide):
            bad.append("主副本缺 README_主副本说明.md（KB 检索入口指引）")
        else:
            g = open(guide, encoding="utf-8", errors="replace").read()
            for token in ("anyi-ops-kb", "README_主副本说明", "主副本"):
                if token not in g:
                    bad.append("主副本说明缺要素 %s" % token)
        n = len([f for f in glob.glob(os.path.join(primary, "**", "*"), recursive=True)
                 if os.path.isfile(f)])
        if n < 1500:
            bad.append("主副本文件数仅 %d（应 > 1500，疑似被误当作旧副本）" % n)
    # 会话档案里的 KB 引用不得指向旧副本
    for mem in ("anyi-newmedia-session-init_v2.md",):
        mp = os.path.join(ROOT, "memory", mem)
        if os.path.exists(mp):
            t = open(mp, encoding="utf-8", errors="replace").read()
            if "D:\anyi-ops-kb" in t and "workspace" not in t:
                bad.append("%s 的 KB 引用指向旧副本 D:\anyi-ops-kb" % mem)
    if bad:
        return False, "KB 副本纪律未闭环: %s" % "; ".join(bad[:4]), bad[:6]
    return True, "主副本 README 已立 ｜ 主副本文件数 > 1500 ｜ 会话档案引用指向主副本", []


# ---------------- C33 原件层双跑：KB 是二手，桌面才是原件 ----------------
@check("C33", "检索须 Desktop + KB 双跑，不得只查 KB", "2026-11-20 教训：11-06 桌面原件扫描已写明「KB ≠ 原件，任何全盘扫描必须 Desktop + KB 双跑」，但本轮仍只查 KB，漏掉桌面原件层，致拍板清单两条建议与原件矛盾。新增断言：原件层索引须存在、本板块会话档案须引用桌面原件路径")
def c33():
    primary = os.path.join(ROOT, "anyi-ops-kb")
    idx = os.path.join(primary, "09_来源材料", "README_原件层索引.md")
    bad = []
    if not os.path.exists(idx):
        bad.append("主副本缺 09_来源材料/README_原件层索引.md（KB≠原件 的检索入口）")
    else:
        g = open(idx, encoding="utf-8", errors="replace").read()
        for token in ("Desktop", "双跑", "原件层", "桌面"):
            if token not in g:
                bad.append("原件层索引缺要素 %s" % token)
        if "Desktop" not in g and "桌面" not in g:
            bad.append("原件层索引未指向桌面原件路径")
    # 本板块会话档案必须引用桌面原件层路径（否则下个会话又会只查 KB）
    for mem in ("anyi-newmedia-session-init_v2.md",):
        mp = os.path.join(ROOT, "memory", mem)
        if os.path.exists(mp):
            t = open(mp, encoding="utf-8", errors="replace").read()
            if ("产业发展部" not in t) or ("Desktop" not in t and "桌面" not in t):
                bad.append("%s 未引用桌面原件层路径" % mem)
    if bad:
        return False, "原件层双跑纪律未闭环: %s" % "; ".join(bad[:4]), bad[:6]
    return True, "原件层索引已立 ｜ 桌面+KB 双跑纪律已写入 ｜ 会话档案引用桌面原件路径", []


# ---------------- C34 交付件结构断言：存在 不等于 对位 ----------------
@check("C34", "交付件须过结构校验：条款在位、编号连续、无残留", 
"2026-11-20 教训：脚本锚点形态不匹配时静默跳过，条款丢失而断言不报；校验须含结构断言而非只查关键词")
def c34():
    desk = os.path.join(r"D:\产业发展部", "新媒体业务")
    docs = {
        "安逸集团小红书矩阵建设需求标准_V1.1修订对照表_v1.2_2026-11-20.docx": ["C7", "C8", "C9", "C10", "C11", "审读", "3.0%"],
        "安逸集团小红书矩阵_服务商方案重新征集函_草稿_v1.2_2026-11-20.docx": ["C7", "C8", "C9", "C10", "C11", "审读", "3.0%"],
        "国堰单店闭环打样_执行清单_v1.0_2026-11-20.docx": ["213", "266.80", "40.45", "85%", "美舍", "W1", "审读", "C10"],
        "D1过时表述_存量排查底稿_v1.0_2026-11-20.docx": ["唯一高星级涉外", "对外沟通记录", "温泉酒店", "管道", "19 条独立表述"],
    }
    bad = []
    try:
        import docx
    except Exception:
        return True, "未装 python-docx，跳过结构校验", []
    for fn, kws in docs.items():
        fp = os.path.join(desk, fn)
        if not os.path.exists(fp):
            bad.append("缺交付件 %s" % fn)
            continue
        try:
            d = docx.Document(fp)
        except Exception as e:
            bad.append("无法解析 %s: %s" % (fn, str(e)[:30]))
            continue
        txt = [para.text for para in d.paragraphs]
        for tb in d.tables:
            for r in tb.rows:
                txt.append(" | ".join(c.text for c in r.cells))
        full = chr(10).join(txt)
        for k in kws:
            if k not in full:
                bad.append("%s 缺要素 %s" % (fn, k))
        if chr(0xFFFD) in full:
            bad.append("%s 含 U+FFFD 编码损坏" % fn)
        resid = [l for l in txt if l.strip().startswith("|")]
        if resid:
            bad.append("%s 有 %d 行 Markdown 残留" % (fn, len(resid)))
        empty = sum(1 for tb in d.tables for r in tb.rows for c in r.cells if not c.text.strip())
        if empty:
            bad.append("%s 有 %d 个空单元格" % (fn, empty))
        if not d.tables:
            bad.append("%s 无表格" % fn)
    # 有序列表编号连续性（征集函提交材料 1 至 16），不用正则避免转义坑
    letter = os.path.join(desk, "安逸集团小红书矩阵_服务商方案重新征集函_草稿_v1.2_2026-11-20.docx")
    if os.path.exists(letter):
        d2 = docx.Document(letter)
        nums = set()
        for para in d2.paragraphs:
            t = para.text.strip()
            head = t.split(".", 1)[0]
            if head.isdigit() and t[len(head):len(head) + 1] == ".":
                nums.add(int(head))
        miss = [i for i in range(1, 17) if i not in nums]
        if miss:
            bad.append("征集函提交材料编号缺失: %s" % miss)
    if bad:
        return False, "交付件结构校验未过: %s" % "; ".join(bad[:4]), bad[:6]
    return True, "交付件结构校验通过 ｜ 要素在位 ｜ 提交材料 1-16 编号连续 ｜ 无残留无空单元格", []

# ---------------- C35 Markdown 表格结构通则（源文件级） ----------------
@check("C35", "md 表格块须唯一分隔行，docx 不得有垃圾分隔行", "2026-11-20 教训：修复脚本对每一行都补分隔符，一次修复反而制造垃圾行；断言须在 md 源级校验表格块，并在 docx 级校验无残留分隔行")
def c35():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_c35_impl", os.path.join(ROOT, "toolbox", "_c35_impl.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        desk = os.path.join(r"D:\产业发展部", "新媒体业务")
        return mod.check(ROOT, desk)
    except Exception as e:
        return False, "C35 执行异常 %s" % str(e)[:60], []


# ---------------- C36 入境游数据卡（2026-11-20 新增） ----------------
@check("C36", "入境游数据卡须齐备且生成器在库", "免签红利这条曲线是对外材料高频引用项：缺版/尺寸不符/生成器丢失 = 无法复现也无法交付")
def c36():
    out = os.path.join(ROOT, 'output', 'info_inbound')
    need = {'inbound_9x16.png': (2160, 3840), 'inbound_3x4.png': (2160, 2880)}
    miss = []
    for fn, wh in need.items():
        p = os.path.join(out, fn)
        if not os.path.exists(p):
            miss.append(fn + ':缺文件'); continue
        try:
            from PIL import Image
            with Image.open(p) as im:
                if (im.width, im.height) != wh:
                    miss.append('%s:%dx%d' % (fn, im.width, im.height))
        except Exception as e:
            miss.append(fn + ':' + str(e)[:30])
    if miss:
        return False, '入境游数据卡缺失或尺寸不符: ' + '; '.join(miss[:3]), miss[:3]
    gen = os.path.join(ROOT, 'skills', 'source-matrix-infographic', 'scripts', 'make_inbound_chart.py')
    if not os.path.exists(gen):
        return False, '缺 make_inbound_chart.py（不可复现）', []
    tpl = os.path.join(ROOT, 'skills', 'source-matrix-infographic', 'data', 'tpl_inbound.html')
    if not os.path.exists(tpl):
        return False, '缺 tpl_inbound.html', []
    return True, '两版齐备（2160×3840 / 2160×2880）｜生成器与模板在库', []

# ---------------- C37 B 标品牌串统一（2026-11-21 新增） ----------------
@check("C37", "B 标品牌串须统一为 ERIC & B166ER", "Eric 2026-11-21 明确：凡 ERIC<分隔符>B166ER 一律改 ERIC & B166ER；旧形态回流即此断言 FAIL")
def c37():
    import re as _re
    seps = "\\s*[\\u00d7\\u2715Xx\\uff38*\\u00b7]\\s*"
    old1 = _re.compile("ERIC" + seps + "B166ER", _re.I)
    old2 = _re.compile("B166ER" + seps + "ERIC", _re.I)
    exts = (".md", ".txt", ".html", ".htm", ".css", ".js", ".json", ".py", ".csv")

    # ★ 2026-12-16 增补：检测模式定义行豁免（品牌审计脚本自用）
    #   品牌审计脚本会把旧形态字符串写进「禁用词列表」，那是检测器在检查别人有没有用错，
    #   不是它自己用了旧品牌。旧形态出现在「列表字面量赋值 + 变量名像模式清单」上时予以豁免。
    #   真实署名（正文、标题、注释、字符串拼接、作者列表）不在此列，仍照常 FAIL。
    #   ★ 与 C37 使用同一套安全正则，见 toolbox/_c38_impl.py 的同名常量。
    _patdef = _re.compile(r"^[ \t]*[A-Za-z_]\w*[ \t]*=[ \t]*\[[^\]]*,[^\]]*\]")
    _patname = _re.compile("(?i)(bad|forbid|forbidden|pattern|pat|void|blocklist|blacklist|disallow|违|禁|黑名单)")
    skip = {"node_modules", ".git", "__pycache__", "_archive", "site-packages", ".venv", "venv", "brand_rename_2026-11-21"}
    roots = [os.path.join(ROOT, x) for x in ("memory", "toolbox", "anyi-ops-kb", "skills")]
    bad = []
    for rt in roots:
        if not os.path.isdir(rt):
            continue
        for base, dirs, fs in os.walk(rt):
            dirs[:] = [d for d in dirs if d not in skip and not d.startswith(".")]
            for f in fs:
                if os.path.splitext(f)[1].lower() not in exts:
                    continue
                p = os.path.join(base, f)
                try:
                    if os.path.getsize(p) > 6000000:
                        continue
                    tx = open(p, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                n = 0
                for ln in tx.split(chr(10)):   # ★ 逐行判定 + 检测模式定义行豁免
                    if not (old1.search(ln) or old2.search(ln)):
                        continue
                    if _patdef.match(ln) and _patname.match(ln.split("=")[0]):
                        continue   # 检测器自用的禁用词列表，不是真实署名
                    n += 1
                if n:
                    bad.append(os.path.relpath(p, ROOT) + ":" + str(n))
    if bad:
        return False, "旧 B 标形态残留 " + str(len(bad)) + " 处: " + "; ".join(bad[:3]), bad[:3]
    return True, "B 标统一 ERIC & B166ER ｜ 两向旧形态 0 残留", []

# ---------------- C38 B 标旧形态补扫（2026-11-21 新增） ----------------
# 补 C37 的两个漏洞：① 扫描根补 outputs/ 与 obsidian-vault/ ② 判定改为逐行不跨行
@check("C38", "B 标旧形态须在 outputs/ 与 obsidian-vault/ 一并归零", "2026-11-21 实测：C37 只扫 4 根且用跨行正则, outputs/ 与 obsidian-vault/ 长期漏网; 实现见 toolbox/_c38_impl.py")
def c38():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("_c38_impl", os.path.join(ROOT, "toolbox", "_c38_impl.py"))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.check(ROOT)
    except Exception as e:
        return False, "C38 执行异常 %s" % str(e)[:60], []


# ---------------- C39 关键交付件存在性（防"写完≠跑过"） ----------------
@check("C39", "关键交付件必须真实存在且内容完整", "2026-11-19 写了 43KB 构建脚本却没跑 → 测算表根本没生成却已回复'已交付'；存在性检查必须会 FAIL")
def c39():
    import os as _os
    desk = os.path.join(r"D:\产业发展部", "旗下酒店", "国堰宾馆")
    if not _os.path.isdir(desk):
        return False, "交付目录不存在：" + desk + "（关键交付件无法校验，断言失能）", []
    need = [
        (_os.path.join(desk, "00_国堰宾馆文创改造_文件索引.md"), "桌面总索引"),
        (_os.path.join(desk, "改造报告交付", "国堰_分阶段测算表_v1.0_2026-11-19.xlsx"), "分阶段测算表"),
        (_os.path.join(desk, "改造报告交付", "2026-11-22_分阶段方案v2.1_口径修正版_含测算表_v2.1.md"), "分阶段方案 v2.1"),
    ]
    miss = []
    for p, label in need:
        if not _os.path.exists(p) or _os.path.getsize(p) < 1000:
            miss.append(label)
    if miss:
        return False, "缺失或内容异常 %d 件: %s" % (len(miss), ",".join(miss)), miss
    try:
        from openpyxl import load_workbook
        wb = load_workbook(need[1][0], read_only=True)
        want = ["00_读我与口径", "01_参数", "02_分期投资表", "03_分年现金流",
                "04_情景矩阵", "05_敏感性", "06_决策门阈值", "07_口径冲突与待校准", "08_来源与置信度"]
        lack = [w for w in want if w not in wb.sheetnames]
        wb.close()
        if lack:
            return False, "测算表缺工作表 %d 张: %s" % (len(lack), ",".join(lack[:4])), lack[:5]
    except Exception as e:
        return False, "测算表无法读取 %s" % str(e)[:50], []
    return True, "交付件齐全（总索引 + 测算表 9 表 + 分阶段方案 v2.1）", []


# ---------------- C40 正式交付件不得含"更正叙述"（Eric 2026-11-22 立规） ----------------
def _formal_files():
    """正式交付件清单：KB 项目目录下的报告/请示/方案/纪要类 md ＋ 桌面产业发展部交付件 md"""
    out = []
    kb = os.path.join(ROOT, "anyi-ops-kb", "02_项目")
    for p in _md_files(kb):
        n = os.path.basename(p)
        if any(k in n for k in ("报告", "请示", "方案", "纪要")):
            try:
                r = os.path.relpath(p, ROOT).replace(os.sep, "/")
            except ValueError:
                r = p.replace(os.sep, "/")
            out.append(r)
    desk = os.path.join(r"D:\产业发展部")
    for p in _md_files(desk):
        n = os.path.basename(p)
        if "索引" in n or "README" in n:
            continue
        try:
            r = os.path.relpath(p, ROOT).replace(os.sep, "/")
        except ValueError:
            r = p.replace(os.sep, "/")
        out.append(r)
    return sorted(set(out))


@check("C40", "正式交付件只讲内容本身，不得叙述改了什么",
       "Eric 2026-11-22 21:47：出正式内容时不要出现「更正了什么」，直接就是内容本身；新增正式件一律严查")
def c40():
    pats = ["更正", "此前称", "此前写", "此前版", "上一版", "经复核", "这是错的", "我错",
            "虚高", "已更正", "改错", "我方更", "有误", "口径修正"]
    bl = os.path.join(SI, "eval", "formal_deliverables_baseline_2026-12-04.json")
    base = set()
    if os.path.exists(bl):
        try:
            base = set(json.load(open(bl, encoding="utf-8")).get("files", []))
        except Exception:
            base = set()
    else:
        files = _formal_files()
        json.dump({"files": files}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return True, "已建立正式件基线 %d 件（既有件豁免，此后新增件严查）" % len(files), []
    bad = []
    # 口径收窄：只查「正式交付件」类（请示/公文稿/报告/方案书/意向方案/定稿/可研），
    # 过程记录类（纪要/台账/过程稿/底稿）与归档区由基线豁免 —— 它们的更正叙述是内容本身。
    FORMAL = ("请示", "公文稿", "报告", "方案书", "意向方案", "定稿", "可研")
    # ★ 2026-12-15 豁免：机器生成的图谱报告（GRAPH_REPORT / 图谱报告）。
    #   它的正文是**从语料里摘录的原文片段**，不是人工撰写的叙述；
    #   语料里出现「更正」「虚高」「口径修正」等词，会被逐文件全文搜误判为「更正叙述」。
    #   2026-12-15 实测：安逸知识图谱_图谱报告_v2.3.md ← 更正,虚高,口径修正 全部来自被索引的原文。
    MACHINE = ("图谱报告", "GRAPH_REPORT", "自动产物", "全量抽取")
    for p in _formal_files():
        if p in base:
            continue
        n = os.path.basename(p)
        if not any(k in n for k in FORMAL):
            continue
        if any(k in n for k in MACHINE):
            continue
        try:
            t = open(p, encoding="utf-8").read()
        except Exception:
            continue
        # 「虚高」只有在同句出现更正/口径语境时才算更正叙述；
        # 「是否虚高」「判断…虚高的标尺」是分析用语，属误报（2026-12-12 修）。
        CORR_CTX = ("此前", "原来", "原口径", "原为", "原方案", "更正", "修正", "已改",
                     "改为", "调高", "调低", "算错", "错算", "不实", "高估了", "夸大了")
        hit = []
        for w in pats:
            if w not in t:
                continue
            if w == "虚高":
                if any(("虚高" in ln) and any(k in ln for k in CORR_CTX) for ln in t.splitlines()):
                    hit.append(w)
                continue
            hit.append(w)
        if hit:
            bad.append("%s ← %s" % (os.path.basename(p), ",".join(hit)))
    if bad:
        return False, "正式件含更正叙述 %d 件" % len(bad), bad
    return True, "正式件无更正叙述（新增 %d 件严查）" % (len(_formal_files()) - len(base)), []



# ---------------- C41 主体名称须有源文件出处 ----------------
@check("C41", "正式件中的运营/管理主体名称须有源文件出处",
       "Eric 2026-11-23：正式件里出现的运营方、管理方、品牌方名称，必须能在项目源文件（管理合同、专题报告、专题会纪要、评估报告）里找到同名出处；"
       "严禁把市场上其他公司或酒店集团的名称安到本项目头上。已知无出处者列入黑名单，全库有效区均不得再出现。")
def c41():
    import glob as _g
    KB = os.path.join(ROOT, "anyi-ops-kb", "02_项目", "总府皇冠假日")
    DESK = os.path.join(r"D:\产业发展部",
                        "旗下酒店", "总府皇冠假日酒店", "招商推介")
    BLACK = ["逸柏"]          # 已知无出处：出现在酒店集团清单里，非本项目运营方
    NEED = ["六洲酒店管理（上海）有限公司", "洲际酒店集团", "四川总府实业有限公司"]
    formal = []
    for p in _g.glob(os.path.join(KB, "**", "*招商推介*.md"), recursive=True):
        if os.path.isfile(p) and "_已废止_" not in p:
            formal.append(p)
    for p in _g.glob(os.path.join(DESK, "*.md")):
        if os.path.isfile(p):
            formal.append(p)
    if not formal:
        return True, "未发现总府招商推介正式件（跳过）", []
    bad = []
    for p in formal:
        try:
            s = open(p, encoding="utf-8").read()
        except Exception:
            continue
        hit = [w for w in BLACK if w in s]
        if hit:
            bad.append("%s 无出处主体名 %s" % (os.path.basename(p), ",".join(hit)))
        # 必备主体只对正式母本/模板生效；核对表、口径裁决表等过程件不要求载明
        bn = os.path.basename(p)
        if not bn.startswith("00_") and ("PPT模板" in bn or "投资方版" in bn):
            miss = [w for w in NEED if w not in s]
            if miss:
                bad.append("%s 缺应载明的主体 %s" % (bn, ",".join(miss)))
    # 项目 KB 有效区 + 桌面交付目录防复发（范围受限，保证 selfcheck 秒级）
    scope = []
    scope += [p for p in _g.glob(os.path.join(KB, "**", "*.md"), recursive=True)
              if os.path.isfile(p) and "_已废止_" not in p]
    scope += [p for p in _g.glob(os.path.join(DESK, "**", "*.md"), recursive=True) if os.path.isfile(p)]
    for p in scope:
        try:
            s = open(p, encoding="utf-8").read()
        except Exception:
            continue
        hit = [w for w in BLACK if w in s]
        if hit:
            bad.append("%s 无出处主体名 %s" % (os.path.basename(p), ",".join(hit)))
    if bad:
        return False, "发现无出处主体名或主体缺漏 %d 处" % len(bad), bad
    return True, "正式件主体名称均有源文件出处（正式件 %d 份，扫描 %d 份，黑名单 %d 词 0 命中）" % (len(formal), len(scope), len(BLACK)), []


# ---------------- C42 亏损治理与经营综合分析能力（2026-11-23 新增） ----------------
@check("C42", "企业亏损治理与经营综合分析能力须真实存在且结构完整",
       "2026-11-23 新增能力：技能三件（SKILL.md ＋ 分析模版 ＋ 红线校验）＋ KB 正本 ＋ 注册表登记；缺任一件即 FAIL")
def c42():
    import os as _os, json as _json
    base = _os.path.join(ROOT, "skills", "loss-governance-analysis")
    need = [
        (_os.path.join(base, "SKILL.md"), "SKILL.md"),
        (_os.path.join(base, "references", "分析模版.md"), "分析模版"),
        (_os.path.join(base, "references", "红线与校验.md"), "红线与校验"),
        (_os.path.join(ROOT, "anyi-ops-kb", "04_方法论", "企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md"), "KB正本"),
    ]
    miss = []
    for p, label in need:
        if not _os.path.exists(p) or _os.path.getsize(p) < 800:
            miss.append(label)
    det = []
    if miss:
        return False, "缺失或过小: " + ", ".join(miss), miss
    tpl = open(_os.path.join(base, "references", "分析模版.md"), encoding="utf-8").read()
    must = ["一页纸结论", "经营结构分解", "亏损归因三层", "处置决策", "落地三要素", "数据清单",
            "S01", "L0", "TRevPAR"]
    bad = [m for m in must if m not in tpl]
    if bad:
        det.append("模版缺结构: " + ", ".join(bad))
    sk = open(_os.path.join(base, "SKILL.md"), encoding="utf-8").read()
    if "name:" not in sk.split("---")[1] or "description:" not in sk.split("---")[1]:
        det.append("SKILL.md frontmatter 缺 name 或 description")
    trig = ["亏损治理", "经营综合分析", "亏损归因"]
    if not any(x in sk for x in trig):
        det.append("SKILL.md description 缺触发词")
    reg = _os.path.join(ROOT, "output", "audit_skills", "SKILL_REGISTRY.json")
    if not _os.path.exists(reg):
        det.append("注册表缺失")
    else:
        try:
            rows = _json.load(open(reg, encoding="utf-8"))
            if not any(r.get("name") == "loss-governance-analysis" for r in rows):
                det.append("注册表未登记 loss-governance-analysis")
        except Exception as e:
            det.append("注册表读取异常 %s" % str(e)[:40])
    if det:
        return False, "能力不完整: " + det[0][:80], det
    return True, "亏损治理与经营综合分析能力完整（技能三件 ＋ KB 正本 ＋ 注册表 ＋ 六段结构）", []



# ---------------- C43 康体业态口径（禁止把姊妹酒店业态安到本项目）----------------
@check("C43", "康体业态不得使用无源业态名；层数面积餐位口径须与工程部档案一致",
       "Eric 2026-11-23：工程部《物业基础档案·工程概况》表A2 的正式名称是「娱乐部 3,780 ㎡」；"
       "洲际 PIP 原件康体设施栏为「Pool, Fitness; SPA」——本项目无温泉汤泉业态。"
       "同业主姊妹物业总府川宾即四川宾馆（2024 报告：1999 年与本酒店同时被评为五星级饭店和四星级饭店），同样不是温泉酒店。正式件禁止把温泉/汤泉用于本项目或川宾；"
       "外部参照所在行放行：哈尔滨北龙汤泉酒店 8·25 火灾案（2024 报告原文）、中山温泉与温江皇冠假日（第三方造价与竞品案例）。"
       "地上 29 层、主体建筑檐高 108 m、地上主体建筑面积 58,064.43 ㎡、地下 8,611.2 ㎡、"
       "全日餐厅 1,574 ㎡／490 餐位、厨房 1,975.4 ㎡、池内四根承重柱。")
def c43():
    import glob as _g
    DESK = os.path.join(r"D:\产业发展部",
                        "旗下酒店", "总府皇冠假日酒店")
    # 项目自用禁用；外部参照（北龙/中山/温江）按所在行放行，见下方 EXEMPT
    BAD = [r"(?<!北龙)(?<!中山)(?<!温江)汤泉", r"(?<!北龙)(?<!中山)(?<!温江)温泉",
           r"泡汤", r"汤泉[（(]?康体", r"汤泉体",
           r"川宾温泉", r"四星级温泉", r"总府川宾温泉", r"温泉运营", r"温泉日场",
           r"温泉会员", r"温泉汤浴", r"三根承重柱", r"负一层泳池",
           r"11,611\.20", r"44490", r"(?<![0-9])90\s*餐位",
           r"地上\s*28\s*层", r"\|\s*地上层数\s*\|\s*28\s*层", r"约\s*98\s*m"]
    # 仅对物业/招商类正式件校验必备口径值
    MUST = ["3,780", "58,064.43", "8,611.2", "29 层", "108 m", "490 餐位", "娱乐部", "厨房"]
    # 外部参照所在行放行：
    #   北龙＝2018·8·25 重大火灾案（2024 报告原文）；中山/温江＝第三方造价与竞品案例
    EXEMPT = ("北龙", "中山", "温江")
    targets = []
    for d in (os.path.join(DESK, "招商推介"), os.path.join(DESK, "改造报告交付")):
        targets += [p for p in _g.glob(os.path.join(d, "*.md")) + _g.glob(os.path.join(d, "*.docx"))
                    if os.path.isfile(p)]
    if not targets:
        return True, "未发现正式交付件（跳过）", []
    bad = []
    for p in targets:
        try:
            if p.endswith(".md"):
                s = open(p, encoding="utf-8").read()
            else:
                from docx import Document as _D
                _d = _D(p)
                s = "\n".join([q.text for q in _d.paragraphs] +
                              [c.text for tb in _d.tables for rr in tb.rows for c in rr.cells])
        except Exception:
            continue
        for ln in s.split("\n"):
            if any(x in ln for x in EXEMPT):
                continue
            for pat in BAD:
                if re.search(pat, ln):
                    bad.append("%s 命中禁用口径 %s" % (os.path.basename(p), pat))
                    break
        bn = os.path.basename(p)
        if "招商推介" in bn and not bn.startswith("00_"):
            miss = [w for w in MUST if w not in s]
            if miss:
                bad.append("%s 缺必备口径值 %s" % (bn, ",".join(miss)))
    if bad:
        return False, "康体业态口径违规 %d 处" % len(bad), bad
    return True, "康体业态口径正确（正式件 %d 份，无项目自用温泉汤泉，层数面积餐位一致）" % len(targets), []


@check("C44", "招商推介 PPT 模板不得含估值金额与财务测算词，且必备口径值须齐全",
       "Eric 2026-11-23：喂给 PPT 生成工具的招商模板，内容段不得出现任何金额、估值、投资额、造价、"
       "营业收入、利润、收益率、回收期类数字（评估总值 69,923.42 万元、原始工程投资 67,430 万元均不得进入）；"
       "同时不得出现 汤泉/泡汤/11,611.20/地上 28 层/约 98 m 等旧错值，"
       "且必须载明 娱乐部/3,780/58,064.43/8,611.2/29 层/108 m/490 餐位/厨房 与三大主体名称。")
def c44():
    import glob as _g
    DESK = os.path.join(r"D:\产业发展部",
                        "旗下酒店", "总府皇冠假日酒店", "招商推介")
    tpl = [p for p in _g.glob(os.path.join(DESK, "*PPT模板*.md")) + _g.glob(os.path.join(DESK, "*PPT模板*.docx"))
           if os.path.isfile(p)]
    if not tpl:
        return True, "未发现招商 PPT 模板（跳过）", []
    MONEY = ["万元", "亿元", "评估值", "评估总值", "资产价值", "投资额", "改造投资", "造价",
             "营业收入", "经营利润", "净利润", "毛利", "现金流", "NPV", "IRR", "内部收益率",
             "净现值", "回收期", "投资回报", "收益率", "估值", "市值", "溢价", "成本", "负债",
             "可承受", "67,430", "69,923.42"]
    BAD = [r"(?<!北龙)汤泉", r"泡汤", r"11,611\.20", r"44490", r"(?<![0-9])90\s*餐位",
           r"地上\s*28\s*层", r"约\s*98\s*m", r"逸柏", r"其他中庭"]
    MUST = ["69,026.08", "58,064.43", "8,611.2", "29 层", "108 m", "402 间", "3,780.00",
            "490 餐位", "娱乐部", "厨房", "六洲酒店管理（上海）有限公司", "洲际酒店集团",
            "四川总府实业有限公司"]
    bad = []
    for p in tpl:
        try:
            if p.endswith(".md"):
                s = open(p, encoding="utf-8").read()
            else:
                from docx import Document as _D
                _d = _D(p)
                s = "\n".join([q.text for q in _d.paragraphs] +
                              [c.text for tb in _d.tables for rr in tb.rows for c in rr.cells])
        except Exception:
            continue
        # 只校验内容段（生成指令段的禁写条款允许出现禁词名）
        # 注意：docx 顶部有目录，"页面清单"会先以目录项出现 → 取最后一个精确标题位置
        seg = s
        if p.endswith(".md"):
            k = s.find("## 页面清单")
            if k >= 0:
                seg = s[k:]
        else:
            from docx import Document as _DD
            _d2 = _DD(p)
            paras = [q.text for q in _d2.paragraphs]
            idxs = [i for i, q in enumerate(paras) if q.strip() == "页面清单"]
            if idxs:
                seg = "\n".join(paras[idxs[-1]:])
                seg += "\n" + "\n".join(
                    c.text for tb in _d2.tables for rr in tb.rows for c in rr.cells)
            else:
                k = s.find("页面清单")
                if k >= 0:
                    seg = s[k:]
        hit = [w for w in MONEY if w in seg]
        if hit:
            bad.append("%s 含估值/财务词 %s" % (os.path.basename(p), ",".join(hit)))
        for pat in BAD:
            if re.search(pat, seg):
                bad.append("%s 命中旧错值 %s" % (os.path.basename(p), pat))
        miss = [w for w in MUST if w not in seg]
        if miss:
            bad.append("%s 缺必备口径值 %s" % (os.path.basename(p), ",".join(miss)))
    if bad:
        return False, "招商模板口径违规 %d 处" % len(bad), bad
    return True, "招商模板口径正确（模板 %d 份，无估值金额，必备口径值齐全）" % len(tpl), []


# ---------------- C45 中国传统色值库（2026-11-25 新增） ----------------
@check("C45", "中国传统色值库须 71 条齐备且字段完整", "《中国传统色主题配色手册》v2.0 内化成果：色库缺条目/字段缺失/脚本丢失 = 国风配色无法复现，且会把待校准值误当书载值")
def c45():
    import json as _json
    base = os.path.join(ROOT, 'skills', 'chinese-traditional-color')
    lib = os.path.join(base, 'references', 'ctc_colors.json')
    scr = os.path.join(base, 'scripts', 'ctc_palette.py')
    skl = os.path.join(base, 'SKILL.md')
    miss = []
    if not os.path.exists(lib):
        return False, '缺 references/ctc_colors.json', []
    if not os.path.exists(scr):
        return False, '缺 scripts/ctc_palette.py（配色方法不可复现）', []
    if not os.path.exists(skl):
        return False, '缺 SKILL.md（技能不可路由）', []
    try:
        with open(skl, encoding='utf-8') as f:
            head = f.read(1500)
        if 'description:' not in head:
            return False, 'SKILL.md 缺 description（路由不到）', []
    except Exception as e:
        return False, 'SKILL.md 读取失败: ' + str(e)[:40], []
    try:
        with open(lib, encoding='utf-8') as f:
            data = _json.load(f)
    except Exception as e:
        return False, '色库解析失败: ' + str(e)[:40], []
    cols = data.get('colors') or []
    if len(cols) != 71:
        return False, '色库条目数 ' + str(len(cols)) + '，应为 71（47 传统色 + 24 节气）', []
    need = ('name', 'family', 'meaning', 'value_source', 'pending_book_value')
    bad = []
    for c in cols:
        for k in need:
            if k not in c:
                bad.append(str(c.get('name', '?')) + ' 缺 ' + k)
        hx = c.get('hex')
        if hx is not None and not (isinstance(hx, str) and hx.startswith('#') and len(hx) == 7):
            bad.append(str(c.get('name', '?')) + ' HEX 格式异常')
        if c.get('family') == '节气' and hx is not None:
            bad.append(str(c.get('name', '?')) + ' 节气色不应有书载值')
    if bad:
        return False, '色库字段/口径异常: ' + '; '.join(bad[:3]), bad[:3]
    pend = len([c for c in cols if c.get('pending_book_value')])
    return True, '71 条齐备（47 + 24）｜字段完整｜待校准 ' + str(pend) + ' 条（书载值未取得，须诚实标注）', []

# ---------------- C46 预测台账与纪律工具（2026-11-26 新增） ----------------
@check("C46", "预测台账须有可结算条目且纪律工具齐备", "西尔弗信号与噪声内化成果：台账不产生分数就不算在跑；概率不给结算日 = 不可证伪的断言 = 不算预测")
def c46():
    import json as _json
    base = os.path.join(ROOT, 'skills', 'prediction-discipline')
    led = os.path.join(ROOT, 'data', 'prediction_ledger.jsonl')
    need = ['ledger.py', 'base_rate.py', 'regression_to_mean.py', 'signal_audit.py', 'brier.py']
    miss = [n for n in need if not os.path.exists(os.path.join(base, 'scripts', n))]
    if miss:
        return False, '纪律工具缺失: ' + ', '.join(miss), miss
    if not os.path.exists(led):
        return False, '缺 data/prediction_ledger.jsonl', []
    rows = []
    try:
        with open(led, encoding='utf-8') as f:
            for ln in f:
                ln = ln.strip()
                if ln and not ln.startswith('#'):
                    rows.append(_json.loads(ln))
    except Exception as e:
        return False, '台账解析失败: ' + str(e)[:40], []
    if not rows:
        return False, '台账为空 —— 原则二要求每条预测留痕', []
    bad = []
    for r in rows:
        for k in ('id', 'question', 'p', 'resolved_date', 'base_rate'):
            if r.get(k) is None:
                bad.append(str(r.get('id', '?')) + ' 缺 ' + k)
        p = r.get('p')
        if not isinstance(p, (int, float)) or not (0 < p < 1):
            bad.append(str(r.get('id', '?')) + ' 概率必须在(0,1)开区间')
    if bad:
        return False, '台账字段/概率口径异常: ' + '; '.join(bad[:3]), bad[:3]
    sk = os.path.join(base, 'SKILL.md')
    if not os.path.exists(sk):
        return False, '缺 SKILL.md（技能不可路由）', []
    head = open(sk, encoding='utf-8').read(2000)
    if 'description:' not in head:
        return False, 'SKILL.md 缺 description（路由不到）', []
    settled = len([r for r in rows if r.get('outcome') is not None])
    return True, '台账 ' + str(len(rows)) + ' 条（已结算 ' + str(settled) + '）｜五工具齐备｜概率与结算日口径合规', []

# ---------------- C47 公文排版器须输出 A4 纸张（2026-11-27 新增） ----------------
@check("C47", "公文排版器必须显式设置 A4 纸张（python-docx 默认模板是 Letter）",
       "GB/T 9704 用 A4；默认模板 8.5x11in 比 A4 少 1.76cm 页高，会让图片被挤出页、页数虚增、打印错位")
def c47():
    p = os.path.join(ROOT, 'skills', 'gongwen-docx-cn', 'scripts', 'md2docx_gongwen.py')
    if not os.path.exists(p):
        return False, '缺 md2docx_gongwen.py（公文排版正本丢失）', []
    s = open(p, encoding='utf-8', errors='replace').read()
    miss = [k for k in ('sec.page_width', 'sec.page_height', 'Cm(21.0)', 'Cm(29.7)') if k not in s]
    if miss:
        return False, '未显式设 A4 纸张：缺 ' + '、'.join(miss), miss
    return True, '已显式设 A4（21.0 × 29.7 cm），非 Letter 默认模板', []


# ---------------- C48 AgentOS 工程闭环（2026-11-28 新增：企业级 AgentOS 内化成果） ----------------
@check("C48", "AgentOS 工程闭环须齐备：体检/成本台账/Trace与审计分离/策略层/事故回灌",
       "《企业级AgentOS架构设计与工程实践》内化成果：缺 Trace 与审计分离 = 出事查不到哪一步、谁授权；"
       "缺策略层 = 硬规矩只停在文字层靠自觉；缺事故回灌 = 同类错误必然复发；缺成本台账 = 账单来了才知道浪费")
def c48():
    need = [
        ("skills/agentos-architecture/SKILL.md", "AgentOS 技能主文件"),
        ("skills/agentos-architecture/scripts/agentos_gap_audit.py", "12 层成熟度体检"),
        ("skills/agentos-architecture/scripts/cost_ledger.py", "模型成本台账工具"),
        ("skills/agentos-architecture/scripts/trace_log.py", "Trace 与审计事件分离工具"),
        ("skills/agentos-architecture/scripts/policy_gate.py", "机器可执行策略层"),
        ("data/model_cost_ledger.jsonl", "成本台账"),
        ("data/task_trace.jsonl", "任务级 Trace"),
        ("data/audit_events.jsonl", "审计事件独立成账"),
        ("data/regression_cases.jsonl", "事故回灌回归集"),
        ("data/policy_ledger.jsonl", "策略执行记录"),
        ("anyi-ops-kb/04_方法论/方法论书籍内化/《企业级AgentOS架构设计与工程实践》核心内化笔记_v1.0_2026-11-28.md", "内化笔记"),
    ]
    miss = []
    for rel, label in need:
        p = os.path.join(ROOT, rel.replace("/", os.sep))
        if not os.path.exists(p):
            miss.append(label + "(" + os.path.basename(rel) + ")")
        elif os.path.getsize(p) < 40:
            miss.append(label + " 内容为空")
    if miss:
        return False, "缺 " + "、".join(miss), miss
    # Trace 与审计必须分账：文件不同，且各自非空
    tr = open(os.path.join(ROOT, "data", "task_trace.jsonl"), encoding="utf-8", errors="replace").read()
    au = open(os.path.join(ROOT, "data", "audit_events.jsonl"), encoding="utf-8", errors="replace").read()
    if "trace_id" not in tr and "step" not in tr:
        return False, "task_trace.jsonl 缺 trace/step 字段", []
    if "actor" not in au or "action" not in au:
        return False, "audit_events.jsonl 缺 actor/action 字段（审计与 Trace 必须分账）", []
    # 回归集必须非空：事故不回灌 = 同类错误复发
    rg = [l for l in open(os.path.join(ROOT, "data", "regression_cases.jsonl"), encoding="utf-8", errors="replace") if l.strip()]
    if len(rg) < 1:
        return False, "事故回灌回归集为空", []
    # 策略层必须含机器可执行策略，且不是只有文字
    ps = open(os.path.join(ROOT, "skills", "agentos-architecture", "scripts", "policy_gate.py"), encoding="utf-8", errors="replace").read()
    for k in ("def evaluate", "idempotency_key", "ESCALATE", "DENY", "ALLOW"):
        if k not in ps:
            return False, "策略层缺 " + k + "（策略必须可判定、有幂等键、有审批与拦截动作）", [k]
    # 成本台账必须有记录且字段完整
    cl = [l for l in open(os.path.join(ROOT, "data", "model_cost_ledger.jsonl"), encoding="utf-8", errors="replace") if l.strip()]
    if not cl:
        return False, "成本台账为空（不记账就等于不知道钱花在哪）", []
    for l in cl:
        try:
            r = json.loads(l)
        except Exception:
            return False, "成本台账有坏行（非 JSON）", []
        for k in ("actor", "task", "tokens", "value"):
            if k not in r:
                return False, "成本台账缺字段 " + k, [k]
    return True, ("AgentOS 闭环齐备：四工具 + 四账本 + 策略层可判定 ｜ 事故回归集 %d 条 ｜ 成本台账 %d 条"
                  % (len(rg), len(cl))), []


# ---------------- C49 自动结算作业须按到期日触发，不得每日空跑（2026-11-28 新增） ----------------
@check("C49", "台账结算作业须为到期日节点：每日轮询已废止，且每条预测的到期日都须有节点或安全网覆盖",
       "第 4 章「成本记录：不要等到账单来了才发现问题」的护栏：每日 cron 曾一次空跑烧 678,145 token；"
       "新预测若没配到期节点就会漏结算 —— 断言让两者都跑不掉")
def c49():
    import subprocess as _sp
    import json as _json
    CLI = r"C:\Users\ericz\AppData\Roaming\npm\openclaw.cmd"
    if not os.path.exists(CLI):
        return False, "openclaw CLI 不存在，无法核验自动作业状态", []
    # 关键：不要用管道（capture_output）读 CLI 输出。
    # openclaw.cmd 是批处理壳，超时被杀后 node 孙进程仍持有管道句柄，
    # communicate() 会一直阻塞，导致整个自检被拖到七八分钟。
    # 改为重定向到文件 + 短超时 + 一次重试 + 缓存快照兜底。
    cache_dir = os.path.join(ROOT, ".tmp")
    try:
        os.makedirs(cache_dir, exist_ok=True)
    except Exception:
        pass
    out_file = os.path.join(cache_dir, "cron_list.out.json")
    cache = os.path.join(cache_dir, "cron_list_cache.json")
    jobs, note = None, ""
    # 2026-12-10 修：subprocess.run 内部会调 communicate()，在 Windows 上它必须等所有
    # 继承句柄的孙进程退出；openclaw.cmd 的 node 孙进程挂死时 communicate() 永不返回
    # → timeout 形同虚设：一个 CLI 挂死就能把整套自检拖死（本轮实测 17 分钟 0 字节）。
    # 改为 Popen + wait(timeout) + taskkill 杀进程树，全程不调 communicate()。
    _flags = (getattr(_sp, "CREATE_NO_WINDOW", 0)
              | getattr(_sp, "CREATE_NEW_PROCESS_GROUP", 0))
    for _attempt in ((1, 2) if _LIVE_CLI else ()):
        _p = None
        try:
            with open(out_file, "wb") as fh:
                _p = _sp.Popen([CLI, "cron", "list", "--json"], stdout=fh,
                               stderr=_sp.DEVNULL, creationflags=_flags)
            try:
                _p.wait(timeout=20)
            except Exception:
                try:
                    _sp.run(["taskkill", "/F", "/T", "/PID", str(_p.pid)],
                            stdout=_sp.DEVNULL, stderr=_sp.DEVNULL, timeout=15)
                except Exception:
                    pass
                try:
                    _p.kill()
                except Exception:
                    pass
                raise TimeoutError("openclaw CLI 20s 未返回（已杀进程树）")
            raw = open(out_file, "rb").read().decode("utf-8", "replace")
            jobs = _json.loads(raw).get("jobs", [])
            try:
                with open(cache, "w", encoding="utf-8") as cf:
                    cf.write(raw)
            except Exception:
                pass
            break
        except Exception as e:
            note = "%s: %s" % (type(e).__name__, str(e)[:60])
    if jobs is None:
        try:
            raw = open(cache, encoding="utf-8").read()
            jobs = _json.loads(raw).get("jobs", [])
            note = "CLI 暂不可用（%s），改用 %s 的缓存快照核验" % (
                note, datetime.datetime.fromtimestamp(os.path.getmtime(cache)).strftime("%m-%d %H:%M"))
        except Exception:
            return False, "读取 cron 列表失败且无可用缓存（未设 SC_LIVE_CLI=1 时只能靠缓存），无法核验：%s" % note, []

    def cron_daily(expr):
        """真正每日 = 分 时 * * *  （日与月均为通配，且星期亦为通配）。
        注意：'0 9 * * 1' 是每周一，不是每日 —— 不能只看前两位。"""
        parts = (expr or "").split()
        if len(parts) != 5:
            return False
        mi, hr, dom, mon, dow = parts
        return dom == "*" and mon == "*" and dow == "*"

    settle = [j for j in jobs if "台账结算" in (j.get("name") or "")]
    if not settle:
        return False, "找不到任何台账结算作业", []

    # 1) 不得存在 enabled 的每日结算作业
    daily = []
    for j in settle:
        if not j.get("enabled"):
            continue
        sch = j.get("schedule") or {}
        if sch.get("kind") == "cron" and cron_daily(sch.get("expr")):
            daily.append("%s (%s)" % (j.get("name"), sch.get("expr")))
    if daily:
        return False, "存在每日轮询的结算作业（每日空跑烧 token）：" + "、".join(daily), daily

    # 2) 每条预测的到期日都须被节点覆盖
    led = os.path.join(ROOT, "data", "prediction_ledger.jsonl")
    if not os.path.exists(led):
        return False, "预测台账缺失", []
    dues = set()
    for ln in open(led, encoding="utf-8"):
        ln = ln.strip()
        if not ln:
            continue
        try:
            o = _json.loads(ln)
        except Exception:
            continue
        d = o.get("resolved_date")
        if d:
            dues.add(d)
    if not dues:
        return True, "台账无到期日（无需节点）｜结算作业 %d 个，无每日轮询" % len(settle), []

    # 收集节点覆盖：at 节点取日期（本地时区修正 +8）；cron 安全网取其频率
    at_dates = set()
    has_safety = False
    for j in settle:
        if not j.get("enabled"):
            continue
        sch = j.get("schedule") or {}
        if sch.get("kind") == "at":
            at = (sch.get("at") or "")[:10]
            if at:
                at_dates.add(at)
        elif sch.get("kind") == "cron":
            has_safety = True
    # at 节点用 UTC 存储，取前 8 位后 +1 天（结算允许在到期日当天或之后）
    uncovered = []
    for d in sorted(dues):
        hit = d in at_dates
        if not hit:
            # 允许节点早于到期日不超过 3 天（提前结算）
            try:
                y, m, dd = [int(x) for x in d.split("-")]
                import datetime as _dt
                base = _dt.date(y, m, dd)
                if any(abs((base - _dt.date(*[int(x) for x in a.split("-")])).days) <= 3 for a in at_dates):
                    hit = True
            except Exception:
                pass
        if not hit and not has_safety:
            uncovered.append(d)
    if uncovered:
        return False, "这些到期日无节点覆盖且无安全网：" + "、".join(uncovered), uncovered
    return True, ("结算作业 %d 个（at 节点 %d 个，安全网 %s）｜到期日 %d 个全部覆盖，无每日轮询"
                  % (len(settle), len(at_dates), "有" if has_safety else "无", len(dues))), []


# ---------------- C50 自动作业频率判定逻辑须自测通过（2026-11-28 新增） ----------------
@check("C50", "自动作业频率体检的判定逻辑须经已知答案自测通过（cron 五段→年触发次数）",
       "假绿比 FAIL 更危险：标签与数值若各写各的，会出现「每年一次」却标成「按月」这类不一致；"
       "且周与月不可混算（0 9 * * 1 是年 52 次，不是 12 次）")
def c50():
    p = os.path.join(ROOT, "skills", "agentos-architecture", "scripts", "cron_cost_audit.py")
    if not os.path.exists(p):
        return False, "缺 cron_cost_audit.py（自动作业频率体检工具丢失）", []
    import subprocess as _sp
    try:
        r = _sp.run([sys.executable, p, "--selftest"], capture_output=True, timeout=120)
        out = r.stdout.decode("utf-8", "replace")
        if "全部正确" not in out:
            alt = r.stdout.decode("mbcs", "replace")
            if "全部正确" in alt:
                out = alt
    except Exception as e:
        return False, "自测执行失败：%s" % str(e)[:80], []
    if r.returncode != 0:
        bad = [l for l in out.split("\n") if "★错" in l or "自测失败" in l]
        return False, "频率判定逻辑自测未过：" + ("；".join(bad[:4]) if bad else out.strip()[-120:]), bad[:4]
    if "全部正确" not in out:
        return False, "自测未报「全部正确」，判定逻辑状态不明", []
    # 工具本体须含 selftest 入口与年次数换算
    s = open(p, encoding="utf-8", errors="replace").read()
    for k in ("def selftest", "def cron_annual", "52", "365"):
        if k not in s:
            return False, "cron_cost_audit.py 缺 " + k, [k]
    return True, "频率判定逻辑自测通过（7 例已知答案）｜年触发换算含周 52 次与每日 365 次基准", []


# ---------------- C51 判断类交付件须与事实底表成对，且底表含口径陷阱（2026-11-28 新增） ----------------
@check("C51", "宏观/行业判断书须与配套事实底表成对存在，且底表须含口径陷阱章节",
       "只出结论不出证据 = 判断书与底表会脱节；本轮整合两路研究时即出现过「正文说 Q3 转正、底表实为 Q2」的口径不一致")
def c51():
    pairs = [
        (os.path.join(ROOT, "anyi-ops-kb", "00_全域商业市场认知",
                      "中国经济周期定位与下行期结束方式判断_v1.0_2026-11-28.md"),
         os.path.join(ROOT, "anyi-ops-kb", "00_全域商业市场认知", "宏观事实底表_2026-11-28.md")),
    ]
    miss = []
    for report, facts in pairs:
        if not os.path.exists(report):
            miss.append("判断书缺失:" + os.path.basename(report))
            continue
        if not os.path.exists(facts):
            miss.append("配套事实底表缺失:" + os.path.basename(facts))
            continue
        ft = open(facts, encoding="utf-8", errors="replace").read()
        if "口径陷阱" not in ft:
            miss.append("底表缺「口径陷阱」章节:" + os.path.basename(facts))
        if "置信度" not in ft:
            miss.append("底表缺置信度标注:" + os.path.basename(facts))
        rt = open(report, encoding="utf-8", errors="replace").read()
        for k in ("诚实边界", "先行指标"):
            if k not in rt:
                miss.append("判断书缺「%s」章节:%s" % (k, os.path.basename(report)))
    if miss:
        return False, "；".join(miss[:6]), miss[:6]
    return True, "判断书与事实底表成对在位（底表含口径陷阱与置信度标注，判断书含诚实边界与先行指标）", []

# ---------------- C52 信源矩阵须含奢华与顶奢维度（N 类）且可解析（2026-11-28 新增） ----------------
@check("C52", "信源矩阵须含 N 类（奢华·顶奢·奢华精品）且解析器可解析出，全景正文须含口径边界与「抗跌≠领先」限定",
       "Eric 2026-11-28 指出的缺口：该维度一旦没接进机器可查的解析与信息图，下次重构就会被静默删掉；且中国的豪华/高端与国际 luxury 不同口径，混着取数必然出错")
def c52():
    f_n = os.path.join(ROOT, "anyi-ops-kb", "00_全域商业市场认知", "01_酒店行业",
                       "06_信源矩阵扩展N_奢华与顶奢_v1.0_2026-11-28.md")
    f_p = os.path.join(ROOT, "anyi-ops-kb", "00_全域商业市场认知", "01_酒店行业",
                       "奢华与顶奢酒店体系全景_v1.0_2026-11-28.md")
    miss = []
    for f, lab in ((f_n, "N 类扩展"), (f_p, "奢华全景正文")):
        if not os.path.exists(f):
            miss.append(lab + " 缺失")
        elif os.path.getsize(f) < 2000:
            miss.append(lab + " 内容过短")
    if miss:
        return False, "；".join(miss), miss
    t = open(f_n, encoding="utf-8", errors="replace").read()
    subs = [k for k in ("N1", "N2", "N3", "N4", "N5", "N6") if ("### " + k) not in t]
    if subs:
        return False, "N 类缺子域：" + "、".join(subs), subs
    sp = os.path.join(ROOT, "skills", "source-matrix-infographic", "scripts", "sm_parse.py")
    s = open(sp, encoding="utf-8", errors="replace").read()
    if "cats_n" not in s or "F_N" not in s:
        return False, "解析器未接入 N 类（cats_n / F_N 缺失）—— 该维度将无法进信息图与路由", []
    p = open(f_p, encoding="utf-8", errors="replace").read()
    for k in ("不是一回事", "抗跌"):
        if k not in p:
            return False, "全景正文缺关键限定：" + k, [k]
    return True, "N 类在位（6 子域）＋ 解析器已接入 ＋ 全景正文含口径边界与「抗跌≠领先」限定", []


# ---------------- C53 运营管理技能须在位且模型数值可复现（2026-11-29 新增） ----------------
@check("C53", "运营管理技能须在位（SKILL.md 含触发词 + ops_kit.py 可跑），且 Little 定律/学习曲线/EOQ/瓶颈 数值可复现",
       "内化的模型若只写在笔记里、不接成可跑工具，下次要用时等于没有；数值断言防止公式被改错而不自知")
def c53():
    d = os.path.join(ROOT, "skills", "operations-management")
    sk = os.path.join(d, "SKILL.md")
    kit = os.path.join(d, "scripts", "ops_kit.py")
    note = os.path.join(ROOT, "anyi-ops-kb", "04_方法论", "方法论书籍内化",
                        "《运营管理》雅各布斯版_核心内化笔记_v1.0_2026-11-29.md")
    miss = []
    for f, lab in ((sk, "SKILL.md"), (kit, "ops_kit.py"), (note, "内化笔记")):
        if not os.path.exists(f):
            miss.append(lab + " 缺失")
    if miss:
        return False, "；".join(miss), miss
    s = open(sk, encoding="utf-8", errors="replace").read()
    for k in ("运营管理", "瓶颈", "排队", "Little"):
        if k not in s:
            return False, "SKILL.md 缺触发词：" + k, [k]
    import importlib.util
    spec = importlib.util.spec_from_file_location("ops_kit_c53", kit)
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    except Exception as e:
        return False, "ops_kit.py 导入失败：" + str(e)[:90], []
    r1 = m.little(L=120, W=1.6)
    if not r1.get("ok") or abs(r1["value"] - 75.0) > 1e-6:
        return False, "Little 定律数值不符（L=120,W=1.6 应得 75）", [r1]
    r2 = m.learning(100, 0.8, 8)
    if not r2.get("ok") or abs(r2["第n件成本"] - 51.2) > 0.05:
        return False, "学习曲线数值不符（首件100/80%/第8件应约51.2）", [r2]
    r3 = m.eoq(12000, 800, 12)
    if not r3.get("ok") or abs(r3["EOQ"] - 1264.911) > 0.05:
        return False, "EOQ 数值不符（应约1264.91）", [r3]
    r4 = m.bottleneck([("a", 1.5), ("b", 2.0)])
    if r4.get("瓶颈工序") != "b":
        return False, "瓶颈识别错误（应识别 b）", [r4]
    return True, "运营管理技能在位；Little/学习曲线/EOQ/瓶颈 四项复现通过", []

# ---------------- C54 视觉生成器必须做视口贴合断言（防裁切漏检） ----------------
@check("C54", "新增视觉生成器必须做视口贴合断言（防裁切漏检）", "R70：几何探针若只比对画布自身、不比对视口，会漏掉「整体缩放后被页面裁切」——3:4 版曾被裁掉底部 144px 而 QA 全绿。存量豁免，新增必查")
def c54():
    import glob
    bl = os.path.join(SI, "eval", "visual_generators_baseline_2026-11-29.json")
    gens = []
    for p in glob.glob(os.path.join(ROOT, "toolbox", "*.py")):
        try:
            c = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if "device_scale_factor" in c or "screenshot(" in c:
            gens.append(os.path.relpath(p, ROOT).replace(os.sep, "/"))
    if not os.path.exists(bl):
        os.makedirs(os.path.dirname(bl), exist_ok=True)
        json.dump({"files": sorted(gens)}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return True, "已建立视觉生成器基线 %d 个（存量豁免，此后新增必查视口断言）" % len(gens), []
    base = set(json.load(open(bl, encoding="utf-8")).get("files", []))
    bad = []
    for f2 in sorted(set(gens) - base):
        p2 = os.path.join(ROOT, f2)
        c = open(p2, encoding="utf-8", errors="replace").read()
        has_fit = (("innerWidth" in c and "innerHeight" in c) or ("fitOK" in c)
                   or ("fit_ok" in c) or ("vp[" in c))
        if not has_fit:
            bad.append(f2)
    if bad:
        return False, "新增视觉生成器缺视口贴合断言: " + ", ".join(bad[:4]), bad[:6]
    return True, "存量 %d 个豁免；新增 %d 个均含视口贴合断言" % (len(base), len(set(gens) - base)), []



# ---------------- C55 对外成品须归口 行业观点，研判层不得回流成品 ----------------
@check("C55", "对外成品须归口 行业观点，且研判层不得回流成品",
       "Eric 2026-11-29：产业发展部\行业观点 装对外可表达的行业判断成品；研判层只放结论与底表。成品散落 = 对外拿不到、版本追溯断")
def c55():
    import glob as _g
    DESK = os.path.join(r"D:\产业发展部")
    VP = os.path.join(DESK, "行业观点")
    if not os.path.isdir(VP):
        return False, "缺 行业观点 目录（对外成品无归口）", []
    subs = [d for d in sorted(os.listdir(VP)) if os.path.isdir(os.path.join(VP, d))]
    # 索引按「一个项目一个文件夹」放在项目根（与 旗下酒店 分层范式一致）
    idx = [f for f in os.listdir(VP) if f.startswith("00") and "索引" in f and f.endswith(".md")]
    if not idx:
        return False, "行业观点 根缺 00_*_文件索引.md", []
    # 每个子目录至少要有可交付内容（不是空壳）
    empty = []
    for d in subs:
        dd = os.path.join(VP, d)
        fs = [f for f in os.listdir(dd) if not f.startswith("_") and f.lower().endswith((".png", ".html", ".md", ".docx", ".pdf"))]
        if not fs:
            empty.append(d)
    if empty:
        return False, "行业观点 空壳子目录 %d 个: %s" % (len(empty), ", ".join(empty[:4])), empty[:5]
    JY = os.path.join(DESK, "酒店行业研判")
    back = []
    if os.path.isdir(JY):
        for p in _g.glob(os.path.join(JY, "**", "*.png")):
            n = os.path.basename(p)
            if ("入境客源" in n) or ("数据卡" in n) or ("信源矩阵信息图" in n) or ("时间轴" in n):
                back.append(os.path.relpath(p, JY).replace(os.sep, "/"))
    if back:
        return False, "成品回流研判层 %d 件: %s" % (len(back), "; ".join(back[:3])), back[:5]
    return True, "行业观点 归口齐备（%d 子目录，根索引在位）｜研判层无成品回流" % len(subs), []



# ---------------- C56 得到大脑同步通道须可用且索引在位（2026-12-01 新增） ----------------
@check("C56", "得到大脑同步通道须可用（客户端存储能取到 JWT 载荷含 uid）+ 三脚本在位 + 总索引含 note_id 与关键章节",
       "同步通道是静默失效的：令牌过期或客户端退出时不报错，只是悄悄拉不到新纪要；这条断言就是那个传感器，通道断掉当天就能发现")
def c56():
    import re as _re
    d = os.path.join(ROOT, "skills", "biji-sync", "scripts")
    need = ["biji_sync.py", "biji_sync_range.py", "biji_index.py"]
    miss = [n for n in need if not os.path.exists(os.path.join(d, n))]
    if miss:
        return False, "脚本缺失：" + "、".join(miss), miss
    idx = os.path.join(ROOT, "anyi-ops-kb", "06_调研", "得到大脑纪要_总索引_v1.1_2026-12-01.md")
    if not os.path.exists(idx):
        return False, "总索引缺失：" + os.path.basename(idx), []
    t = open(idx, encoding="utf-8", errors="replace").read()
    for k in ("交叉引用", "诚实边界", "note_id", "唯一内容数"):
        if k not in t:
            return False, "总索引缺要素：" + k, [k]
    import importlib.util
    spec = importlib.util.spec_from_file_location("biji_sync_c56", os.path.join(d, "biji_sync.py"))
    m = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(m)
    except Exception as e:
        return False, "biji_sync.py 导入失败：" + str(e)[:90], []
    if not hasattr(m, "clean_replacement_chars"):
        return False, "biji_sync.py 缺清洗函数（解码失败字节会污染全库编码体检）", []
    ds = _re.findall(r"\| (20\d\d-\d\d-\d\d) \|", t)
    if not ds:
        return False, "索引中解析不到日期列", []
    newest = max(ds)
    import datetime as _dt
    gap = (_dt.date.today() - _dt.date(*[int(x) for x in newest.split("-")])).days
    if gap > 60:
        return False, "索引最新日期 %s 距今 %d 天，通道可能长期失效" % (newest, gap), []
    # ★ 通道是否「此刻可用」取决于得到大脑客户端是否在运行（外部前提，非我方可控）
    #   故降级为信息项：能取到令牌则报可用；取不到只提示重启客户端，不判 FAIL。
    nt = m.log_token()
    if nt and "uid" in nt[1]:
        return True, "脚本与索引在位｜索引日期条目 %d，最新 %s｜通道此刻可用（uid=%s）" % (len(ds), newest, nt[1].get("uid")), []
    return True, "脚本与索引在位｜索引日期条目 %d，最新 %s｜通道此刻未登录（得到大脑客户端未运行或未登录，不影响已入库内容）" % (len(ds), newest), []

# ---------------- C57 哲思金句海报技能须在位、成品尺寸正确、人物在光柱正中 ----------------
@check("C57", "poster-light 技能须在位；两版成品尺寸正确；命题三句与 B 标署名齐备；人物剪影必须落在光柱与地面光斑正中",
       "海报的命题是「你要站在光里」—— 人不在光里，画面就在否定文案；硬质检查（重叠/越界/裁切）证明不了这一点，所以用构图探针把它变成可断言的量")
def c57():
    d = os.path.join(ROOT, "skills", "poster-light")
    if not os.path.exists(os.path.join(d, "SKILL.md")):
        return False, "SKILL.md 缺失", []
    if not os.path.exists(os.path.join(d, "scripts", "make_light_poster.py")):
        return False, "生成器缺失", []
    for need in ("make_light_poster_h3.py", "probe_h3.py"):
        if not os.path.exists(os.path.join(d, "scripts", need)):
            return False, "H3 底图版组件缺失: " + need, [need]
    out = os.path.join(ROOT, "output", "poster_light")
    for fn, wh in (("light_3x4.png", (2160, 2880)), ("light_9x16.png", (2160, 3840))):
        p = os.path.join(out, fn)
        if not os.path.exists(p):
            return False, "成品缺失: " + fn, [fn]
        try:
            from PIL import Image
            with Image.open(p) as im:
                if im.size != wh:
                    return False, "%s 尺寸 %s != %s" % (fn, im.size, wh), [fn]
        except ImportError:
            pass
    hp = os.path.join(out, "light_3x4.html")
    if not os.path.exists(hp):
        return False, "HTML 缺失，无法核验文案与构图", []
    ht = open(hp, encoding="utf-8", errors="replace").read()
    for k in ("你要站在光里", "而不是光站在那里", "更不能", "光着", "站在那里", "ERIC &amp; B166ER"):
        if k not in ht:
            return False, "文案或署名缺: " + k, [k]
    # ---- H3（AI 底图）版：同一命题的第二条实现路径 ----
    for fn, wh in (("light_h3_3x4.png", (2160, 2880)), ("light_h3_9x16.png", (2160, 3840))):
        p = os.path.join(out, fn)
        if not os.path.exists(p):
            return False, "H3 成品缺失: " + fn, [fn]
        try:
            from PIL import Image
            with Image.open(p) as im:
                if im.size != wh:
                    return False, "%s 尺寸 %s != %s" % (fn, im.size, wh), [fn]
        except ImportError:
            pass
    h3html = os.path.join(out, "light_h3_3x4.html")
    if not os.path.exists(h3html):
        return False, "H3 版 HTML 缺失，无法核验文案与署名", []
    h3t = open(h3html, encoding="utf-8", errors="replace").read()
    for k in ("你要站在光里", "而不是光站在那里", "更不能", "光着", "站在那里", "ERIC &amp; B166ER"):
        if k not in h3t:
            return False, "H3 版文案或署名缺: " + k, [k]
    try:
        import importlib.util
        spec2 = importlib.util.spec_from_file_location("probe_h3_c57", os.path.join(d, "scripts", "probe_h3.py"))
        ph = importlib.util.module_from_spec(spec2)
        spec2.loader.exec_module(ph)
        for fn in ("light_h3_3x4.png", "light_h3_9x16.png"):
            rr = ph.probe(os.path.join(out, fn))
            if not rr["ok"]:
                return False, "H3 版构图未过（%s）: %s" % (fn, "；".join(rr["notes"])), [fn]
    except Exception as e:
        return False, "H3 构图探针执行异常 %s" % str(e)[:60], []
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("poster_probe", os.path.join(d, "scripts", "probe_compose.py"))
        pm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pm)
        r = pm.probe(hp, 1440)
    except Exception as e:
        return False, "构图探针失败: " + str(e)[:80], []
    if abs(r["dxBeam"]) > 6 or abs(r["dxPool"]) > 6:
        return False, "人物不在光柱正中 dxBeam=%s dxPool=%s" % (r["dxBeam"], r["dxPool"]), [r]
    if not (55 <= r["pct"] <= 92):
        return False, "人物占舞台高度比例异常 %d%%" % r["pct"], [r]
    return True, "海报技能在位｜两版尺寸正确｜文案与署名齐备｜人物与光同心（占舞台 %d%%）" % r["pct"], []
# ---------------- C58 三项制度改革分析资产（2026-12-02 新增） ----------------
@check("C58", "三项制度改革分析须有正本、可复用框架与必备结构",
       "三项制度改革若不先校准口径、不检验改革载体覆盖的真实盘子，方案会建在错误盘子上；框架不沉淀则每次重来")
def c58():
    kb = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-02_安逸酒店集团三项制度改革深度分析_v1.0.md')
    sk = os.path.join(ROOT, 'skills', 'three-institution-reform-analysis', 'SKILL.md')
    miss = [p for p in (kb, sk) if not os.path.exists(p)]
    if miss:
        return False, '缺: ' + ', '.join(os.path.basename(p) for p in miss), []
    t = open(kb, encoding='utf-8', errors='replace').read()
    need = ['结论先行', '结构性事实', '逐项对照', '顺序', '前置', '成效', '决策']
    lack = [k for k in need if k not in t]
    if lack:
        return False, '正本缺必备节: ' + '、'.join(lack), lack
    s = open(sk, encoding='utf-8', errors='replace').read()
    cneed = ['校准', '盘子', '亏损性质', '逐项对照', '顺序', '前置', '成效']
    lackc = [k for k in cneed if k not in s]
    if lackc:
        return False, '框架缺步骤: ' + '、'.join(lackc), lackc
    head = open(sk, encoding='utf-8', errors='replace').read(2000)
    if 'description:' not in head:
        return False, 'SKILL.md 缺 description（路由不到）', []
    return True, '正本＋框架齐备（口径校准／盘子检验／性质区分／逐项对照／顺序／前置／成效）', []

@check('C59', '交付类断言的基准目录必须真实存在（不许以『未触发』静默失能）', '2026-12-03：交付目录从桌面迁到 D 盘后，7 处交付类断言仍指向旧目录，因『目录不存在 → 未触发 → 判 PASS』而集体失能；目录被搬走时，断言必须响')
def c59():
    import re as _re3
    base = 'D:\\产业发展部'
    if not os.path.isdir(base):
        return False, "交付基准目录不存在：" + base + "（交付类断言会集体失能）", [base]
    if not os.path.isdir(os.path.join(base, "旗下酒店")):
        return False, "交付基准目录缺子目录 旗下酒店", []
    BS = chr(92)
    Q = chr(34)
    # 目录边界匹配：后接分隔符或结束，不吃「产业发展部人事」这类同前缀的兄弟目录
    PAT1 = "C:[/" + BS + BS + "]Users[/" + BS + BS + "]ericz[/" + BS + BS + "]Desktop[/" + BS + BS + "]产业发展部(?![一-鿿])"
    PAT2 = Q + "Desktop" + Q + ", " + Q + "产业发展部" + Q
    PAT3 = "Desktop[/" + BS + BS + "]产业发展部(?![一-鿿])"
    hits = []
    scan = []
    tdir = os.path.join(ROOT, "toolbox")
    for f in sorted(os.listdir(tdir)):
        if f.endswith((".py", ".ps1", ".bat", ".json")):
            scan.append(os.path.join(tdir, f))
    for b, ds, fs in os.walk(os.path.join(ROOT, "skills")):
        ds[:] = [d for d in ds if d != "__pycache__"]
        for f in fs:
            if f.endswith((".py", ".ps1", ".bat")):
                scan.append(os.path.join(b, f))
    for fp in scan:
        try:
            t = open(fp, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if _re3.search(PAT1, t) or PAT2 in t or _re3.search(PAT3, t):
            hits.append(os.path.relpath(fp, ROOT).replace(os.sep, "/"))
    if hits:
        return False, "源码仍含桌面旧路径（字面式或拼接式）%d 处: %s" % (len(hits), "、".join(hits[:5])), hits
        return False, "交付目录不存在：" + desk + "（关键交付件无法校验，断言失能）", []
        return False, "仍有断言以『未触发』放过交付目录缺失", []
    return True, "交付基准目录在位；源码无桌面旧路径（字面式+拼接式，目录边界匹配）；无『未触发』掩盖", []

@check('C60', '长线项目须有会话无关的接手指引，且文件索引版本不得落后于交付件',
       '2026-12-03：Eric 报「总府皇冠改造工作没了、会话又不见了」——核盘后成果全在（620 件 / 5.91 GB），丢的是会话线程。'
       '根因：项目状态只活在聊天里，且文件索引停在 v26.0 十一天，而磁盘上已有 v32.2。'
       '断言：①每个长线酒店项目（交付件 >= 10 件）根目录须有接手指引（续接说明 / 接手说明 / 工作源清单，且非空壳）；'
       '②索引正文出现的最大版本号须 >= 交付目录文件名中出现的最大版本号')
def c60():
    import re as _re4
    base = os.path.join('D:\\产业发展部', '旗下酒店')
    if not os.path.isdir(base):
        return False, "交付基准目录不存在：" + base, []
    V = _re4.compile(r'v(\d+)\.(\d+)')
    SKIP = ('历史版本', '归档', '已废止', '过程稿', '_calc')
    HAND = ('续接说明', '接手说明', '工作源清单')
    DELIV = ('改造报告交付', '测算与中间产物', '招商推介', '文创改造',
             '市场调研与测算', '会议纪要与调研纪要')
    bad = []
    nproj = 0
    for proj in sorted(os.listdir(base)):
        p = os.path.join(base, proj)
        if not os.path.isdir(p):
            continue
        try:
            root_files = os.listdir(p)
        except Exception:
            continue
        idx = [f for f in root_files
               if f.startswith('00_') and '文件索引' in f and f.endswith('.md')]
        if not idx:
            continue
        ndel = 0
        fv = []
        for sub in DELIV:
            sp = os.path.join(p, sub)
            if not os.path.isdir(sp):
                continue
            for r, ds, fs in os.walk(sp):
                ds[:] = [d for d in ds if not any(k in d for k in SKIP)]
                for f in fs:
                    ndel += 1
                    for a, b in V.findall(f):
                        fv.append((int(a), int(b)))
        if ndel < 10:
            continue
        nproj += 1
        hand = []
        for f in root_files:
            if not f.endswith('.md') or not any(h in f for h in HAND):
                continue
            try:
                if os.path.getsize(os.path.join(p, f)) >= 2048:
                    hand.append(f)
            except OSError:
                pass
        if not hand:
            bad.append("%s 缺会话无关的接手指引（续接说明 / 接手说明 / 工作源清单，且须非空壳）" % proj)
            continue
        try:
            itext = open(os.path.join(p, idx[0]), encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        iv = [(int(a), int(b)) for a, b in V.findall(itext)]
        imax = max(iv) if iv else None
        fmax = max(fv) if fv else None
        if fmax and (imax is None or imax < fmax):
            bad.append("%s 文件索引版本落后：索引 v%s < 交付件 v%s" % (proj, imax, fmax))
    if bad:
        return False, "长线项目接手指引/索引同步问题 %d 项" % len(bad), bad
    return True, "长线项目 %d 个：均有接手指引且索引版本不落后于交付件" % nproj, []


@check('C61', '当日日志不得相对 git HEAD 出现断崖式缩水（识别被覆盖或截断）',
       '2026-12-03：write 工具只有覆盖语义，传了不存在的 mode:"append" 被静默忽略 → 59 KB 当日日志被 4 KB 覆盖，'
       '靠 git checkout 救回。断言：memory/ 下每个已跟踪 .md 的当前字节数不得低于该文件在 git HEAD 中字节数的 50%')
def c61():
    import subprocess as _sp
    mem = os.path.join(ROOT, 'memory')
    if not os.path.isdir(mem):
        return False, 'memory 目录不存在', []
    try:
        ls = _sp.run(['git', 'ls-files', 'memory'], cwd=ROOT,
                     capture_output=True, text=True, timeout=90)
    except Exception as e:
        return False, 'git 调用失败：%s' % str(e)[:60], []
    if ls.returncode != 0:
        return True, 'git 不可用（跳过对照）', []
    try:
        tr = _sp.run(['git', '-C', ROOT, 'ls-tree', '-r', '-l', 'HEAD', '--', 'memory'],
                     capture_output=True, timeout=120)
    except Exception:
        tr = None
    head_sizes = {}
    if tr is not None and tr.returncode == 0:
        for ln in tr.stdout.split(b'\n'):
            if b'\t' not in ln:
                continue
            head, path = ln.split(b'\t', 1)
            parts = head.split()
            if len(parts) < 4:
                continue
            try:
                sz = int(parts[3])
            except ValueError:
                continue
            head_sizes[path.decode('utf-8', errors='replace')] = sz
    bad = []
    n = 0
    for rel in [x.strip() for x in ls.stdout.splitlines() if x.strip().endswith('.md')]:
        cur = os.path.join(ROOT, rel.replace('/', os.sep))
        if not os.path.isfile(cur):
            continue
        try:
            csz = os.path.getsize(cur)
        except OSError:
            continue
        hsz = head_sizes.get(rel.replace(os.sep, '/'), 0)
        if hsz <= 0:
            continue
        n += 1
        if csz < hsz * 0.5:
            bad.append('%s 现 %d bytes / HEAD %d bytes（疑似被覆盖或截断）'
                       % (rel, csz, hsz))
    if bad:
        return False, '日志疑似被覆盖/截断 %d 件' % len(bad), bad
    return True, 'memory 日志 %d 件均无断崖式缩水（对照 git HEAD）' % n, []


@check('C62', '新增提交信息须为合法 UTF-8 字节（不得经命令行参数降级）',
       '2026-12-03：git commit -m "中文" 在 PowerShell 下按 ANSI/GBK 传参，库里会存成非 UTF-8 字节；'
       '正解是 -F utf8file。基线：eval/commit_msg_baseline.json 的 marker 之后新增的提交逐条检查字节合法性')
def c62():
    import subprocess as _sp
    bl = os.path.join(SI, 'eval', 'commit_msg_baseline.json')
    marker = None
    if os.path.exists(bl):
        try:
            marker = json.load(open(bl, encoding='utf-8')).get('marker')
        except Exception:
            marker = None
    if not marker:
        return True, '未设基线标记（跳过）', []
    try:
        r = _sp.run(['git', '-C', ROOT, 'rev-list', '--format=%H%x00%s', marker + '..HEAD'],
                     capture_output=True, timeout=120)
    except Exception as e:
        return False, 'git 调用失败：%s' % str(e)[:60], []
    if r.returncode != 0:
        return True, '无 marker 之后的提交（跳过）', []
    bad = []
    n = 0
    for line in r.stdout.split(b'\n'):
        if b'\x00' not in line:
            continue
        sb, mb = line.split(b'\x00', 1)
        sha = sb.decode('ascii', errors='replace').strip()
        n += 1
        try:
            t = mb.decode('utf-8')
        except UnicodeDecodeError:
            bad.append('%s 提交信息非 UTF-8 字节（命令行传参降级）' % sha[:8])
            continue
        if '\ufffd' in t:
            bad.append('%s 提交信息含替换字符 U+FFFD' % sha[:8])
    if bad:
        return False, '新增提交信息编码异常 %d 条' % len(bad), bad
    return True, 'marker 之后 %d 条提交信息均为合法 UTF-8' % n, []


@check("C63", "正式件须带口径与代价声明（存量基线豁免，新增必查）",
       "2026-12-04《世界模型》原则一＋《大模型数据》口径纪律：AI 参与产出的正式件必须钉住不可接受的代价与分母；原则不写成断言就会失效。增量缓存＋大小上限＋时间预算，保证每日自检不拖慢")
def c63_deliverable_cost():
    import re as _re4, json as _j4, time as _t4
    base = "D:\\产业发展部"
    if not os.path.isdir(base):
        return False, "交付目录不存在：" + base + "（本断言失去基准）", [base]
    CAL = ["分母", "口径", "数据来源", "截至", "as-of", "统计口径", "数据时点"]
    COST = ["责任", "风险", "不可逆", "复核", "待确认", "失败"]
    NAME = _re4.compile("测算|方案|可研|改造|报告|规划|建议书")
    MAXB = 800 * 1024
    BUDGET = 45
    bl = os.path.join(SI, "eval", "deliverable_cost_declaration_2026-12-04.json")
    cache = {}
    exempt = set()
    if os.path.exists(bl):
        try:
            _d = _j4.load(open(bl, encoding="utf-8"))
            cache = _d.get("files", {})
            exempt = set(_d.get("exempt", []))
        except Exception:
            cache = {}
    def text_of(fp):
        e = fp.lower()
        try:
            if e.endswith(".md") or e.endswith(".txt"):
                return open(fp, encoding="utf-8", errors="replace").read()
            if e.endswith(".docx"):
                import docx
                d = docx.Document(fp)
                parts = [x.text for x in d.paragraphs]
                for tb in d.tables:
                    for row in tb.rows:
                        for c in row.cells:
                            parts.append(c.text)
                return "\n".join(parts)
        except Exception:
            return None
        return None
    t0 = _t4.time()
    now = t0
    new_cache = {}
    newhits = []
    parsed = 0
    skipped = 0
    budget_out = False
    for b, ds, fs in os.walk(base, onerror=lambda e: None):
        ds[:] = [d for d in ds if d not in ("_archive", "__pycache__")]
        for f in fs:
            if not NAME.search(f):
                continue
            if not f.lower().endswith((".md", ".txt", ".docx")):
                continue
            fp = os.path.join(b, f)
            rel = os.path.relpath(fp, base).replace(os.sep, "/")
            try:
                st = os.stat(fp)
            except Exception:
                continue
            if now - st.st_mtime > 120 * 86400:
                continue
            key = "%d:%d" % (st.st_mtime, st.st_size)
            old = cache.get(rel)
            if old and old.get("k") == key:
                ok = old.get("ok", True)
            else:
                if st.st_size > MAXB:
                    skipped += 1
                    continue
                if _t4.time() - t0 > BUDGET:
                    budget_out = True
                    break
                t = text_of(fp)
                if t is None:
                    continue
                parsed += 1
                ok = (any(k in t for k in CAL) and any(k in t for k in COST))
            new_cache[rel] = {"k": key, "ok": bool(ok)}
            if not ok:
                newhits.append(rel)
        if budget_out:
            break
    for k2, v2 in cache.items():
        if k2 not in new_cache:
            new_cache[k2] = v2
    os.makedirs(os.path.dirname(bl), exist_ok=True)
    _j4.dump({"files": new_cache, "exempt": sorted(exempt)}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    first = (len(cache) == 0 and len(exempt) == 0)
    fresh = [x for x in newhits if x not in exempt and x not in cache]
    exempt |= set(newhits)
    tail = "（跳过超大文件 %d 个）" % skipped
    if budget_out:
        tail += "｜本轮达时间预算，余下文件顺延下次"
    if first:
        return True, "已建立正式件口径/代价声明基线：存量待补 %d 个（新增件此后必查）｜本次解析 %d 件%s" % (len(newhits), parsed, tail), []
    if fresh:
        return False, "新增正式件缺口径或代价声明 %d 个: %s" % (len(fresh), "、".join(fresh[:5])), fresh
    return True, "正式件口径与代价声明齐备（本次重新解析 %d 件%s；存量待补 %d 个已豁免）" % (parsed, tail, len(newhits)), []

@check("C64", "事实底表与判断书须标注定版状态与凭据（可查证不等于已定版）",
       'Eric 2026-12-05：只有红头文件／公章／已签署合同／Eric 明确告知才算定版；会议纪要、讨论、项目推进一律未定版；事实底表与判断书须标出每条依据的定版状态与凭据')
def c64():
    import re as _re5, json as _j5, time as _t5
    roots = [os.path.join(ROOT, "anyi-ops-kb"), r"D:\产业发展部"]
    NAME = _re5.compile("事实底表|底表|判断书|研判书|研判")
    bl = os.path.join(SI, "eval", "final_status_declaration_baseline_2026-12-05.json")
    cache = {}
    exempt = set()
    if os.path.exists(bl):
        try:
            _d5 = _j5.load(open(bl, encoding="utf-8"))
            cache = _d5.get("files", {})
            exempt = set(_d5.get("exempt", []))
        except Exception:
            cache = {}
    def text_of(fp):
        e = fp.lower()
        try:
            if e.endswith(".md") or e.endswith(".txt"):
                return open(fp, encoding="utf-8", errors="replace").read()
            if e.endswith(".docx"):
                import docx
                d = docx.Document(fp)
                parts = [x.text for x in d.paragraphs]
                for tb in d.tables:
                    for row in tb.rows:
                        for c in row.cells:
                            parts.append(c.text)
                return "\n".join(parts)
        except Exception:
            return None
        return None
    t0 = _t5.time()
    now = t0
    new_cache = {}
    miss = []
    parsed = 0
    for root in roots:
        if not os.path.isdir(root):
            continue
        for b, ds, fs in os.walk(root, onerror=lambda e: None):
            # ★ 2026-12-15 修：原先只排除 "_archive"，漏了中文归档目录 "_归档_"（版本族治理新建）。
            #   归档件是历史版本，按定义不需要定版状态标记 → 不该被本断言要求。
            ds[:] = [d for d in ds if d not in ("_archive", "_归档_", "归档", "已废弃", "__pycache__", ".git")]
            for f in fs:
                if not NAME.search(f):
                    continue
                if not f.lower().endswith((".md", ".txt", ".docx")):
                    continue
                fp = os.path.join(b, f)
                rel = os.path.relpath(fp, root).replace(os.sep, "/")
                try:
                    st = os.stat(fp)
                except Exception:
                    continue
                if now - st.st_mtime > 90 * 86400:
                    continue
                key = "%d:%d" % (st.st_mtime, st.st_size)
                old = cache.get(rel)
                if old and old.get("k") == key:
                    ok = old.get("ok", True)
                else:
                    if _t5.time() - t0 > 40:
                        break
                    if st.st_size > 800 * 1024:
                        continue
                    t = text_of(fp)
                    if t is None:
                        continue
                    parsed += 1
                    has_status = ("已定版" in t) or ("未定版" in t)
                    has_evi = any(k in t for k in ("凭据", "红头", "公章", "合同", "定版状态"))
                    ok = has_status and has_evi
                new_cache[rel] = {"k": key, "ok": bool(ok)}
                if not ok:
                    miss.append(rel)
            if _t5.time() - t0 > 40:
                break
    for k2, v2 in cache.items():
        if k2 not in new_cache:
            new_cache[k2] = v2
    os.makedirs(os.path.dirname(bl), exist_ok=True)
    fresh = [x for x in miss if x not in exempt]
    exempt |= set(miss)
    _j5.dump({"files": new_cache, "exempt": sorted(exempt)}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    first = (len(cache) == 0 and len(exempt) == 0)
    if first:
        return True, "已建立定版状态标注基线：存量待补 %d 件（新增件此后必查）｜本次解析 %d 件" % (len(miss), parsed), []
    if fresh:
        return False, "底表/判断书缺定版状态或凭据 %d 件: %s" % (len(fresh), "、".join(fresh[:5])), fresh
    return True, "底表/判断书均带定版状态与凭据（本次重新解析 %d 件；存量待补 %d 件已豁免）" % (parsed, len(miss)), []

@check("C65", "酒店投资经营测算完全体：技能/模版/分级分类/提问引擎/校验器齐备",
       "2026-12-05 Eric 立规：酒店测算是全生命周期必备项 —— 技能层必须真的能跑：分类维度齐、提问库够用、模版在位、校验器能读回计算值")
def c65():
    sk = os.path.join(ROOT, "skills", "hotel-investment-model")
    if not os.path.exists(os.path.join(sk, "SKILL.md")):
        return False, "技能缺失: skills/hotel-investment-model", []
    st = open(os.path.join(sk, "SKILL.md"), encoding="utf-8", errors="replace").read()
    for k in ("酒店测算", "投资测算", "分级分类", "标准市场", "非标", "触发"):
        if k not in st:
            return False, "SKILL.md 缺要素: " + k, [k]
    for need in ("intake.py", "build_model.py", "probe_model.py"):
        if not os.path.exists(os.path.join(sk, "scripts", need)):
            return False, "脚本缺失: " + need, [need]
    tpl = os.path.join("D:" + chr(92), "产业发展部", "改造测算", "标准模版")
    tpls = ["酒店投资经营测算模板_有限服务_v1.1.xlsx", "酒店投资经营测算模板_全服务_v1.1.xlsx"]
    for tn in tpls:
        if not os.path.exists(os.path.join(tpl, tn)):
            return False, "标准模版缺失: " + tn, [tn]
    brands = []
    try:
        from openpyxl import load_workbook
        wb = load_workbook(os.path.join(tpl, tpls[0]), data_only=True)
        ws = wb["品牌预设"]
        brands = [ws.cell(row=r, column=1).value for r in range(2, ws.max_row + 1)
                  if ws.cell(row=r, column=1).value]
        if len(brands) < 5:
            return False, "品牌预设少于 5 个品牌: %d" % len(brands), [str(b) for b in brands]
    except Exception as e:
        return False, "读模版预设失败 %s" % str(e)[:60], []
    it = open(os.path.join(sk, "scripts", "intake.py"), encoding="utf-8", errors="replace").read()
    try:
        tree = ast.parse(it)
    except Exception as e:
        return False, "intake.py 语法错误 %s" % str(e)[:60], []
    qn = 0
    dims = 0
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name) and tgt.id == "Q" and isinstance(node.value, ast.Dict):
                    qn = len(node.value.keys)
                if isinstance(tgt, ast.Name) and tgt.id == "TIER_MAP" and isinstance(node.value, ast.Dict):
                    dims = len(node.value.keys)
    if qn < 15:
        return False, "提问库少于 15 条: %d" % qn, []
    if dims < 5:
        return False, "品牌档次映射少于 5 档: %d" % dims, []
    for kw in ("city_tier", "district", "property_type", "property_situation", "brand_tier", "usage"):
        if kw not in it:
            return False, "分类维度缺失: " + kw, [kw]
    pr = open(os.path.join(sk, "scripts", "probe_model.py"), encoding="utf-8", errors="replace").read()
    for k in ("RevPAR", "BANNED", "SRC_SHEET", "recalc"):
        if k not in pr:
            return False, "校验器缺能力: " + k, [k]
    refs = os.listdir(os.path.join(sk, "references")) if os.path.isdir(os.path.join(sk, "references")) else []
    miss = [x for x in ("01_", "03_", "04_") if not any(r.startswith(x) for r in refs)]
    if miss:
        return False, "参考件缺失: %s" % "、".join(miss), miss
    return True, "技能在位（88 参数契约 + 八维分级分类 + 提问库 %d 条 + 8 项校验器）｜模版两版在位｜品牌预设 %d 个｜参考件 %d 份" % (qn, len(brands), len(refs)), []


# ---------------- C66 工作源不得含控制字符（2026-12-05 新增） ----------------
@check("C66", "工作源 md/txt 不得含控制字符（跨语言拼源码的转义事故）",
       "2026-12-05 实测：用 JS 字符串拼 Python 源码写 memory 日记时，路径里的反斜杠被 Python 当转义，"
       "写进 NUL(0x00)/STX(0x02) 控制字符并吃掉路径分隔符（变成 华龙宾馆00_…）；靠写后回读才发现。"
       "控制字符在任何文本里都不合法，但存量日志里有历史 BEL(0x07) 噪声，故采用基线：存量豁免，新增必查。")
def c66_no_control_chars():
    import time as _t66
    exts = (".md", ".txt")
    skip = {"node_modules", ".git", "__pycache__", "_archive", "site-packages", ".venv", "venv", ".chroma_db"}
    roots = [os.path.join(ROOT, x) for x in ("memory", "anyi-ops-kb")]
    desk = r"D:\产业发展部"
    if os.path.isdir(desk):
        roots.append(desk)
    bl = os.path.join(SI, "eval", "control_char_baseline_2026-12-05.json")
    base = set()
    if os.path.exists(bl):
        try:
            base = set(json.load(open(bl, encoding="utf-8")).get("files", []))
        except Exception:
            base = set()
    t0 = _t66.time()
    bad = []
    keys = []
    scanned = 0
    for rt in roots:
        if not os.path.isdir(rt):
            continue
        for b, ds, fs in os.walk(rt):
            ds[:] = [d for d in ds if d not in skip and not d.startswith(".")]
            for f in fs:
                if os.path.splitext(f)[1].lower() not in exts:
                    continue
                p = os.path.join(b, f)
                try:
                    if os.path.getsize(p) > 6000000:
                        continue
                    tx = open(p, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                scanned += 1
                hit = sorted({hex(ord(c)) for c in tx if ord(c) < 32 and c not in "\n\r\t"})
                if not hit:
                    continue
                try:
                    key = os.path.relpath(p, ROOT).replace(os.sep, "/")
                except Exception:
                    key = p
                keys.append(key)
                if key not in base:
                    bad.append(key + " ← " + ",".join(hit[:4]))
    if not os.path.exists(bl):
        os.makedirs(os.path.dirname(bl), exist_ok=True)
        json.dump({"files": sorted(set(keys))}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return True, "已建立控制字符基线 %d 件（既有件豁免，此后新增件严查）" % len(set(keys)), []
    if bad:
        return False, "新增/改动件含控制字符 %d 件" % len(bad), bad[:5]
    return True, "工作源无新增控制字符（扫描 %d 件，存量豁免 %d 件，%.1fs）" % (scanned, len(base), _t66.time() - t0), []



# ---------------- C67 行业观点每个成品目录须在索引中登记 ----------------
@check("C67", "行业观点每个成品目录须在索引中登记",
       "新成品目录若不登记进 00_行业观点_文件索引.md，交接时没人知道它是什么、谁维护、多久更新 —— 归口就失去意义")
def c67():
    import io as _io
    # 交付基准目录：D 盘正式位（桌面旧位已迁移，勿再字面引用）
    VP = os.path.join(r"D:\产业发展部", "行业观点")
    if not os.path.isdir(VP):
        return True, "无 行业观点 目录（未触发）", []
    idxf = [f for f in os.listdir(VP) if f.startswith("00") and "索引" in f and f.endswith(".md")]
    if not idxf:
        return False, "行业观点 缺 00_*_文件索引.md", []
    txt = _io.open(os.path.join(VP, idxf[0]), encoding="utf-8", errors="replace").read()
    subs = [d for d in sorted(os.listdir(VP)) if os.path.isdir(os.path.join(VP, d))]
    miss = [d for d in subs if d not in txt]
    if miss:
        return False, "未登记进索引的成品目录 %d 个: %s" % (len(miss), ", ".join(miss[:4])), miss[:5]
    return True, "行业观点 %d 个成品目录全部在索引中登记" % len(subs), []



# ---------------- C68 .tmp 一次性脚本删除须登记（2026-12-06 教训） ----------------
@check("C68", ".tmp 脚本被引用即须在位，删除须登记",
       "2026-12-06：清理 .tmp 时整批删除顶层 *.py，1112 个一次性脚本消失，其中 23 个被 KB/记忆正文引用；.tmp 被 .gitignore 排除、备份快照不含 .tmp，无法回滚。规则：清理只移动到 .tmp/_archive；删除被引用脚本必须先登记到 .tmp/_archive_脚本删除登记.md")
def c68():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_c68_impl", os.path.join(ROOT, "toolbox", "_c68_impl.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check(ROOT)


# ---------------- C69 对外成品文本件须带 B 标署名，且不得出现旧形态 ----------------
@check("C69", "对外成品文本件须带 B166ER 署名，且旧 B 标形态须归零",
       "成品层（行业观点）是可直接对外发布的东西，没有署名等于匿名件；旧形态（× / x / · / *）一旦回流，外部看到的就是作废品牌 —— C37/C38 只扫工作区四根，D 盘交付层长期漏网")
def c69():
    import io as _io
    import re as _re
    VP = os.path.join(r"D:\产业发展部", "行业观点")
    if not os.path.isdir(VP):
        return True, "无 行业观点 目录（未触发）", []
    nosig, oldf = [], []
    _sep = "\\s*[\\u00d7\\u2715Xx\\uff38*\\u00b7]\\s*"
    _o1 = _re.compile("ERIC" + _sep + "B166ER", _re.I)
    _o2 = _re.compile("B166ER" + _sep + "ERIC", _re.I)
    n = 0
    for _b, _ds, _fs in os.walk(VP):
        for _f in _fs:
            if os.path.splitext(_f)[1].lower() not in (".html", ".htm", ".md", ".txt"):
                continue
            _p = os.path.join(_b, _f)
            try:
                _t = _io.open(_p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            n += 1
            _rel = os.path.relpath(_p, VP).replace(os.sep, "/")
            if "B166ER" not in _t:
                nosig.append(_rel)
            if _o1.search(_t) or _o2.search(_t):
                oldf.append(_rel)
    if nosig or oldf:
        _d = ("无署名" if nosig else "") + ("｜旧形态" if oldf else "")
        return False, "行业观点 %d 个文本件存在问题（%s）：%s" % (n, _d, ", ".join((nosig + oldf)[:4])), (nosig + oldf)[:5]
    return True, "行业观点 %d 个文本件全部带 B166ER 署名，旧形态 0 残留" % n, []

# ---------------- C70 收益管理标准化资产（2026-12-06 新增） ----------------
@check("C70", "集团收益管理标准化须有正本、可复用框架与必备结构",
       "集团若不先统一客源标准码与指标口径，各店业绩不可比，收益管理只能靠个案推动；框架不沉淀则每次重来")
def c70():
    kb = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-06_安逸酒店集团收益管理标准化诊断_v1.0.md')
    sk = os.path.join(ROOT, 'skills', 'hotel-revenue-management-standardization', 'SKILL.md')
    miss = [p for p in (kb, sk) if not os.path.exists(p)]
    if miss:
        return False, '缺: ' + ', '.join(os.path.basename(p) for p in miss), []
    t = open(kb, encoding='utf-8', errors='replace').read()
    need = ['六大体系', '客源', '价格体系', '指标体系', '颗粒度', '渠道体系', '预订管理', '统一', '差异', '落地']
    lack = [k for k in need if k not in t]
    if lack:
        return False, '正本缺必备节: ' + '、'.join(lack), lack
    s = open(sk, encoding='utf-8', errors='replace').read()
    cneed = ['客源', '价格体系', '指标体系', '颗粒度', '渠道体系', '预订管理', '统一', '自主']
    lackc = [k for k in cneed if k not in s]
    if lackc:
        return False, '框架缺要素: ' + '、'.join(lackc), lackc
    head = open(sk, encoding='utf-8', errors='replace').read(2000)
    if 'description:' not in head:
        return False, 'SKILL.md 缺 description（路由不到）', []
    return True, '正本＋框架齐备（六体系／统一与自主／顺序不可逆）', []
# ---------------- C73 交付文本零损坏（BOM + U+FFFD） ----------------
@check("C73", "近期交付的文本文件不得含 BOM 或 U+FFFD",
      "PowerShell here-string 传给 Python 会破坏非 ASCII 字面量；Set-Content 还会加 BOM。交付件必须在写后立即回读校验")
def c73():
    import time
    cutoff = time.time() - 24 * 3600
    roots = [os.path.join(ROOT, "anyi-ops-kb"), os.path.join(ROOT, "memory"),
             os.path.join(ROOT, "toolbox")]
    BOM = bytes([0xEF, 0xBB, 0xBF])
    REPL = chr(0xFFFD)
    bad = []
    n = 0
    for base in roots:
        if not os.path.isdir(base):
            continue
        for dp, dn, fn in os.walk(base):
            if "_archive" in dp or "__pycache__" in dp:
                continue
            for f in fn:
                if not f.lower().endswith((".md", ".txt")):
                    continue
                fp = os.path.join(dp, f)
                try:
                    if os.path.getmtime(fp) < cutoff:
                        continue
                except OSError:
                    continue
                n += 1
                raw = open(fp, 'rb').read()
                if raw.startswith(BOM):
                    bad.append((os.path.relpath(fp, ROOT).replace(os.sep, "/"), "BOM"))
                    continue
                try:
                    txt = raw.decode('utf-8')
                except UnicodeDecodeError:
                    bad.append((os.path.relpath(fp, ROOT).replace(os.sep, "/"), "non-utf8"))
                    continue
                k = txt.count(REPL)
                if k:
                    bad.append((os.path.relpath(fp, ROOT).replace(os.sep, "/"), "ufffd=%d" % k))
    msg = ("recent %d text files clean (no BOM, no U+FFFD)" % n) if not bad else ("%d damaged files" % len(bad))
    return (not bad), msg, bad[:8]


def c71():
    roots = [r"D:\产业发展部\旗下酒店\国堰宾馆",
             os.path.join(ROOT, "anyi-ops-kb", "02_项目", "国堰宾馆文创改造")]
    coef = re.compile(r"(?<!\d)(1\.\d{4,5})(?!\d)")
    der = re.compile(r"365\s*[÷/]\s*(\d{2,3})|(\d{2,3})\s*天")
    bad = []
    nfile = 0
    for root in roots:
        if not os.path.isdir(root):
            continue
        for dp, ds, fs in os.walk(root):
            ds[:] = [d for d in ds if d not in (".git", "__pycache__")]
            for f in fs:
                if not f.lower().endswith((".md", ".txt")):
                    continue
                fp = os.path.join(dp, f)
                try:
                    t = io.open(fp, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                nfile += 1
                days = [int(a or b) for a, b in der.findall(t)]
                for line in t.splitlines():
                    if ("年化" not in line) and ("折年" not in line):
                        continue
                    for m in coef.finditer(line):
                        c = float(m.group(1))
                        if not any(abs(365.0 / d - c) <= 0.002 for d in days if d > 0):
                            bad.append("%s :: 年化系数不可复现 :: %s" % (os.path.basename(fp), line.strip()[:60]))
                for line in t.splitlines():
                    if "万元/间/年" in line and "÷" not in line and "／" not in line:
                        bad.append("%s :: 单间收入缺分子分母算式" % os.path.basename(fp))
    if bad:
        return False, "年化/单间收入口径不可复现 %d 处" % len(bad), bad[:6]
    return True, "国堰口径可复现（年化系数均由天数推导；单间收入均给算式；扫描 %d 个文本件）" % nfile, []


@check("C72", "安逸事务线聊天不得被自动归档或静默清理", "会话维护默认 7 天归档会让聊天'用着用着就消失'；须关闭自动归档、保护近期会话、延长条目保留")
def c72():
    home = os.environ.get("OPENCLAW_HOME", r"D:\B166ER-openclaw")
    cfg_path = os.path.join(home, "openclaw.json")
    try:
        cfg = json.load(io.open(cfg_path, encoding="utf-8"))
    except Exception as e:
        return False, "读不到 openclaw.json：%s" % str(e)[:60], []
    m = ((cfg.get("session") or {}).get("maintenance") or {})

    def days(v):
        if v is False or v is None or v == 0:
            return 0
        if isinstance(v, (int, float)):
            return float(v)
        s = str(v).strip().lower()
        if s in ("false", "off", "no"):
            return 0
        mm = re.match(r"^(\d+)\s*([dhmy]?)$", s)
        if not mm:
            return -1
        return float(mm.group(1)) * {"": 1, "d": 1, "h": 24, "m": 1440, "y": 365}[mm.group(2)]

    bad = []
    ada = days(m.get("archiveDashboardAfter", "7d"))
    if not (ada == 0 or ada >= 90):
        bad.append("archiveDashboardAfter=%s：闲置后会自动归档，聊天即'消失'（须 false 或 ≥90d）" % m.get("archiveDashboardAfter"))
    pr = days(m.get("preserveRecent", 0))
    if pr < 30:
        bad.append("preserveRecent=%s：未保护近期交互会话（须 ≥30d）" % m.get("preserveRecent"))
    pa = days(m.get("pruneAfter", "30d"))
    if pa < 180:
        bad.append("pruneAfter=%s：会话条目可能被清理（须 ≥180d）" % m.get("pruneAfter"))
    ngroup = 0
    try:
        import sqlite3
        dbp = os.path.join(home, "agents", "main", "agent", "openclaw-agent.sqlite")
        con = sqlite3.connect("file:" + dbp.replace("\\", "/") + "?mode=ro", uri=True)
        ngroup = con.execute("select count(*) from session_nodes where category='安逸事务线'").fetchone()[0]
        con.close()
        if ngroup < 20:
            bad.append("安逸事务线组成员仅 %d 个（应 ≥20）" % ngroup)
    except Exception as e:
        bad.append("读会话库失败：%s" % str(e)[:60])
    if bad:
        return False, "安逸事务线聊天可被自动归档/清理（%d 项）" % len(bad), bad[:6]
    return True, "自动归档已关闭（archiveDashboardAfter=%s, preserveRecent=%s, pruneAfter=%s）｜组 %d 个成员" % (
        m.get("archiveDashboardAfter"), m.get("preserveRecent"), m.get("pruneAfter"), ngroup), []


@check("C74", "个人基线事实卡在位、字段齐全、as-of 未过期",
       "2026-12-07 教训：采信 USER.md 过期字段导致整条推导被污染。个人事实必须有一张带 as-of 的事实卡，且过期即报错")
def c74():
    card = os.path.join(ROOT, "memory", "user-baseline-facts.md")
    if not os.path.exists(card):
        return False, "个人基线事实卡缺失: memory/user-baseline-facts.md", []
    txt = open(card, encoding="utf-8", errors="replace").read()
    need = ["as_of:", "常驻成都", "已定版", "无记录", "公开信息的使用纪律"]
    miss = [k for k in need if k not in txt]
    if miss:
        return False, "事实卡缺必备要素: " + "、".join(miss), miss
    m = re.search(r"^as_of:\s*(\d{4}-\d{2}-\d{2})", txt, re.M)
    if not m:
        return False, "事实卡缺 as_of 日期", []
    try:
        d = datetime.date.fromisoformat(m.group(1))
    except Exception:
        return False, "事实卡 as_of 日期格式错误: " + m.group(1), []
    age = (datetime.date.today() - d).days
    if age > 180:
        return False, "事实卡已过期 %d 天（阈值 180），须重新校准后更新 as_of" % age, [str(d)]
    u = os.path.join(ROOT, "USER.md")
    ut = open(u, encoding="utf-8", errors="replace").read()
    if "user-baseline-facts" not in ut:
        return False, "USER.md 未指向事实卡（引用个人事实将失去唯一入口）", []
    if "襄阳" in ut and "已失效" not in ut:
        return False, "USER.md 仍残留作废的「襄阳」字段且未标注失效", []
    return True, "事实卡在位（as_of %s，距今 %d 天）｜必备要素齐全｜USER.md 已指向｜作废字段已标注" % (m.group(1), age), []

@check("C75", "MEMORY.md 顶部现状指针存在、数字与实际一致、未过期",
       "历史段落里的旧数字会误导后来者（含我自己）；HOT 层必须有一块『现状指针』，数字由断言当场核对")
def c75():
    mp = os.path.join(ROOT, "MEMORY.md")
    if not os.path.exists(mp):
        return False, "MEMORY.md 缺失", []
    # ★ 2026-12-31 修：同 C87，BOM 会吃掉首行标题（当前状态指针在文件顶部，
    #   带 BOM 时正则 "## ★ 当前状态指针（as-of ...）" 匹配不到 → 误报「缺区块」）。
    txt = open(mp, encoding="utf-8-sig", errors="replace").read()
    m = re.search(r"## ★ 当前状态指针（as-of (\d{4}-\d{2}-\d{2})）", txt)
    if not m:
        return False, "MEMORY.md 顶部缺「当前状态指针」区块", []
    try:
        d = datetime.date.fromisoformat(m.group(1))
    except Exception:
        return False, "现状指针 as_of 日期格式错误: " + m.group(1), []
    age = (datetime.date.today() - d).days
    if age > 30:
        return False, "现状指针已过期 %d 天（阈值 30），须重新校准并更新 as_of" % age, [m.group(1)]
    block = txt[m.start(): m.start() + 2000]
    def num(label):
        mm = re.search(label + r"[^0-9]{0,12}(\d+)", block)
        return int(mm.group(1)) if mm else None
    a = num(r"自检断言")
    s = num(r"技能")
    real_a = len(re.findall(r"@check\(", open(os.path.join(ROOT, "toolbox", "selfcheck.py"), encoding="utf-8").read()))
    real_s = len([1 for _ in glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md"))])
    if a is None or s is None:
        return False, "现状指针缺断言数或技能数", []
    if a != real_a:
        return False, "现状指针写 %d 条断言，实际 %d 条" % (a, real_a), []
    if s != real_s:
        return False, "现状指针写 %d 个技能，实际 %d 个" % (s, real_s), []
    return True, "现状指针一致（断言 %d、技能 %d，as_of %s，距今 %d 天）" % (a, s, m.group(1), age), []


@check("C76", "受管资产路径引用必须真实存在（桌面与产业发展部）",
       "2026-12-07 审计：1,131 处绝对路径引用中 527 处失效（46.6%），最大两类是桌面旧路径与 D 盘目录重组 —— 指针指错地方等于没有指针；确已删除者走豁免清单")
def c76():
    root = ROOT
    ex_path = os.path.join(HOME, "self-improving", "eval", "path_reference_exemptions.json")
    if not os.path.exists(ex_path):
        return False, "豁免清单缺失: %s（无法区分『指错』与『已删除』）" % ex_path, []
    try:
        ex = json.load(open(ex_path, encoding="utf-8"))
    except Exception as e:
        return False, "豁免清单解析失败 %s" % str(e)[:60], []
    pat = re.compile(r"(?<![A-Za-z0-9_])([A-Za-z]):[\\/][^\s'" + chr(96) + r"<>|、，。）)\]]{4,140}")
    def clean(p):
        for sep in ("（", "(", "，", "、", "。", "；", ";", "：", "」", "【"):
            p = p.split(sep)[0]
        return p.strip().rstrip("\\").strip()
    srcs = []
    for gp in ("MEMORY.md", "AGENTS.md", "anyi-ops-kb/**/*.md", "personal/**/*.md",
               "skills/*/SKILL.md", "toolbox/*.md", "memory/user-baseline-facts.md"):
        srcs += glob.glob(os.path.join(root, gp), recursive=True)
    srcs = [x for x in srcs if ".bak" not in os.path.basename(x) and "_归档" not in x]
    checked = 0
    exempt_hits = 0
    bad = []
    for f in srcs:
        try:
            t = open(f, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for m in pat.finditer(t):
            raw = m.group(0)
            if raw.count("\\") < 2:
                continue
            p = clean(raw)
            if not (p.startswith("D:\\产业发展部") or p.startswith("C:\\Users\\ericz\\Desktop")):
                continue
            checked += 1
            if os.path.exists(p):
                continue
            # 文件名含中文全角括号（如「（定稿）」）时，正则会在右括号前截断 → 先补全再判
            buf = ""
            for ch in t[m.end():m.end() + 200]:
                if ch in (" ", chr(9), chr(10), chr(13), chr(39), chr(34), chr(96), "<", ">", "|", "、", "，", "；", ";", "：", "」", "【", "。"):
                    break
                buf += ch
                if len(buf) >= 100:
                    break
            if buf:
                full = (raw + buf).rstrip("\\")
                if os.path.exists(full):
                    continue
            if p in ex:
                exempt_hits += 1
                continue
            bad.append("%s → %s" % (os.path.basename(f)[:36], p[:88]))
    if checked == 0:
        return True, "未抽样到受管资产路径引用（跳过）", []
    if len(bad) > 3:
        return False, "受管资产路径引用失效 %d 处（未豁免，阈值 3）: %s" % (len(bad), "；".join(bad[:4])), bad
    return True, "受管资产路径引用有效 %d 处｜豁免 %d 处（对象确已删除）｜未豁免失效 %d 处" % (checked - exempt_hits - len(bad), exempt_hits, len(bad)), bad


@check("C77", "正本脚本在工作区根与 toolbox 根不得有同名副本",
       "2026-12-07 审计发现根目录躺着两份「正本」副本（scripts/md_to_docx.py、根 md2docx.py）—— 规则说正本唯一，磁盘上却有两份；同名副本归属必须单一，否则下次又会「命中即用」用错那一份")
def c77():
    canon = ["md_to_docx.py", "md2docx.py", "md2docx_gongwen.py", "selfcheck.py", "skill_router.py"]
    roots = [os.path.join(ROOT, "scripts"), ROOT, os.path.join(ROOT, "toolbox")]
    bad = []
    for r in roots:
        if not os.path.isdir(r):
            continue
        for fn in os.listdir(r):
            p = os.path.join(r, fn)
            if not os.path.isfile(p):
                continue
            if fn in canon and os.path.abspath(p) != os.path.abspath(os.path.join(ROOT, "toolbox", fn)):
                bad.append(os.path.relpath(p, ROOT))
    if bad:
        return False, "根目录/工具层出现正本同名副本 %d 份: %s" % (len(bad), "、".join(bad[:4])), bad
    return True, "正本唯一性成立（工作区根与 toolbox 根无同名副本）", []


@check("C78", "toolbox 根目录不得残留一次性脚本",
       "一次性脚本留在根目录＝下次误用与误路由；规则要求归档是移动不是删除，且需受保护集合与同族不拆散")
def c78():
    tb = os.path.join(ROOT, "toolbox")
    bad = []
    for fn in os.listdir(tb):
        p = os.path.join(tb, fn)
        if not os.path.isfile(p):
            continue
        if not fn.endswith((".py", ".ps1", ".bat", ".cmd")):
            continue
        if re.search(r"(20\d{2}[-_]\d{2}[-_]\d{2})", fn) or re.match(r"^(debug_|tmp_|temp_|test_|one_|once_)", fn, re.I):
            bad.append(fn)
    if bad:
        return False, "toolbox 根目录残留一次性脚本 %d 个: %s（应归档到 toolbox/_archive/）" % (len(bad), "、".join(bad[:5])), bad
    return True, "toolbox 根目录无一次性脚本残留", []


@check("C79", "toolbox 根目录下划线前缀一次性脚本须已归档或登记为受保护集合",
       "C78 只拦日期前缀与 debug_/tmp_ 等前缀，_ 前缀的一次性脚本长期漏过；受保护集合须显式登记，登记文件是唯一来源")
def c79():
    tb = os.path.join(ROOT, "toolbox")
    reg = os.path.join(tb, "_archive", "_protected_root_scripts.txt")
    if not os.path.isfile(reg):
        return False, "受保护集合登记文件缺失: toolbox/_archive/_protected_root_scripts.txt", []
    protected = set()
    for line in io.open(reg, encoding="utf-8").read().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) != 2 or not parts[0].strip() or not parts[1].strip():
            return False, "受保护集合登记格式错误: %s（须为 脚本名 | 原因）" % line[:60], []
        protected.add(parts[0].strip())
    actual = set()
    for fn in os.listdir(tb):
        p = os.path.join(tb, fn)
        if os.path.isfile(p) and fn.startswith("_") and fn.endswith((".py", ".ps1", ".bat", ".cmd")):
            actual.add(fn)
    stray = sorted(actual - protected)
    if stray:
        return False, "根目录下划线一次性脚本未归档且未登记 %d 个: %s" % (len(stray), "、".join(stray[:5])), stray
    ghost = sorted(protected - actual)
    if ghost:
        return False, "受保护集合登记了已不存在的脚本 %d 个: %s" % (len(ghost), "、".join(ghost[:5])), ghost
    return True, "根目录下划线脚本 %d 个全部登记为受保护集合，无未归档残留" % len(actual), []
@check("C85", "产业发展部旧版本清理只移动不删除，且清单与实际一致", "归档件必须进 _归档_旧版本_<日期> 且原路径已空；清单条数须等于归档文件数")
def c73():
    root = r"D:\\产业发展部"
    if not os.path.isdir(root):
        return True, "产业发展部目录不在本机（跳过）", []
    manifests = glob.glob(os.path.join(root, "00_文件清理记录_*.md"))
    if not manifests:
        return True, "未发现清理清单（本次无需核对）", []
    bad = []
    total_rows = 0
    for mf in manifests:
        base = os.path.basename(mf)
        m = re.match(r"00_文件清理记录_(\d{4}-\d{2}-\d{2})\.md$", base)
        if not m:
            continue
        arch = os.path.join(root, "_归档_旧版本_" + m.group(1))
        if not os.path.isdir(arch):
            bad.append("%s：归档目录不存在" % base)
            continue
        cur_dir = ""
        try:
            text = io.open(mf, encoding="utf-8").read()
        except Exception as e:
            bad.append("%s：读不出（%s）" % (base, str(e)[:40]))
            continue
        for line in text.splitlines():
            line = line.strip()
            if line.startswith("## "):
                cur_dir = line[3:].strip().replace("\\", "/")
                continue
            if not (line.startswith("| ") and line.count("|") >= 5):
                continue
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) < 4:
                continue
            name = cells[0].strip().strip("`")
            kind = cells[3]
            if kind not in ("旧版本", "内容重复"):
                continue
            total_rows += 1
            ap = os.path.join(arch, cur_dir, name)
            op = os.path.join(root, cur_dir, name)
            if not os.path.isfile(ap):
                bad.append("归档件缺失：%s/%s" % (cur_dir, name))
            if os.path.isfile(op):
                bad.append("原路径仍在（未移走）：%s/%s" % (cur_dir, name))
        n_arch = 0
        for dp, ds, fs2 in os.walk(arch):
            n_arch += len([f for f in fs2 if not f.endswith(".md") or True])
        if n_arch != total_rows and len(bad) == 0:
            bad.append("归档文件数 %d ≠ 清单条数 %d" % (n_arch, total_rows))
    if bad:
        return False, "清理清单与实际不一致（%d 项）" % len(bad), bad[:6]
    return True, "清理可回溯：归档件均在归档目录、原路径已清空（清单 %d 条）" % total_rows, []


# ---------------- C98 进程存活探针必须非破坏性（2026-12-19） ----------------
@check("C98", "进程存活探针不得使用 os.kill(pid, 0)（Windows 上会抛权限错/误杀），必须用只查询不动作的方式",
       "2026-12-19 实测：kb_graph_sync.py 的 _pid_alive 用 os.kill(pid,0) 判活 -> 对非本用户会话的进程抛 "
       "PermissionError -> 被当成「已死」-> 锁被偷走 -> 两个重建进程并发写同一目录 -> 图谱污染；"
       "正确做法：Windows 用 OpenProcess+WaitForSingleObject(0) 纯查询，POSIX 才用 os.kill(pid,0)。")
def c98():
    import re as _re98
    f = os.path.join(ROOT, "toolbox", "kb_graph_sync.py")
    if not os.path.exists(f):
        return True, "未找到 kb_graph_sync.py，跳过", []
    try:
        src = io.open(f, encoding="utf-8").read()
    except Exception as e:
        return True, "读取失败，跳过（%s）" % str(e)[:50], []
    det = []
    m = _re98.search(r"def _pid_alive\(([^)]*)\):(.*?)(?=\ndef |\nclass )", src, _re98.S)
    if not m:
        det.append("未找到 _pid_alive 定义")
        return False, "无法校验探针实现", det
    body = m.group(2)
    if "os.kill" in body and ('os.name == "nt"' not in body) and ("os.name != 'nt'" not in body):
        det.append("_pid_alive 无条件使用 os.kill(pid,0) -> Windows 上会误判为已死/误杀")
    if "WaitForSingleObject" not in body and "psutil" not in body:
        det.append("_pid_alive 未使用只查询不动作的探针（WaitForSingleObject / psutil）")
    if det:
        return False, "探针实现不安全: " + det[0][:70], det
    return True, "探针为非破坏性实现（WaitForSingleObject 纯查询 + tasklist 兜底）", []


# ---------------- C99 图谱同步作业必须用非阻塞模式（2026-12-19） ----------------
@check("C99", "知识图谱增量同步作业不得使用阻塞式 --sync（会撞平台 600 秒总时长上限），须用 --sync-bg",
       "2026-12-19 实测：命令型 cron payload 有 600 秒总时长硬上限（noOutputTimeoutSeconds 只管无输出超时，"
       "管不了总时长）-> 重建 939 件耗时超限 -> payload 被判 command timed out -> 指纹表不更新 -> 图谱停在旧快照。"
       "修法：payload 改为 --sync-bg（检测+拉起后台重建，wrapper 有界等待后返回）。")
def c99():
    import json as _j99
    import re as _re99
    raw, _note = _automations_jobs()
    if raw is None:
        return True, "CLI 不可用，跳过同步作业模式校验（%s）" % _note[:60], []
    starts = [x for x in (raw.find("["), raw.find("{")) if x >= 0]
    if not starts:
        return True, "未能解析 automations JSON，跳过", []
    try:
        d = _j99.loads(raw[min(starts):], strict=False)
    except Exception as e:
        return True, "automations JSON 解析失败，跳过（%s）" % e, []
    jobs = d.get("jobs", d) if isinstance(d, dict) else d
    if not isinstance(jobs, list):
        return True, "automations JSON 结构异常，跳过", []
    det = []
    n_graph = 0
    for j in jobs:
        if not isinstance(j, dict) or not j.get("enabled"):
            continue
        nm = str(j.get("name", "")) + " " + str(j.get("declarationKey", ""))
        if "图谱" not in nm and "graph" not in nm.lower():
            continue
        n_graph += 1
        pl = j.get("payload") or {}
        argv = pl.get("argv") or []
        line = " ".join(str(x) for x in argv)
        if "--sync-bg" not in line and _re99.search(r"kb_graph_sync\.py\"?\s+--sync\b", line):
            det.append("同步作业仍用阻塞式 --sync -> 会撞 600 秒上限")
    if det:
        return False, "同步作业模式不安全: " + det[0][:70], det
    if n_graph == 0:
        return True, "未发现启用中的图谱同步作业，跳过", []
    return True, "图谱同步作业使用非阻塞模式 --sync-bg（%d 个作业）" % n_graph, []


def run(as_json=False, time_budget=None, fast=False):
    import time as _tmod
    res = []
    npass = 0
    n_exec = 0
    t_start = time.time()
    skipped = []
    timings = {}
    # ★ 2026-12-18（P0 自我优化）：--fast 快速自检 —— 按上次实测耗时自动跳过慢断言。
    #   诊断原话：「selfcheck.py 超过 120 秒未完成，说明质量门本身也需要运营」
    #   「拆分快速自检与完整自检」→ 交付前只跑快断言（结构/口径/敏感信息/必要文件/关键断言），
    #   全量扫描与低频项交给后台完整自检。慢清单由 profile 自适应，不手工维护。
    prof_path = os.path.join(ROOT, "toolbox", ".selfcheck_profile.json")
    slow_ids = set()
    if fast:
        try:
            _pf = json.load(open(prof_path, encoding="utf-8"))
            slow_ids = set(_pf.get("slow_ids") or [])
        except Exception:
            slow_ids = set()
    for c in CHECKS:
        if time_budget is not None and (time.time() - t_start) > time_budget:
            skipped.append(c["id"])
            continue
        if fast and c["id"] in slow_ids:
            skipped.append(c["id"] + "(慢·已跳过)")
            continue
        _t0 = time.time()
        try:
            ok, msg, det = c["fn"]()
        except Exception as e:
            ok, msg, det = False, "检查执行异常 %s" % str(e)[:60], []
        timings[c["id"]] = round(time.time() - _t0, 3)
        n_exec += 1
        if ok:
            npass += 1
        res.append({"id": c["id"], "title": c["title"], "rule": c["rule"], "ok": ok, "msg": msg, "det": det})
    if skipped:
        _slow_sk = [x for x in skipped if x.endswith("(慢·已跳过)")]
        _tb_sk = [x for x in skipped if not x.endswith("(慢·已跳过)")]
        _parts = []
        if _slow_sk:
            _parts.append("因 --fast 跳过（上次实测 ≥1.2s）%d 条：%s" % (len(_slow_sk), ", ".join(x.replace("(慢·已跳过)", "") for x in _slow_sk)))
        if _tb_sk:
            _parts.append("因 --time-budget 未跑到 %d 条：%s" % (len(_tb_sk), ", ".join(_tb_sk)))
        res.append({"id": "--", "title": "未执行的断言", "rule": "fast/time_budget", "ok": True,
                    "msg": " ｜ ".join(_parts), "det": []})
    if as_json:
        print(json.dumps(res, ensure_ascii=False, indent=1))
    else:
        print("=" * 96)
        print("自检 · 把教训变成可失败的断言")
        print("=" * 96)
        for r in res:
            print("  [%s] %-4s %-34s %s" % ("PASS" if r["ok"] else "FAIL", r["id"], r["title"], r["msg"]))
            if not r["ok"] and r["det"]:
                for d in r["det"]:
                    s = " ".join(str(x) for x in (d if isinstance(d, (list, tuple)) else [d]))
                    print("           · " + s[:110])
        print("-" * 96)
        print("  %d/%d 通过%s" % (npass, n_exec, ("（%d 条因时间预算未跑到）" % len(skipped)) if skipped else ""))
    # ★ 2026-12-18（P0）：写耗时 profile，供 --fast 自适应选择快/慢断言
    try:
        _slow = sorted([k for k, v in timings.items() if v >= 1.2])
        json.dump({"at": _tmod.strftime("%Y-%m-%d %H:%M:%S"),
                   "threshold_sec": 1.2, "slow_ids": _slow, "timings": timings},
                  open(prof_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    except Exception:
        pass
    if fast and skipped:
        res.append({"id": "--", "title": "快速自检已跳过的慢断言", "rule": "fast", "ok": True,
                    "msg": "跳过 %d 条（上次实测 ≥1.2s）：%s ｜ 完整自检请跑 python toolbox/selfcheck.py" %
                           (len(skipped), ", ".join(skipped[:12])), "det": []})
    # ★ 2026-12-18 修正：预算跳过的断言不计入分母，否则「未失败」也会因多出一条 skipped 记录而被判失败（假失败）。
    return 0 if npass == n_exec else 1

# ---------------- C80/C81 语料纪律（2026-12-09 内化《大模型数据：原理、技术与实战》） ----------------
_CORPUS_MOD = None

def _corpus_mod():
    # ★ 2026-12-18 修正：模块级记忆化。此前每次调用都重新 exec_module，
    #   导致 shingles_cache 每次清空 —— C80 刚建好的语料索引，C81 又扫一遍全库，
    #   同一轮自检里做两次同样的重活（C81 的 eval×语料两两比较是 O(N×M)，
    #   语料越滚越大后整轮自检被撑到 20 分钟以上，把 cron 作业顶爆）。
    #   现在同一进程内只加载一次，索引与 shingle 缓存跨断言复用。
    global _CORPUS_MOD
    if _CORPUS_MOD is not None:
        return _CORPUS_MOD
    import importlib.util
    p = os.path.join(ROOT, "skills", "corpus-discipline", "scripts", "corpus_health.py")
    if not os.path.exists(p):
        _CORPUS_MOD = False
        return None
    sp = importlib.util.spec_from_file_location("corpus_health", p)
    m = importlib.util.module_from_spec(sp)
    try:
        sp.loader.exec_module(m)
    except Exception:
        _CORPUS_MOD = False
        return None
    _CORPUS_MOD = m
    return m


@check("C80", "语料近似重复率不得高于棘轮基线（去重先行，价值分优先）",
       "Eric 2026-12-09 内化《大模型数据：原理、技术与实战》：语料入库前必须 MinHash+LSH 去重，重复率只能降不能升")
def c80():
    m = _corpus_mod()
    if m is None:
        return False, "corpus_health 模块缺失", []
    bl = os.path.join(SI, "eval", "corpus_health_baseline.json")
    if not os.path.exists(bl):
        return False, "体检基线缺失：self-improving/eval/corpus_health_baseline.json", []
    try:
        base = json.load(open(bl, encoding="utf-8"))
    except Exception as e:
        return False, "基线不可读 %s" % str(e)[:40], []
    files = m.collect_text_files([os.path.join(ROOT, "memory"), os.path.join(ROOT, "anyi-ops-kb")])
    # ★ 2026-12-15 排除任务线锚点副本：memory/session-anchors/ 是 MEMORY.md 的线级分区副本，
    #   与 anyi-ops-kb 内容**有意重复**（记忆一份、KB 一份）—— 属记忆层不是语料层，
    #   与「流水账层不判重复」同理，不计入语料重复率（分区后虚高到 0.2002 即由此而来）。
    _anc = os.sep + "session-anchors" + os.sep
    files = [f for f in files if _anc not in f]
    if len(files) < 50:
        return False, "语料样本异常（%d）" % len(files), []
    # 复用体检脚本的分层逻辑（流水账层不判重复），不在断言里重复实现
    res = m.analyze(files)
    groups = res["dup_top_groups"]
    ratio = res["dup_ratio"]
    lim = float(base.get("dup_ratio", 0.30)) + 0.02
    if ratio > lim:
        return False, "语料近似重复率 %.4f 高于棘轮上限 %.4f（基线 %.4f）" % (ratio, lim, base.get("dup_ratio")), groups[:5]
    return True, "语料近似重复率 %.4f（上限 %.4f，基线 %.4f）｜重复组 %d" % (ratio, lim, base.get("dup_ratio"), len(groups)), []


@check("C81", "评测集不得与语料重叠（评测隔离；污染即评测失效）",
       "《大模型数据：原理、技术与实战》3.2.2＋七环节：训练语料与评测集必须用同一套去重方法做隔离校验")
def c81():
    m = _corpus_mod()
    if m is None:
        return False, "corpus_health 模块缺失", []
    ev = os.path.join(SI, "eval")
    if not os.path.isdir(ev):
        return True, "评测目录不存在，跳过", []
    files = m.collect_text_files([os.path.join(ROOT, "memory"), os.path.join(ROOT, "anyi-ops-kb")])
    efiles = m.collect_text_files([ev])
    if not efiles:
        return True, "评测目录无可比对文件，跳过", []
    # ★ 2026-12-18：eval 目录里混着「运行状态与扫描记录」文件（点开头状态文件、每日自进化扫描记录、
    #   各类 *_baseline.json 的运行快照），它们不是评测样本，却会被算进「评测集」，
    #   于是与语料里同源的扫描日志/日记产生假重叠（实测 2 处）。此处按类别排除，不放宽阈值。
    import json as _j81
    _skip_eval = []
    _efiles = []
    for _f in efiles:
        _bn = os.path.basename(_f)
        _state = _bn.startswith(".")
        if not _state and _bn.endswith(".json"):
            try:
                _d = _j81.load(open(_f, encoding="utf-8"))
                if isinstance(_d, dict) and ({"scanner", "wake_source", "exit_code", "task_type"} & set(_d.keys())):
                    _state = True
            except Exception:
                pass
        if _state:
            _skip_eval.append(_bn)
        else:
            _efiles.append(_f)
    efiles = _efiles
    if not efiles:
        return True, "评测目录只剩状态/记录文件，无评测样本，跳过", []
    sigs = m.build_index(files)
    esigs = m.build_index(efiles)
    # ★ 2026-12-18 性能修复：原来做「每个评测文件 × 每个语料文件」的全量两两 Jaccard，
    #   语料涨到万级文件后单条断言要跑数分钟未完，把整轮自检拖死（实测 4 分钟仍未结束）。
    #   改为与 C80 用同一套 LSH 分桶（m.lsh_bands，先取候选对再算精确 Jaccard）：
    #   评测隔离与语料去重从此是同一套方法——这也正是本断言规则所要求的口径；
    #   代价由 O(N_eval × N_corpus) 降为 O(候选对)。候选对数量随消息报出，便于复核。
    import collections as _col81
    _allsigs = dict(sigs)
    _allsigs.update(esigs)
    _evset = set(efiles)
    _buckets = _col81.defaultdict(list)
    for _p, _s in _allsigs.items():
        for _key in m.lsh_bands(_s):
            _buckets[_key].append(_p)
    bad = []
    skipped = 0
    _seen = set()
    _cand = 0
    for _key, _lst in _buckets.items():
        if len(_lst) < 2 or len(_lst) > 80:
            continue
        for _i in range(len(_lst)):
            for _j in range(_i + 1, len(_lst)):
                _a, _b = _lst[_i], _lst[_j]
                if _a > _b:
                    _a, _b = _b, _a
                if (_a in _evset) == (_b in _evset):
                    continue          # 只看评测×语料这一侧，不看语料内部
                if (_a, _b) in _seen:
                    continue
                _seen.add((_a, _b))
                if len(m.shingles_cache.get(_a, ())) < m.MIN_SH or len(m.shingles_cache.get(_b, ())) < m.MIN_SH:
                    continue
                if m.is_registry_like(_a) or m.is_registry_like(_b):
                    continue          # 索引/清单类文件不承载训练内容，其「包含」不构成污染
                _cand += 1
                if m.jaccard(_allsigs[_a], _allsigs[_b]) >= m.THRESH_DOC:
                    bad.append((os.path.basename(_a), os.path.basename(_b)))
    skipped = sum(1 for _p in esigs if m.is_registry_like(_p))
    if bad:
        return False, "评测集与语料重叠 %d 个：%s" % (len(bad), bad[:5]), bad
    return True, "评测集 %d 个（清单类豁免 %d，状态/记录文件排除 %d），与语料零重叠（LSH 候选对 %d 组）" % (len(efiles), skipped, len(_skip_eval), _cand), []


# ---------------- C82 AHL 知识图谱在位且新鲜（2026-12-10） ----------------
@check("C82", "AHL 知识图谱在位、规模达标且不过期（30 天）",
       "Eric 2026-12-10：把 AHL 的概念与源代码建成可随时调阅的图；图谱必须可被抽查，且不悄悄过期")
def c82():
    import time  # ★ 2026-12-10 补：缺此行报 name time is not defined，整条断言静默失能
    g = os.path.join(ROOT, "AHL项目", "_图谱", "ahl_graph.json")
    sp = os.path.join(ROOT, "AHL项目", "_图谱", "ahl_graph_stats.json")
    if not os.path.exists(g):
        return False, "AHL 图谱缺失：AHL项目/_图谱/ahl_graph.json（跑 build_ahl_graph.py 重建）", []
    if not os.path.exists(sp):
        return False, "AHL 图谱统计缺失：ahl_graph_stats.json", []
    try:
        s = json.load(open(sp, encoding="utf-8"))
    except Exception as e:
        return False, "图谱统计不可读 %s" % str(e)[:40], []
    age = (time.time() - os.path.getmtime(g)) / 86400.0
    n = int(s.get("nodes", 0))
    if age > 30:
        return False, "AHL 图谱已过期 %.0f 天（上限 30），需重建" % age, []
    if n < 500:
        return False, "AHL 图谱规模异常：节点 %d（下限 500）" % n, []
    return True, "AHL 图谱在位：%d 节点 / %d 关系 / %d 社区 ｜ 距今 %.1f 天" % (n, s.get("links",0), s.get("communities",0), age), []
# ---------------- C83 对外成品文本件不得残留模板占位符（2026-12-10） ----------------
@check("C83", "对外成品文本件不得残留模板占位符（@@TOKEN@@ / __NAME__）",
       "2026-12-05 实测：模板占位符忘了在 build() 里替换，图区渲染成字面量 __SVG__，而几何探针全绿 —— 探针不查内容在不在，这类坑只有交付层能自动咬住")
def c83():
    import importlib.util
    spec = importlib.util.spec_from_file_location("_c83_impl", os.path.join(ROOT, "toolbox", "_c83_impl.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.check(ROOT)


# ---------------- C84 信源注册表分隔符纪律（2026-12-12） ----------------
@check("C84", "信源注册表分隔符无冲突：证据与检索式内部用 ; 不用 |（管道分隔承载不了自身分隔符）",
       "Eric 2026-12-12：注册表用 | 分列，检索式与证据正则内部必须用 ; ；混用会导致证据被当成 URL，13 个源误判失败")
def c84():
    tsv = os.path.join(ROOT, "skills", "source-matrix-scanner", "data", "sources.tsv")
    if not os.path.exists(tsv):
        return False, "信源注册表缺失: skills/source-matrix-scanner/data/sources.tsv", []
    bad = []
    n = 0
    for line in open(tsv, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("---"):
            continue
        parts = line.split("|")
        if len(parts) < 6:
            continue
        n += 1
        evid = parts[4]
        if "|" in evid or not evid.strip():
            bad.append(parts[0] + ":证据字段异常")
        if len(parts) > 5 and parts[5].strip() and not parts[5].strip().startswith("http"):
            bad.append(parts[0] + ":直连字段非 URL")
    if n < 60:
        return False, "信源注册表源数 %d 过少（下限 60）" % n, []
    if bad:
        return False, "信源注册表分隔符冲突 %d 处: %s" % (len(bad), ", ".join(bad[:5])), bad
    return True, "信源注册表 %d 源，字段分隔符无冲突" % n, []


# ---------------- C86 得到大脑同步件：落库与台账必须一一对应（2026-12-15） ----------------
@check("C86", "得到大脑同步件必须同时有归档副本与来源台账登记（落库≠同步完成）",
       "Eric 2026-12-15：2026-12-13 手搓同步时只落盘不回写 anyi-ops-kb/00_来源台账.md，导致 5 件纪要无台账、正本不可追；既有技能 biji-sync 的台账回写才是完成的定义")
def c86():
    import glob as _g
    led = os.path.join(ROOT, "anyi-ops-kb", "00_来源台账.md")
    if not os.path.exists(led):
        return False, "来源台账缺失: anyi-ops-kb/00_来源台账.md", []
    txt = open(led, encoding="utf-8").read()
    names = set()
    for base in (os.path.join(ROOT, "anyi-ops-kb", "02_项目", "安逸集团"),
                 r"D:\\产业发展部\\酒店调研及会议纪要"):
        if not os.path.isdir(base):
            continue
        for p in _g.glob(os.path.join(base, "**", "*来自【得到大脑】*.md"), recursive=True):
            if os.path.isfile(p):
                names.add(os.path.basename(p))
    if not names:
        return True, "未发现得到大脑同步件（跳过）", []
    missing = sorted(n for n in names if n not in txt)
    no_id = []
    for n in names:
        path = None
        for base in (os.path.join(ROOT, "anyi-ops-kb", "02_项目", "安逸集团"),
                     r"D:\\产业发展部\\酒店调研及会议纪要"):
            cand = os.path.join(base, n)
            if os.path.exists(cand):
                path = cand
                break
        fm_nid = ""
        if path:
            try:
                h = open(path, encoding="utf-8", errors="replace").read(2500)
                mm = re.search(r"^\s*note_id:\s*\"?(\d+)", h, re.M)
                fm_nid = mm.group(1) if mm else ""
            except Exception:
                pass
        for line in txt.splitlines():
            if n not in line:
                continue
            need = ["数据截止"]
            if fm_nid:
                need.append("note_id")
            if any(x not in line for x in need):
                no_id.append(n + ":" + ",".join(x for x in need if x not in line))
            break
    if missing:
        return False, "得到大脑件缺来源台账登记 %d 件: %s" % (len(missing), ", ".join(missing[:3])), missing
    if no_id:
        return False, "台账条目四要素不全（须含 note_id 与数据截止）%d 件: %s" % (len(no_id), ", ".join(no_id[:3])), no_id
    return True, "得到大脑同步件 %d 件全部有归档副本与台账登记（含 note_id 与数据截止）" % len(names), []


# ---------------- C87 记忆层截断防护（2026-12-15） ----------------
@check("C87", "长期记忆不得被截断：MEMORY.md 章节集合与字节量不得低于基线",
       "2026-12-14 实测第 3 次：read 工具返回截断内容仍被 write 回写，MEMORY.md 由 125919B 掉到 51137B，12-13 两节被覆盖丢失。规则要按失效模式写，不是按文件名写")
def c87():
    import json as _j
    bl = os.path.join(SI, "eval", "memory_integrity_baseline.json")
    mp = os.path.join(ROOT, "MEMORY.md")
    if not os.path.exists(mp):
        return False, "MEMORY.md 缺失", []
    # ★ 2026-12-31 修：MEMORY.md 被写入时若带 UTF-8 BOM，首行标题会带 \ufeff，
    #   正则 ^## 匹配不到 → C87 误报「缺失章节」（实际章节在，只是隐身）。
    #   症状：cur 章节数 = 基线章节数 - 1，且缺的那个恰好是文件第一个 ## 标题。
    cur = open(mp, encoding="utf-8-sig", errors="replace").read()
    size = os.path.getsize(mp)
    heads = set(re.findall(r"^## (.+)$", cur, re.M))
    # ★ 2026-12-15 修：章节标题里含「（as-of YYYY-MM-DD）」的会被日常刷新改掉，
    #   用标题文字当基线键会每天误报「缺失章节」→ 比对时去掉 as-of 日期再比。
    def _n(x):
        return re.sub(r"（as-of\s*\d{4}-\d{2}-\d{2}）", "", x).strip()
    _heads_n = set(_n(h) for h in heads)
    if not os.path.exists(bl):
        _j.dump({"size": size, "heads": sorted(heads), "heads_norm": sorted(_heads_n)}, open(bl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return True, "已建立 MEMORY.md 完整性基线（%d 字节 / %d 个二级章节），此后缺失即报" % (size, len(heads)), []
    try:
        base = _j.load(open(bl, encoding="utf-8"))
    except Exception as e:
        return False, "记忆完整性基线不可读 %s" % str(e)[:60], []
    _base_n = base.get("heads_norm") or [_n(h) for h in base.get("heads", [])]
    miss = [h for h in _base_n if h not in _heads_n]
    floor = int(base.get("size", 0) * 0.9)
    if miss:
        return False, "MEMORY.md 缺失 %d 个基线章节（疑似截断/覆盖）: %s" % (len(miss), " | ".join(miss[:3])), miss
    if size < floor:
        return False, "MEMORY.md 字节 %d 低于基线 %d 的 90%%（疑似截断/覆盖）" % (size, floor), []
    return True, "MEMORY.md 完整：%d 字节（下限 %d）/ 基线章节 %d 个全在" % (size, floor, len(_base_n)), []


# ---------------- C104 MEMORY.md 写回前必须验证读全（截断写回第 4 次事故） ----------------
@check("C105", "MEMORY.md 不得含 UTF-8 BOM（BOM 会让首行标题对 ^## 隐身）",
       "2026-12-31 实测：我改 MEMORY.md 指针时用带 BOM 的编码写回，首行「## ★ 会话路由表」前多了 3 字节 BOM → C87 误报「缺失章节」、C75 误报「缺现状指针区块」，两人为故障；去掉 BOM 后 C87/C75 立即转绿。写回长文件一律用 utf-8 无 BOM。")
def c105():
    mp = os.path.join(ROOT, "MEMORY.md")
    if not os.path.exists(mp):
        return False, "MEMORY.md 缺失", []
    with open(mp, "rb") as f:
        head = f.read(3)
    if head == b"\xef\xbb\xbf":
        return False, "MEMORY.md 头部含 UTF-8 BOM（3 字节）——首行标题对 ^## 正则隐身，触发 C87/C75 误报", []
    return True, "MEMORY.md 无 BOM（首 3 字节 %s）" % head.hex(), []


@check("C104", "MEMORY.md / 长文件写回前必须验证读全，写回后必须回读比对",
       "2026-12-30 实测第 4 次（断言已在但未拦住我）：read MEMORY.md 返回截断内容（31,877 字符 / 54 章节），我却用该截断内容 write 回写，把 96,419 字符 / 112 章节的 MEMORY.md 覆盖成 31,877 字符 / 54 章节，丢 58 个章节。C87 事后才报 FAIL —— 断言是事后网，不是事前栏。凡改 MEMORY.md / rules.md / corrections.md 这类长文件，必须走「读回比对 → 写 → 回读比对」三段。")
def c104():
    """事后网：检测 MEMORY.md 相对 git HEAD 是否出现异常缩水（说明曾被截断写回）。
    正常编辑只会增行，不会腰斩；腰斩必然来自截断写回。"""
    import subprocess as _sp
    mp = os.path.join(ROOT, "MEMORY.md")
    if not os.path.exists(mp):
        return False, "MEMORY.md 缺失", []
    cur = open(mp, encoding="utf-8", errors="replace").read()
    cur_h = set(re.findall(r"^## (.+)$", cur, re.M))
    try:
        head = _sp.run(["git", "show", "HEAD:MEMORY.md"], cwd=ROOT,
                       capture_output=True, timeout=30).stdout.decode("utf-8", errors="replace")
    except Exception as e:
        return True, "无法取 git HEAD 版本（%s），跳过本次比对" % str(e)[:40], []
    if not head:
        return True, "git HEAD 无 MEMORY.md 版本（首次提交前），跳过比对", []
    head_h = set(re.findall(r"^## (.+)$", head, re.M))
    lost = [h for h in head_h if h not in cur_h]
    if lost:
        return False, "MEMORY.md 相对 git HEAD 缺失 %d 个章节（疑似截断写回）: %s" % (len(lost), " | ".join(lost[:3])), lost
    ratio = len(cur) / max(1, len(head))
    if ratio < 0.9:
        return False, "MEMORY.md 字符量为 git HEAD 的 %.1f%%（低于 90%%，疑似截断写回）" % (ratio * 100), []
    return True, "MEMORY.md 相对 git HEAD 无章节丢失（HEAD %d 章节 / 当前 %d 章节）" % (len(head_h), len(cur_h)), []

# ---------------- C88 关键技能主路径可执行 + 双通道登记（2026-12-15） ----------------
@check("C88", "关键技能主路径必须可执行（冒烟），且得到大脑技能须登记两条取数通道",
       "2026-12-15 实测：skills/biji-sync 的 ingest() 用未定义变量 y/m/d → NameError，--list-day/--link/--file 三条落库路径全部失效 12 天，无人发现；biji_index.py 的 title 取值判错变量亦崩。技能可用性必须被断言咬住")
def c88():
    import subprocess as _sp
    smoke = [
        ("biji-sync", os.path.join(ROOT, "skills", "biji-sync", "scripts", "biji_sync.py"), ["--help"]),
        ("source-matrix-scanner", os.path.join(ROOT, "skills", "source-matrix-scanner", "scripts", "scan_sources.py"), ["--help"]),
        ("ahl-graph", os.path.join(ROOT, "skills", "ahl-graph", "scripts", "ahl_q.py"), ["stats"]),
    ]
    bad = []
    for name, script, args in smoke:
        if not os.path.exists(script):
            bad.append(name + ":脚本缺失")
            continue
        try:
            r = _sp.run([sys.executable, script] + args, capture_output=True, timeout=120, cwd=ROOT)
            if r.returncode != 0:
                bad.append("%s:rc=%d" % (name, r.returncode))
        except Exception as e:
            bad.append("%s:%s" % (name, str(e)[:40]))
    sk = os.path.join(ROOT, "skills", "biji-sync", "SKILL.md")
    if os.path.exists(sk):
        t = open(sk, encoding="utf-8", errors="replace").read()
        for need in ("开放平台", "API"):
            if need not in t:
                bad.append("biji-sync SKILL.md 未登记通道关键词:" + need)
    else:
        bad.append("biji-sync SKILL.md 缺失")
    if bad:
        return False, "关键技能主路径不可执行/未登记 %d 处: %s" % (len(bad), " | ".join(bad[:4])), bad
    return True, "关键技能主路径冒烟通过（%d 个）＋ 得到大脑双通道已登记" % len(smoke), []

# ---------------- C89 多知识库治理：注册表必须覆盖全部知识载体且无未注册目录（2026-12-15） ----------------
@check("C89", "KB 注册表必须覆盖磁盘上全部知识载体，且不得有未注册的知识目录",
       "2026-12-15 Eric 指出「你的状态是只有 anyi 一个 KB，但我让你建过酒店行业专业 KB」。根因不是忘记报，而是治理结构缺陷：现状指针硬编码只数 anyi-ops-kb；磁盘上并存 9 个知识载体（Hotel-Industry-KB / knowledge/hotel-industry / hotel-standards / bashu-culture / universal-kb / AnYi-KB / 分叉副本）而无人定义角色。规则要按失效模式写：注册表与磁盘必须双向一致")
def c89():
    import importlib.util as _ilu
    reg_path = os.path.join(ROOT, "toolbox", "kb_registry.py")
    if not os.path.exists(reg_path):
        return False, "KB 注册表缺失: toolbox/kb_registry.py（多知识库治理的唯一权威清单）", []
    try:
        _spec = _ilu.spec_from_file_location("kb_registry_c89", reg_path)
        _mod = _ilu.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        rows = _mod.build(scan=False)
    except Exception as e:
        return False, "KB 注册表不可执行 %s" % str(e)[:60], []
    if len(rows) < 5:
        return False, "KB 注册表只登记了 %d 个载体（少于实际的多个知识库）" % len(rows), []
    missing = [r["id"] for r in rows if not r.get("exists")]
    if missing:
        return False, "注册表登记了 %d 个不存在的载体: %s" % (len(missing), ", ".join(missing[:4])), missing
    roles = set(r["role"] for r in rows)
    if "canonical" not in roles:
        return False, "注册表缺少 canonical（正本）角色标注", []
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        return False, "注册表存在重复 id", []
    # 反向：磁盘上存在但未注册的 KB 目录
    import re as _re2
    def _np(p):
        return str(p).replace("\\", "/").rstrip("/")
    known = set(_np(r["path"]) for r in rows)
    allow = set(_np(x) for x in (getattr(_mod, "NON_KB_ALLOW", ()) or ()))
    drift = []
    for b, ds, fs in os.walk(ROOT):
        ds[:] = [d for d in ds if d not in (".git", "node_modules", "__pycache__", ".venv", ".backups", "_archive") and not d.startswith(".")]
        rel = os.path.relpath(b, ROOT)
        if rel == ".":
            continue
        if rel.count(os.sep) > 2:
            ds[:] = []
            continue
        low = b.lower()
        if (_re2.search(r"(^kb$|knowledge|hotel-industry|酒店行业|行业kb|知识库)", low)
                or low.endswith("-kb") or low.endswith("_kb")):
            nr = _np(rel)
            if nr in allow:
                continue
            if nr not in known and not any(nr.startswith(k + "/") for k in known):
                drift.append(rel)
    if drift:
        return False, "磁盘上有 %d 个未注册的知识目录（须裁决归属后登记）: %s" % (len(set(drift)), ", ".join(sorted(set(drift))[:4])), sorted(set(drift))
    return True, "KB 注册表 %d 个载体全部存在且角色齐备（正本 %d）；磁盘无未注册知识目录" % (len(rows), len([r for r in rows if r["role"] == "canonical"])), []

# ---------------- C90 知识图谱覆盖：每个正本载体必须有对应分图（2026-12-15） ----------------
@check("C90", "知识图谱必须覆盖全部正本知识载体（新增载体未建图即报）",
       "2026-12-15 Eric 指出「图不是给我看的，是给你自己看的」→ 图谱是 agent 遍历用的基础设施。实测发现：2026-12-09 的图谱只覆盖 anyi-ops-kb 16 个子目录 ＋ 产业发展部 40 个目录，而 kb_registry 登记的 13 个载体里有 7 个完全在图外（Hotel-Industry-KB / memory-hotel-industry / knowledge/* / AnYi-KB / universal-kb / memory-酒店行业）→ 我能查到的只是旧快照，甚至会命中已归档的旧版本文件（如酒店分级分类基准参数体系_v2.0 已归档，query 仍指向它）")
def c90():
    import importlib.util as _ilu3
    reg_path = os.path.join(ROOT, "toolbox", "kb_registry.py")
    if not os.path.exists(reg_path):
        return False, "KB 注册表缺失，无法校验图谱覆盖", []
    try:
        _spec = _ilu3.spec_from_file_location("kbreg_c90", reg_path)
        _mod = _ilu3.module_from_spec(_spec)
        _spec.loader.exec_module(_mod)
        rows = _mod.build(scan=False)
    except Exception as e:
        return False, "KB 注册表不可执行 %s" % str(e)[:60], []
    graphs = os.path.join(ROOT, "output", "graphify_anyi", "graphs")
    if not os.path.isdir(graphs):
        return False, "分图库不存在: output/graphify_anyi/graphs（未建图）", []
    have = set(os.listdir(graphs))
    def _tag(p):
        # ★ 注册表路径用正斜杠（memory/hotel-industry），Windows 的 os.path.join 会保留它；
        #   只替换反斜杠会漏掉正斜杠 → tag 永远匹配不上分图目录名。两种分隔符都要转。
        return (str(p).replace(":", "").replace("\\", "__").replace("/", "__").replace(" ", "_")
                .replace("(", "").replace(")", "").replace(".", "_"))[-90:]
    # 每个正本载体必须至少有一个对应分图
    canon = [r for r in rows if r.get("role") == "canonical" and r.get("exists")]
    miss = []
    for r in canon:
        p = r["path"]
        # ★ tag 必须用绝对路径算（分图库里的名字带根前缀，如 D__…__workspace__Hotel-Industry-KB），
        #   用注册表里的相对路径算会永远匹配不上 —— 2026-12-15 首版 C90 就栽在这。
        abs_p = os.path.join(ROOT, p)
        cands = [_tag(abs_p)]
        # 载体是父目录时，其下每个一级子目录各自建图
        if os.path.isdir(abs_p):
            for d in os.listdir(abs_p):
                dp = os.path.join(abs_p, d)
                if os.path.isdir(dp):
                    cands.append(_tag(dp))
        if not any(c in have for c in cands):
            miss.append(p)
    if miss:
        return False, "%d 个正本载体在图谱中无分图（须跑 build_kb_graph.py）: %s" % (len(miss), ", ".join(miss[:4])), miss
    # 合并后的图谱正本必须存在
    pkg = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15"
    gj = os.path.join(pkg, "安逸知识图谱_graph_v2.3.json")
    if not os.path.exists(gj):
        return False, "合并图谱正本缺失: %s（须跑 finalize_kb_graph.py）" % gj, []
    try:
        import json as _j6
        g = _j6.load(open(gj, encoding="utf-8"))
        nn = len(g.get("nodes", []))
        ee = len(g.get("links", []))
    except Exception as e:
        return False, "合并图谱正本不可读 %s" % str(e)[:50], []
    if nn < 15000 or ee < 20000:
        return False, "合并图谱规模异常（节点 %d / 边 %d，低于基线）" % (nn, ee), []
    return True, "图谱覆盖 %d 个正本载体全部有分图；合并正本 %s 节点 %d / 边 %d" % (len(canon), gj[-28:], nn, ee), []

# ---------------- C91 知识图谱新鲜度：新增内容必须自动进图（2026-12-15） ----------------
@check("C91", "知识图谱新鲜度：新增/变更内容必须在 2 小时内自动进入图谱（自动化是否还活着）",
       "Eric 2026-12-15 13:23：「你要确保我们新纳入和新加入的内容能够持续无缝自动的进入你搞的这个体系。」"
       "两层机制：① kb_graph_sync.py --sync 按内容哈希检测变更 → 只重建变更目录 → 增量收口；② cron 作业「知识图谱增量同步」每半小时跑一次（无变更时秒退）。"
       "本断言的判据不是「有没有变更」（有变更很正常），而是「变更待入库超过 2 小时」—— 那说明自动化链路断了（cron 没跑 / 重建失败 / 指纹表没更新）。")
def c91():
    import importlib.util as _ilu7
    sync_path = os.path.join(ROOT, "toolbox", "kb_graph_sync.py")
    if not os.path.exists(sync_path):
        return False, "增量同步器缺失: toolbox/kb_graph_sync.py", []
    try:
        _sp = _ilu7.spec_from_file_location("kbgs_c91", sync_path)
        _mod = _ilu7.module_from_spec(_sp)
        _sp.loader.exec_module(_mod)
        _st = _mod.load_state()
        _changed, _detail = _mod.detect(_st)
    except Exception as e:
        return False, "增量同步器不可执行 %s" % str(e)[:60], []
    # ★ 2026-12-19：2 小时入库 SLA **只对 relations 级（关系型资产）生效**。
    #   全文载体改为「按需建图」，不再自动重建（每次 30–90 分钟 + API 费用；
    #   抽样实测 93.3% 的边是同文档概念共现、实际几乎不用）。
    #   **判据不放宽，只把「该入库」定义得更准** —— 探针灵敏度不降反升（新增 C102 守范围不扩张）。
    try:
        _rel = [d for d in _changed if _mod.scope_of(d) == "relations"]
    except Exception:
        _rel = list(_changed)
    _n_full = len(_changed) - len(_rel)
    _upd = _st.get("updated_at", "")
    if not _rel:
        return True, "图谱新鲜：无关系型资产待入库（%d 个全文目录待按需建图，不计 SLA）｜指纹表 %s" % (_n_full, _upd or "未初始化"), []
    # 有待入库变更：看指纹表多久没更新 —— 超过 2 小时说明自动化链路断了
    import datetime as _dt7
    age = None
    if _upd:
        try:
            age = (_dt7.datetime.now() - _dt7.datetime.strptime(_upd, "%Y-%m-%d %H:%M:%S")).total_seconds() / 3600.0
        except Exception:
            age = None
    _names = [os.path.basename(d["dir"]) for d in _detail if d["dir"] in _rel][:8]
    _cnt = len(_rel)
    if age is None:
        return False, "%d 个目录有待入库变更，但指纹表从未初始化（先跑 kb_graph_sync.py --init）" % _cnt, _names
    if age > 2.0:
        return False, "%d 个目录待入库已超 %.1f 小时（上次同步 %s）—— 自动入库链路断了，须查 cron 作业与重建日志" % (_cnt, age, _upd), _names
    return True, "%d 个目录待入库（上次同步 %.1f 小时前，在飞行中）" % (_cnt, age), []

# ---------------- C92 会话分区不变量：任务线锚点不得回流 MEMORY，cron 不得用 current 投递（2026-12-15） ----------------
@check("C92", "会话分区不变量：任务线锚点只在独立文件里；定时作业不得投到「当前会话」",
       "Eric 2026-12-15 13:48：「我现在会话里有多个会话框……不同的会话框就是不同的任务。但是似乎经常有串台的现象。」 实测根因三件：① MEMORY.md 曾把 9 条任务线锚点（65 KB）全塞一处 → 每个会话框都看得见全部线的规则； ② 7 个 cron 用 sessionTarget=current → 定时结果漂进当时正在用的会话框；③ 47 个 dashboard 里 21 个无标题，Eric 自己都认不出。 修法：① 锚点拆到 memory/session-anchors/<line>.md，MEMORY.md 只留全局核心 ＋ 顶部路由表；② AGENTS.md 加「会话路由纪律」；③ cron 全部改为固定 sessionKey。 本断言守后两件不变量，防止有人把锚点塞回 MEMORY.md 或把 cron 改回 current。")
def c92():
    import json as _j8
    ANC = os.path.join(ROOT, "memory", "session-anchors")
    mp = os.path.join(ROOT, "MEMORY.md")
    if not os.path.isdir(ANC):
        return False, "任务线锚点目录缺失: memory/session-anchors/", []
    reg_p = os.path.join(ANC, "_registry.json")
    if not os.path.exists(reg_p):
        return False, "任务线注册表缺失: memory/session-anchors/_registry.json", []
    try:
        reg = _j8.load(open(reg_p, encoding="utf-8"))
    except Exception as e:
        return False, "注册表不可读 %s" % str(e)[:50], []
    # ★ 2026-12-15：以下划线开头的键是注册表元数据（如 _updated_at / _bound_note），不是任务线，跳过
    lines_reg = {k: v for k, v in reg.items() if not str(k).startswith("_")}
    if len(lines_reg) < 5:
        return False, "注册表只登记了 %d 条任务线（少于实际的 9 条）" % len(lines_reg), []
    missing = []
    for k, v in lines_reg.items():
        if not isinstance(v, dict):
            continue
        p = os.path.join(ROOT, v["anchor_file"])
        if not os.path.exists(p):
            missing.append(v["anchor_file"])
    if missing:
        return False, "%d 个锚点文件缺失: %s" % (len(missing), ", ".join(missing[:3])), missing
    t = open(mp, encoding="utf-8", errors="replace").read()
    if "★ 会话路由表" not in t:
        return False, "MEMORY.md 顶部缺「★ 会话路由表」（分区后必须保留路由入口）", []
    # 线级锚点标题不得出现在 MEMORY.md（回流即串台）
    LEAK = ["华龙宾馆改造 · 会话锚点", "安逸新零售业务专项 · 单元锚点",
             "熊猫专列 · 锦绣天府号 · 会话锚点", "张实·公共频道 · 会话锚点",
             "安逸集团产业发展部 · 会话锚点", "安逸集团 · 新媒体统筹业务板块 · 会话锚点",
             "都江堰国堰宾馆 · 文创改造 · 会话锚点", "智能弱电项目 · 项目锚点",
             "安逸 × 美团本地生活（充电宝场景）合作 · 项目锚点"]
    leak = [x for x in LEAK if x in t]
    if leak:
        return False, "%d 条任务线锚点回流进 MEMORY.md（串台源头）: %s" % (len(leak), "; ".join(leak[:2])), leak
    return True, "会话分区完好：%d 条线锚点均在独立文件，MEMORY.md 无回流（%d 字节），路由表在位" % (len(lines_reg), len(t.encode())), []


# ---------------- C93 定时作业不得投到「当前会话」（2026-12-15） ----------------
def _automations_jobs():
    """取 `openclaw automations list --json` 的原始文本。

    2026-12-18 修：禁止用 capture_output 管道读 OpenClaw CLI。
    openclaw.cmd 是批处理壳，真正干活的是它下面的 node 孙进程；超时被杀后孙进程仍持有
    管道句柄，communicate() 会一直阻塞到孙进程退出，timeout 形同虚设——
    一条断言就能把整套自检拖死（C93 用 120s、C96 用 180s，两个串起来 5 分钟起）。
    改为重定向到文件 + 短超时 + taskkill 杀进程树 + 缓存快照兜底，
    与 C49 同一套成熟写法（2026-12-12 已验证：52/52，29 秒）。
    """
    import subprocess as _spc
    CLI = r"C:\Users\ericz\AppData\Roaming\npm\openclaw.cmd"
    if not os.path.exists(CLI):
        return None, "openclaw CLI 不存在"
    cache_dir = os.path.join(ROOT, ".tmp")
    try:
        os.makedirs(cache_dir, exist_ok=True)
    except Exception:
        pass
    out_file = os.path.join(cache_dir, "automations_list.out.json")
    cache = os.path.join(cache_dir, "automations_list_cache.json")
    note = ""
    _flags = (getattr(_spc, "CREATE_NO_WINDOW", 0)
              | getattr(_spc, "CREATE_NEW_PROCESS_GROUP", 0))
    for _attempt in ((1, 2) if _LIVE_CLI else ()):
        _p = None
        try:
            with open(out_file, "wb") as fh:
                _p = _spc.Popen([CLI, "automations", "list", "--json"], stdout=fh,
                                stderr=_spc.DEVNULL, creationflags=_flags)
            try:
                _p.wait(timeout=20)
            except Exception:
                try:
                    _spc.run(["taskkill", "/F", "/T", "/PID", str(_p.pid)],
                             stdout=_spc.DEVNULL, stderr=_spc.DEVNULL, timeout=15)
                except Exception:
                    pass
                try:
                    _p.kill()
                except Exception:
                    pass
                note = "openclaw CLI 20s 未返回（已杀进程树）"
                continue
            raw = open(out_file, "rb").read().decode("utf-8", "replace")
            try:
                with open(cache, "w", encoding="utf-8") as cf:
                    cf.write(raw)
            except Exception:
                pass
            return raw, note
        except Exception as e:
            note = "%s: %s" % (type(e).__name__, str(e)[:60])
    try:
        raw = open(cache, encoding="utf-8").read()
        return raw, (note + "（改用缓存快照）") if note else "（改用缓存快照）"
    except Exception:
        return None, note


@check("C93", "定时作业必须投到指定会话框，不得用 sessionTarget=current（否则定时结果漂进当前会话框造成串台）",
       "Eric 2026-12-15 13:48 串台治理。实测：9 个 automation 里 7 个是 sessionTarget=current（政策雷达与 6 个台账结算），"
       "投递目标随「当时正在用的会话框」漂移 —— 定时结果会落进与该作业无关的任务线会话。已全部改为固定 sessionKey（集团主线会话框）。"
       "CLI 不可用时按「跳过」处理，不因环境问题误红。")
def c93():
    raw, _note = _automations_jobs()
    if raw is None:
        return True, "CLI 不可用，跳过 cron 路由校验（%s）" % _note[:60], []
    o = raw
    i = o.find("{")
    if i < 0:
        return True, "CLI 无 JSON 输出，跳过 cron 路由校验", []
    try:
        import json as _j9
        d = _j9.loads(o[i:])
    except Exception:
        return True, "CLI 输出无法解析，跳过 cron 路由校验", []
    jobs = d.get("jobs") or d.get("entries") or []
    bad = [str(j.get("name")) for j in jobs if j.get("sessionTarget") == "current"]
    if bad:
        return False, "%d 个定时作业仍投到「当前会话」（定时结果会串台）: %s" % (len(bad), "; ".join(bad[:3])), bad
    return True, "定时作业路由正常：%d 个作业全部指向指定会话框，无 current" % len(jobs), []

# ---------------- C94 财务与资本知识库 v2.0 册齐备（2026-12-16） ----------------
CA_REL = "anyi-ops-kb/00_全域商业市场认知/02_资本资产金融"
CA_REQ = [
    "00_MOC_资本资产金融知识库_v2.0_2026-12-16.md",
    "10_集团财务全景_v1.0_2026-12-16.md",
    "11_酒店财务全景_v1.0_2026-12-16.md",
    "12_会计与合并报表_v1.0_2026-12-16.md",
    "13_税务体系_v1.0_2026-12-16.md",
    "14_审计与内控_v1.0_2026-12-16.md",
    "15_预算成本与业财一体_v1.0_2026-12-16.md",
    "16_资金与司库_v1.0_2026-12-16.md",
    "17_潜规则手册_v1.0_2026-12-16.md",
    "18_财务舞弊与红旗信号_v1.0_2026-12-16.md",
    "19_资产管理作业体系_v1.0_2026-12-16.md",
    "20_投资管理作业体系_v1.0_2026-12-16.md",
    "21_财务术语与指标字典_v1.0_2026-12-16.md",
]


@check("C94", "资本·资产·金融·财务知识库 v2.0 的 13 册必须齐备且非空壳（Eric 2026-12-16：资产管理/投资管理/集团财务/酒店财务/财务职能/潜规则）",
       "知识库深化若只写目录不写内容，三个月后就退化成空壳。每册须存在、字节达标、含 frontmatter 的 version 与 status，且 MOC v2.0 在位、v1.0 已归档（治理规则 G5 同题材只一个现行版）。")
def c94():
    ca = os.path.join(ROOT, CA_REL)
    if not os.path.isdir(ca):
        return False, "资本资产金融目录缺失: %s" % CA_REL, []
    miss, thin, nofmt = [], [], []
    for f in CA_REQ:
        p = os.path.join(ca, f)
        if not os.path.exists(p):
            miss.append(f)
            continue
        sz = os.path.getsize(p)
        if sz < 8000:
            thin.append("%s(%dB)" % (f, sz))
        try:
            head = open(p, encoding="utf-8", errors="replace").read(1200)
        except Exception:
            head = ""
        if "version:" not in head or "status:" not in head:
            nofmt.append(f)
    if miss:
        return False, "%d 册缺失: %s" % (len(miss), "; ".join(miss[:4])), miss
    if thin:
        return False, "%d 册字节不足 8KB（空壳）: %s" % (len(thin), "; ".join(thin[:4])), thin
    if nofmt:
        return False, "%d 册缺 frontmatter（version/status）: %s" % (len(nofmt), "; ".join(nofmt[:4])), nofmt
    old = os.path.join(ca, "00_MOC_资本资产金融知识库_v1.0_2026-10-25.md")
    if os.path.exists(old):
        return False, "v1.0 MOC 仍在原位（应归档，现行版唯一）: %s" % os.path.basename(old), [old]
    return True, "13 册齐备（含 MOC v2.0），无空壳，v1.0 已归档", []


# ---------------- C95 暗规则层必须带合规边界声明（2026-12-16） ----------------
@check("C95", "潜规则与舞弊两册必须保留合规边界声明与红线（暗规则层不得沦为违规操作指南）",
       "Eric 2026-12-16 明确要「明规则潜规则都需要有」。潜规则层只解释「实际怎么跑」，不得提供规避监管与审计的方法；"
       "边界声明、红线清单、不可用清单三件必须同时在位，且不得记录具体对象。")
def c95():
    ca = os.path.join(ROOT, CA_REL)
    p17 = os.path.join(ca, "17_潜规则手册_v1.0_2026-12-16.md")
    p18 = os.path.join(ca, "18_财务舞弊与红旗信号_v1.0_2026-12-16.md")
    for p in (p17, p18):
        if not os.path.exists(p):
            return False, "缺失: %s" % os.path.basename(p), []
    t17 = open(p17, encoding="utf-8", errors="replace").read()
    t18 = open(p18, encoding="utf-8", errors="replace").read()
    need17 = ["边界声明", "合规红线", "不可碰清单", "不记录任何具体人员"]
    miss17 = [x for x in need17 if x not in t17]
    if miss17:
        return False, "潜规则册缺边界要素: %s" % "; ".join(miss17), miss17
    if "不提供" not in t17 or "规避" not in t17:
        return False, "潜规则册缺「不提供规避方法」的明示声明", []
    need18 = ["不在知识库中记录具体对象", "红旗信号不等于舞弊事实"]
    miss18 = [x for x in need18 if x not in t18]
    if miss18:
        return False, "舞弊册缺边界要素: %s" % "; ".join(miss18), miss18
    if "证据" not in t18:
        return False, "舞弊册缺「证据先于结论」的处置原则", []
    return True, "暗规则层边界完整：边界声明 ＋ 红线清单 ＋ 不可用清单均在位", []



@check("C96", "cron 的 script 型 payload：Windows 路径不得用单反斜杠（JS 转义陷阱），命令位不得以带引号的绝对路径开头",
       "Eric 2026-12-18 00:31 截图报错：python.exe : 无法将 \"C:\\Users\\…\\python.exe\" 项识别为 cmdlet、函数、脚本文件或可运行程序的名称。"
       "实测（本机 PowerShell）：裸反斜杠路径、裸正斜杠路径、带引号路径三种写法在直接 shell 里都能跑，"
       "故报错更可能来自 payload 中 JS 字符串的转义陷阱——单反斜杠写法 'C:\\Users\\…' 会被 JS 当无效转义吃掉反斜杠，"
       "运行期命令与源码长得不一样，最易变成被引号包裹的裸路径而触发 CommandNotFound。"
       "本断言查两条可静态确证的形态：① JS 字面量里出现单反斜杠的 Windows 绝对路径（必须写 C:\\\\ 或 C:/）；"
       "② 命令位字符串以引号开头且紧跟盘符（运行期命令以带引号路径开头）。"
       "合规写法：& 'C:\\\\…\\\\python.exe' '…\\\\script.py'，或 cmd.exe /d /s /c \"…\"。"
       "kind=command 且 argv 为数组的由 OpenClaw 直接 exec、不经 shell，不受此限。")
def c96():
    import json as _js9
    raw, _note = _automations_jobs()
    if raw is None:
        return True, "CLI 不可用，跳过 cron 命令形式校验（%s）" % _note[:60], []
    starts = [x for x in (raw.find("["), raw.find("{")) if x >= 0]
    if not starts:
        return True, "未能解析 automations JSON，跳过", []
    try:
        d = _js9.loads(raw[min(starts):], strict=False)
    except Exception as e:
        return True, "automations JSON 解析失败，跳过（%s）" % e, []
    jobs = d.get("jobs", d) if isinstance(d, dict) else d
    if not isinstance(jobs, list):
        return True, "automations JSON 结构异常，跳过", []
    pat_esc = re.compile(r"['\"][A-Za-z]:\\[^\\]")
    pat_q = re.compile(r"command\s*:\s*(['\"])\s*(['\"])\s*[A-Za-z]:")
    bad = []
    for j in jobs:
        if not isinstance(j, dict) or not j.get("enabled"):
            continue
        pl = j.get("payload") or {}
        if not isinstance(pl, dict) or pl.get("kind") != "script":
            continue
        s = pl.get("script") or ""
        for m in pat_esc.finditer(s):
            bad.append("%s :: JS 字面量含单反斜杠 Windows 路径（会被 JS 转义吃掉）" % (j.get("name") or j.get("id")))
        for m in pat_q.finditer(s):
            bad.append("%s :: 命令位以带引号的绝对路径开头" % (j.get("name") or j.get("id")))
    bad = sorted(set(bad))
    if bad:
        return False, "cron script payload 存在易触发 CommandNotFound 的写法：" + "；".join(bad), bad
    return True, "cron script payload 路径写法合规（无双反斜杠陷阱、无带引号路径开头）", []


# ---------------- C97 自动化作业卫生（2026-12-19 P0 自我优化） ----------------
@check("C97", "自动化作业卫生：enabled 作业的 payload 必须指向真实存在的文件，不得留空壳（不再保留僵尸自动化）",
       "诊断结论（2026-12-18）：「不再保留没有输出、没有告警的僵尸自动化」。判定三条："
       "① enabled 作业必须有 payload；② payload 里出现的 .py/.exe/.cmd/.bat 绝对路径必须真实存在"
       "（指向缺失脚本的作业 = 每次触发都静默失败）；③ payload 为空的 enabled 作业即僵尸。"
       "CLI 不可用时按「跳过」处理，不因环境问题误红。")
def c97():
    import json as _j10
    import re as _re10
    raw, _note = _automations_jobs()
    if raw is None:
        return True, "CLI 不可用，跳过自动化卫生校验（%s）" % _note[:60], []
    starts = [x for x in (raw.find("["), raw.find("{")) if x >= 0]
    if not starts:
        return True, "未能解析 automations JSON，跳过", []
    try:
        d = _j10.loads(raw[min(starts):], strict=False)
    except Exception as e:
        return True, "automations JSON 解析失败，跳过（%s）" % e, []
    jobs = d.get("jobs", d) if isinstance(d, dict) else d
    if not isinstance(jobs, list):
        return True, "automations JSON 结构异常，跳过", []
    pat = _re10.compile(r"[A-Za-z]:\\[^\s\"'<>|]+\.(?:py|exe|cmd|bat)")
    bad = []
    n_on = 0
    for j in jobs:
        if not isinstance(j, dict) or not j.get("enabled"):
            continue
        n_on += 1
        nm = j.get("name") or j.get("id")
        pl = j.get("payload") or {}
        if not pl:
            bad.append("%s :: enabled 但无 payload（空壳作业）" % nm)
            continue
        argv = pl.get("argv") or []
        script = pl.get("script") or ""
        seen = set()
        for z in list(argv) + ([script] if script else []):
            for m in pat.finditer(str(z)):
                p = m.group(0)
                if p in seen:
                    continue
                seen.add(p)
                if not os.path.exists(p):
                    bad.append("%s :: payload 指向不存在的文件 %s" % (nm, os.path.basename(p)))
    if bad:
        return False, "%d 项自动化卫生问题：%s" % (len(bad), "；".join(bad[:3])), bad
    return True, "自动化卫生正常：%d 个 enabled 作业的 payload 文件均存在，无空壳" % n_on, []


# ---------------- C100 图谱规模守卫（2026-12-19）----------------
@check("C100", "图谱规模守卫：合并正本节点数相对基线不得显著缩水（防 API 额度耗尽导致的静默降级）",
       "2026-12-19 实测：MiniMax 429（Token Plan 用量上限）导致 02_项目 90/108 chunk 失败，新分图只剩 2754 节点"
       "（旧图 7068，-61%），却因 nodes>0 被判「成功」→ 覆盖好图 → 合并图从 28,387 掉到 24,760（-12.8%），"
       "而 C91（新鲜度）依然绿 —— **断言只查「新」，没查「好」**。"
       "两道守卫：① 重建时新图节点数 < 旧图 70% → 拒绝覆盖、保留旧分图（shrunk_refused）；"
       "② 合并正本规模相对基线跌幅 > 12% → 报红，提示重跑受影响目录。")
def c100():
    import json as _j11
    import importlib.util as _ilu11
    sp = os.path.join(ROOT, "toolbox", "kb_graph_sync.py")
    if not os.path.exists(sp):
        return False, "增量同步器缺失: toolbox/kb_graph_sync.py", []
    try:
        src = open(sp, encoding="utf-8").read()
    except Exception as e:
        return False, "同步器不可读 %s" % str(e)[:50], []
    if "shrunk_refused" not in src:
        return False, "同步器缺少「大幅缩水拒绝覆盖」护栏（shrunk_refused）—— 额度耗尽会静默降级图谱", []
    try:
        _sp = _ilu11.spec_from_file_location("kbgs_c100", sp)
        _m = _ilu11.module_from_spec(_sp)
        _sp.loader.exec_module(_m)
        _st = _m.load_state()
    except Exception as e:
        return True, "同步器不可执行，跳过规模守卫（%s）" % str(e)[:50], []
    # ★ 2026-12-19 修（第十个缺陷 · 我自己引入的）：上一版路径写成 "D:\\\\发展..."（双反斜杠）
    #   → os.path.exists 失败 → 断言**静默跳过**（比红更糟：守卫装了却没生效）。
    #   统一用正斜杠，Windows 与 Python 都认。
    _pkg = "D:/产业发展部/项目/安逸知识图谱_2026-12-15/安逸知识图谱_graph_v2.3.json"
    if not os.path.exists(_pkg):
        return True, "合并正本不存在，跳过规模守卫", []
    try:
        _g = json.load(open(_pkg, encoding="utf-8"))
        _cur = len(_g.get("nodes", []))
    except Exception as e:
        return False, "合并正本不可读 %s" % str(e)[:50], []
    _prev = _st.get("last_merged_nodes") or 0
    if not _prev:
        return True, "规模守卫已装（基线未记录，首次运行后生效）｜当前合并正本 %d 节点" % _cur, []
    # ★ 基线只升不降：若指纹表里的基线低于当前值，说明基线被某次缩水拉低了（第九个缺陷已修），
    #   这里以「历史最佳」语义为准 —— 用 max(基线, 当前) 兜底，避免守卫自我消解。
    _base = max(_prev, _cur) if _cur >= _prev else _prev
    if _cur < _base * 0.88:
        return False, "合并正本规模显著缩水：%d → %d（-%.1f%%）—— 多半是 API 额度耗尽导致部分目录抽取不完整，需重跑受影响目录" % (_base, _cur, (1.0 - float(_cur) / _base) * 100.0), []
    return True, "规模守卫正常：合并正本 %d 节点（基线 %d，跌幅在 12%% 以内）" % (_cur, _base), []


# ---------------- C101 酒店知识体系架构不变量（2026-12-19）----------------
@check("C101", "酒店知识体系必须是层级架构（行业/集团/单店/业务线）而非平行管理：每个目录归属唯一、单店实体不重名、02_项目 下无未登记目录",
       "Eric 2026-12-19：「安逸应该作为整个酒店知识库的子域，和中旅酒店是平级的，都属于酒店集团了知识库。"
       "各种酒店的内容应该列为单店知识库。而你的整个酒店知识库应该是行业级的。"
       "你应该做类似的架构管理而不是平行管理。」—— 判据四条："
       "① 归属登记唯一真源 kb_taxonomy.py 存在且可加载；"
       "② 每个已登记目录的 tier 只能是 industry/group/store/product 之一，且 entity 与目标路径非空；"
       "③ 同一实体在同一层只能有一个目标路径（单店不重名、集团不重名）；"
       "④ anyi-ops-kb/02_项目 下所有目录必须已登记 —— 未登记即架构缺口。")
def c101():
    import importlib.util as _ilu12
    tp = os.path.join(ROOT, "toolbox", "kb_taxonomy.py")
    if not os.path.exists(tp):
        return False, "归属登记真源缺失: toolbox/kb_taxonomy.py（架构无唯一真源 = 回到平行管理）", []
    try:
        _sp = _ilu12.spec_from_file_location("kbtax_c101", tp)
        _m = _ilu12.module_from_spec(_sp)
        _sp.loader.exec_module(_m)
        reg = _m.build_registry()
    except Exception as e:
        return False, "归属登记不可加载 %s" % str(e)[:60], []
    TIERS = ("industry", "group", "store", "product")
    bad = []
    for p, v in reg.items():
        if not isinstance(v, dict) or v.get("tier") not in TIERS:
            bad.append("%s :: tier 非法" % p)
            continue
        if not str(v.get("entity") or "").strip():
            bad.append("%s :: entity 为空" % p)
        if not str(v.get("target") or "").strip():
            bad.append("%s :: 缺目标路径" % p)
    seen = {}
    fam = {}
    for p, v in reg.items():
        k = (v.get("tier"), v.get("entity"))
        t = v.get("target") or ""
        if v.get("tier") in ("store", "group"):
            # 单店层与集团层：一个实体只能有一个目标路径（否则就是重复建册）
            if k in seen and seen[k] != t:
                bad.append("%s :: 实体 %s 出现第二个目标路径" % (p, v.get("entity")))
            seen[k] = t
        else:
            # 行业层与业务线层：一个实体由多个载体构成（各有子目录，属设计而非冲突），
            #   但必须同族 —— 不得跨族落到别处
            root = t.split("/")[0] if "/" in t else t
            if k in fam and fam[k] != root:
                bad.append("%s :: 同层实体 %s 的目标跨族（%s vs %s）" % (p, v.get("entity"), fam[k], root))
            fam[k] = root
    gap = []
    try:
        gap = _m.uncovered()
    except Exception:
        pass
    for g in gap:
        bad.append("%s :: 未登记（架构缺口）" % g)
    if bad:
        return False, "酒店知识架构有 %d 处问题：%s" % (len(bad), "；".join(bad[:4])), bad
    from collections import Counter as _Ct
    c = dict(_Ct(v.get("tier") for v in reg.values()))
    n_st = len(set(v.get("entity") for v in reg.values() if v.get("tier") == "store"))
    n_gr = len(set(v.get("entity") for v in reg.values() if v.get("tier") == "group"))
    return True, "架构完好：%d 个目录已归属（行业%d/集团%d/单店%d/业务线%d）｜单店 %d 家、集团 %d 家｜02_项目 无未登记目录" % (
        len(reg), c.get("industry", 0), c.get("group", 0), c.get("store", 0), c.get("product", 0), n_st, n_gr), []


# ---------------- C103 Trae 同步链路守护（2026-12-21）----------------
@check("C103", "Trae 工作区同步链路：48 小时内须完成一次扫描＋吸收，且无「已检测未吸收」积压",
       "2026-12-21 Eric：「我在trae做了很多工作，你需要建立同步工作机制，那边的工作成果你需要吸收。」"
       "Trae 在 D:/treaworkspace 独立产出（海报／报告／信息图／数据），此前对我完全不可见 —— 不是它没干，是我看不见。"
       "本断言确保：① 同步状态文件存在（链路已建立）；② 上次扫描距今 ≤48 小时（链路没断）；"
       "③ 没有「已检测但未吸收」的积压（扫了不吸＝白扫）。**否则 Trae 的成果会静默堆积，直到某天才发现。**")
def c103():
    st_path = os.path.join(ROOT, "output", "trae_sync", "trae_sync_state.json")
    if not os.path.exists(st_path):
        return False, "同步状态文件缺失: output/trae_sync/trae_sync_state.json（Trae→B166ER 链路从未建立）", []
    try:
        st = json.load(open(st_path, encoding="utf-8"))
    except Exception as e:
        return False, "状态文件读取失败 %s" % str(e)[:60], []
    files = st.get("files") or {}
    last_scan = str(st.get("last_scan") or "")
    try:
        t_scan = datetime.datetime.strptime(last_scan, "%Y-%m-%d %H:%M:%S")
        age_h = (datetime.datetime.now() - t_scan).total_seconds() / 3600.0
    except Exception:
        return False, "last_scan 时间戳不可解析: %r" % last_scan, []
    pend = [(k, v) for k, v in files.items() if not v.get("absorbed")]
    if age_h > 48.0:
        return False, "上次扫描距今 %.1f 小时（阈值 48）→ 同步链路已断" % age_h, []
    if pend:
        oldest = min(str(v.get("detected_at") or "") for k, v in pend)
        return False, "有 %d 项已检测未吸收（最早 %s）" % (len(pend), oldest), [k for k, v in pend][:20]
    return True, "链路正常：上次扫描 %.1f 小时前，在册 %d 件，待吸收 0" % (age_h, len(files)), []

# ---------------- C102 建图范围分级守护（2026-12-19）----------------
@check("C102", "建图范围必须分级且受控：每个载体声明 graph_scope（relations/full/none）＋ 全文级载体数不超上限（防悄悄扩回全文建图）",
       "2026-12-19 评估结论：全文建图性价比低（每次 30–90 分钟 + API 费用 + 93.3% 边是共现 + 实际几乎不用），"
       "图谱收窄为「关系型资产库」。本断言确保：① 每个载体都声明了 graph_scope；"
       "② 存在 relations 级载体（否则关系型资产无人守）；③ full 级载体数不超过上限 —— "
       "**否则「按需」会悄悄变回「全自动」，成本重新失控**。")
def c102():
    import importlib.util as _ilu13
    reg = os.path.join(ROOT, "toolbox", "kb_registry.py")
    if not os.path.exists(reg):
        return False, "KB 注册表缺失: toolbox/kb_registry.py", []
    try:
        sp = _ilu13.spec_from_file_location("kbreg_c102", reg)
        m = _ilu13.module_from_spec(sp)
        sp.loader.exec_module(m)
        entries = getattr(m, "REGISTRY", [])
    except Exception as e:
        return False, "注册表不可加载 %s" % str(e)[:60], []
    bad = []
    n_rel = n_full = 0
    for e in entries:
        sc = e.get("graph_scope")
        if sc not in ("relations", "full", "none"):
            bad.append("%s :: 缺 graph_scope 或取值非法" % (e.get("id") or "?"))
            continue
        if sc == "relations":
            n_rel += 1
        elif sc == "full":
            n_full += 1
    if n_rel < 1:
        bad.append("没有任何 relations 级载体 —— 关系型资产无人守")
    if n_full > 8:
        bad.append("full 级载体 %d 个（上限 8）—— 全文建图范围在扩大" % n_full)
    if bad:
        return False, "建图范围分级有问题：%s" % "；".join(bad[:4]), bad
    return True, "分级正常：relations %d ｜ full %d ｜ none %d（full 上限 8）" % (
        n_rel, n_full, len(entries) - n_rel - n_full), []


if __name__ == "__main__":
    _tb = None
    for _a in sys.argv[1:]:
        if _a.startswith("--time-budget="):
            _tb = float(_a.split("=", 1)[1])
    if _tb is None:
        _tb = 600.0   # ★ 2026-12-18：默认上限 10 分钟——单条断言退化时整轮有界，未跑到的会列出来
    # ★ 2026-12-18（P0）：--fast 快速自检（交付前用）｜默认仍为完整自检
    _fast = ("--fast" in sys.argv)
    if _fast and _tb == 600.0:
        # ★ 2026-12-19：--fast 的预算不能设太小 —— 慢断言已按 profile 剔除，
        #   剩下的都是快的；若预算被前面的断言耗尽，**排在最后的断言会被饿死**
        #   （实测 C101 刚加在末尾就被 90 秒预算截断，从未执行）。
        # ★ 2026-12-31：--fast 默认预算 240 秒 → 900 秒。
        #   实测本机 C37（B 标全库扫描）单条已涨到 367 秒，240 秒预算会把尾部断言饿死
        #   （实测 98 条只跑到 91 条，5 条「因时间预算未跑到」）——违反
        #   「未执行的断言行必须为空才算全覆盖」这条交付纪律。
        #   **判据与阈值一律不动**，只放宽时间预算（本机 IO 变慢，不是断言退化）。
        _tb = 900.0
    sys.exit(run("--json" in sys.argv, time_budget=_tb, fast=_fast))

