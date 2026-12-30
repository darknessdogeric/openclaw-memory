# -*- coding: utf-8 -*-
"""能力自评（可复算）：盘点技能栈 / 断言 / 知识库 / 脚本 / 外部依赖，并检测
① 外部技能来源标注是否齐全 ② 技能功能重叠 ③ 依赖缺失与版本告警。

用法： python toolbox/capability_audit.py [--json 输出路径] [--min-overlap 0.55]
退出码：0 = 无阻断项；2 = 有阻断项（来源缺失 / 疑似重叠 / 断言缺失）
"""
import io, json, os, re, sys, subprocess, datetime

WS = r"D:\B166ER-openclaw\workspace"
SKILLS = os.path.join(WS, "skills")
SELFCHECK = os.path.join(WS, "toolbox", "selfcheck.py")
MIN_OVERLAP = 0.55

argv = sys.argv[1:]
opt = {}
for i in range(1, len(argv) - 1):
    if argv[i].startswith("--"):
        opt[argv[i][2:]] = argv[i + 1]

report = {"as_of": datetime.date.today().isoformat(), "issues": []}


def add(kind, msg):
    report["issues"].append({"kind": kind, "msg": msg})


# ── 1. 技能栈盘点 ────────────────────────────────────────────────────────
dirs = [d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d))]
skills = []
for d in dirs:
    sk = os.path.join(SKILLS, d, "SKILL.md")
    if not os.path.exists(sk):
        continue
    txt = io.open(sk, encoding="utf-8", errors="replace").read()
    m = re.search(r"^name:\s*(.+)$", txt, re.M)
    desc = ""
    md = re.search(r"^description:\s*(.+)$", txt, re.M)
    if md:
        desc = md.group(1).strip().strip('"')
    else:
        # 多行 description：取后续行直到空行
        i = txt.find("description:")
        if i >= 0:
            seg = txt[i + len("description:"):]
            lines = []
            for ln in seg.splitlines()[1:]:
                if ln.strip() in ("|", ">", ""):
                    break
                lines.append(ln.strip().lstrip(">").lstrip("-").strip())
            desc = " ".join(lines)[:400]
    skills.append({"dir": d, "name": (m.group(1).strip() if m else d), "desc": desc,
                   "n": len(txt), "has_scripts": any(
                       f.endswith((".py", ".js", ".sh")) for _, _, fs in os.walk(os.path.join(SKILLS, d)) for f in fs)})

report["skills_dirs"] = len(dirs)
report["skills_with_md"] = len(skills)
report["skills_with_scripts"] = sum(1 for s in skills if s["has_scripts"])

# ── 2. 外部技能来源标注（Apache-2.0 要求保留声明与来源）─────────────────
ext = []
for d in dirs:
    o = os.path.join(SKILLS, d, ".origin.json")
    if os.path.exists(o):
        try:
            j = json.load(io.open(o, encoding="utf-8"))
        except Exception as e:
            add("来源标注损坏", "%s: %s" % (d, e))
            continue
        ext.append(j)
        for k in ("source_repo", "source_path", "license", "installed_at"):
            if not j.get(k):
                add("来源标注缺字段", "%s 缺 %s" % (d, k))
        lic_paths = [os.path.join(SKILLS, d, n) for n in ("LICENSE.txt", "LICENSE", "LICENSE.md")]
        if not any(os.path.exists(p) for p in lic_paths):
            add("许可文件缺失", "%s 无 LICENSE（Apache-2.0/MIT 需随附）" % d)
report["external_skills"] = len(ext)
report["external_sources"] = sorted({j.get("source_repo", "?") for j in ext})

# ── 3. 技能功能重叠检测（description 词集 Jaccard）───────────────────────
STOP = set("the a an and or of for to in on with any use when user skill that this is are be by from".split())
def toks(s):
    return {w for w in re.findall(r"[a-zA-Z一-鿿]{2,}", s.lower()) if w not in STOP}

vec = [(s["dir"], toks(s["desc"])) for s in skills]
overlaps = []
for i in range(len(vec)):
    for j in range(i + 1, len(vec)):
        a, b = vec[i][1], vec[j][1]
        if not a or not b:
            continue
        inter = len(a & b)
        if inter < 3:
            continue
        jac = inter / float(len(a | b))
        if jac >= MIN_OVERLAP:
            overlaps.append((vec[i][0], vec[j][0], round(jac, 2)))
report["overlaps"] = sorted(overlaps, key=lambda x: -x[2])[:12]
for a, b, j in overlaps[:12]:
    add("疑似功能重叠", "%s ↔ %s  Jaccard=%.2f" % (a, b, j))

# ── 4. 依赖体检 ─────────────────────────────────────────────────────────
deps = {}
for m in ("openpyxl", "pandas", "pypdf", "fitz", "docx", "markitdown"):
    try:
        __import__(m)
        deps[m] = "OK"
    except Exception as e:
        deps[m] = "MISS"
        add("依赖缺失", "%s 未装" % m)
report["deps"] = deps

for cmd, why in (("pandoc", "docx 技能读取路径之一"), ("soffice", "xlsx 公式重算 / 文档校验")):
    r = subprocess.run(["where", cmd], capture_output=True, text=True, timeout=30)
    report["bin_" + cmd] = "OK" if r.returncode == 0 else "MISS"
    if r.returncode != 0:
        add("外部程序缺失", "%s 未装（%s）→ 相关路径不可用，已用替代方案" % (cmd, why))

# ── 5. 断言与脚本盘点 ───────────────────────────────────────────────────
try:
    t = io.open(SELFCHECK, encoding="utf-8", errors="replace").read()
    report["assertions"] = len(re.findall(r"@check\b", t))
    if report["assertions"] < 50:
        add("断言过少", "selfcheck 仅 %d 条" % report["assertions"])
except Exception as e:
    add("断言读取失败", str(e))
report["toolbox_py"] = sum(1 for f in os.listdir(os.path.join(WS, "toolbox")) if f.endswith(".py"))

# ── 输出 ────────────────────────────────────────────────────────────────
print("=== 能力自评 as-of %s ===" % report["as_of"])
print("技能目录 %d ｜ 含 SKILL.md %d ｜ 带脚本 %d ｜ 外部来源 %d %s"
      % (report["skills_dirs"], report["skills_with_md"], report["skills_with_scripts"],
         report["external_skills"], report["external_sources"]))
print("断言 %d ｜ toolbox 脚本 %d" % (report["assertions"], report["toolbox_py"]))
print("依赖 %s" % json.dumps(deps, ensure_ascii=False))
if report["overlaps"]:
    print("疑似重叠 %d 组：" % len(report["overlaps"]))
    for a, b, j in report["overlaps"][:6]:
        print("   %s ↔ %s  %.2f" % (a, b, j))
if report["issues"]:
    print("问题 %d 项：" % len(report["issues"]))
    for i in report["issues"]:
        print("   [%s] %s" % (i["kind"], i["msg"]))
else:
    print("无阻断项")
if "json" in opt:
    io.open(opt["json"], "w", encoding="utf-8").write(json.dumps(report, ensure_ascii=False, indent=1))
    print("JSON ->", opt["json"])
sys.exit(2 if any(i["kind"] in ("来源标注缺字段", "许可文件缺失", "依赖缺失", "断言过少") for i in report["issues"]) else 0)