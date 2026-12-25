import os, sys, json, shutil, subprocess, datetime, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
NL = chr(10)
WS = "D:/B166ER-openclaw/workspace"
HOME = "C:/Users/ericz"
TB = WS + "/toolbox"
PY = "C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe"
STAMP = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
OUT = WS + "/output/agent_portable/" + STAMP
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
MANIFEST = []
def md5(p):
    h = hashlib.md5()
    try:
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
    except Exception:
        return None
    return h.hexdigest()
def put(src, rel, cat):
    if not os.path.exists(src):
        return False
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    MANIFEST.append({"path": rel.replace(os.sep, "/"), "md5": md5(dst), "size": os.path.getsize(dst), "category": cat})
    return True
def put_text(text, rel, cat):
    dst = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8", newline=NL) as f:
        f.write(text)
    MANIFEST.append({"path": rel.replace(os.sep, "/"), "md5": md5(dst), "size": os.path.getsize(dst), "category": cat})
def run(cmd, cwd=None, t=900):
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=t, cwd=cwd)
        return (r.stdout + r.stderr).decode("utf-8", "replace")
    except Exception as e:
        return "ERR " + str(e)[:200]
def dsize(p):
    t = 0
    for r2, dirs, files in os.walk(p):
        for f in files:
            try:
                t += os.path.getsize(os.path.join(r2, f))
            except Exception:
                pass
    return t
print("=== 1. persona / rules / memory ===")
put(WS + "/SOUL.md", "persona/SOUL.md", "persona")
put(WS + "/IDENTITY.md", "persona/IDENTITY.md", "persona")
put(WS + "/AGENTS.md", "rules/AGENTS.md", "rules")
put(WS + "/USER.md", "rules/USER.md", "rules")
put(WS + "/MEMORY.md", "memory/MEMORY.md", "memory")
MD = WS + "/memory"
cut = (datetime.date.today() - datetime.timedelta(days=45)).isoformat()
diary_n = 0
for f in sorted(os.listdir(MD)):
    if not f.endswith(".md"): continue
    if f[:10] < cut: continue
    if put(os.path.join(MD, f), "memory/diary/" + f, "memory"):
        diary_n += 1
print("   diaries: " + str(diary_n))
SI = HOME + "/self-improving"
for f in ["rules.md", "corrections.md", "index.md", "CANONICAL.md", "PREFLIGHT.md", "error-taxonomy.md"]:
    put(os.path.join(SI, f), "memory/self-improving/" + f, "memory")
print("=== 2. skills ===")
SK = WS + "/skills"
skill_dirs = []
skill_index = []
for d in sorted(os.listdir(SK)):
    sp = os.path.join(SK, d)
    if not os.path.isdir(sp): continue
    sk = os.path.join(sp, "SKILL.md")
    if not os.path.exists(sk): continue
    skill_dirs.append(d)
    ttl = ""
    for l in open(sk, encoding="utf-8", errors="replace").read().split(NL)[:20]:
        if l.startswith("title:"):
            ttl = l.split(":", 1)[1].strip().strip(chr(34))
            break
    skill_index.append(d + " :: " + ttl)
    for r2, dirs, files in os.walk(sp):
        dirs[:] = [x for x in dirs if x not in ("node_modules", "__pycache__", ".git")]
        for f in files:
            if not f.endswith((".md", ".py", ".sh", ".js", ".json", ".txt")): continue
            fp = os.path.join(r2, f)
            rel = os.path.relpath(fp, SK)
            put(fp, "skills/" + rel.replace(os.sep, "/"), "skills")
print("   skills: " + str(len(skill_dirs)))
print("=== 3. knowledge ===")
put_text(run([PY, TB + "/kb_registry.py", "--scan"], cwd=WS), "knowledge/kb_registry_snapshot.txt", "knowledge")
led = WS + "/anyi-ops-kb/00_来源台账.md"
if os.path.exists(led):
    put_text(open(led, encoding="utf-8", errors="replace").read()[:20000], "knowledge/00_来源台账_head.md", "knowledge")
put_text(open(TB + "/_tpl_howtofetch.md", encoding="utf-8").read(), "knowledge/HOW_TO_FETCH.md", "knowledge")
print("=== 4. runtime (redacted) ===")
SECRETS = ["apikey", "token", "password", "secret", "authorization"]
def redact(o):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            lk = str(k).lower()
            if any(s in lk for s in SECRETS) and isinstance(v, str) and v:
                out[k] = "***REDACTED***"
            else:
                out[k] = redact(v)
        return out
    if isinstance(o, list):
        return [redact(x) for x in o]
    return o
cfgp = "D:/B166ER-openclaw/openclaw.json"
if os.path.exists(cfgp):
    put_text(json.dumps(redact(json.load(open(cfgp, encoding="utf-8"))), ensure_ascii=False, indent=2), "runtime/openclaw.redacted.json", "runtime")
put_text(open(TB + "/_tpl_secrets.md", encoding="utf-8").read(), "runtime/SECRETS_MANIFEST.md", "runtime")
print("=== 5. toolchain ===")
inv = []
for f in sorted(os.listdir(TB)):
    if f.endswith(".py"):
        fp = os.path.join(TB, f)
        inv.append(f + " (" + str(os.path.getsize(fp)) + "B)")
put_text(NL.join(inv), "toolchain/TOOLBOX_INVENTORY.txt", "toolchain")
put_text(run([PY, "--version"]), "toolchain/python_version.txt", "toolchain")
put_text(run([PY, "-m", "pip", "freeze"]), "toolchain/pip_freeze.txt", "toolchain")
put_text(run(["schtasks", "/query", "/fo", "CSV", "/v"]), "toolchain/scheduled_tasks.csv", "toolchain")
put_text(run(["openclaw", "cron", "list", "--json"]), "toolchain/cron_jobs.json", "toolchain")
for rel in ["run_local_asr.cmd", "local_asr_server.py", "voice_minutes.py", "kb_graph_sync.py", "publish_leak_check.py", "_lint_py.py", "_internal_markers.txt", "agent_export.py"]:
    put(os.path.join(TB, rel), "toolchain/" + rel, "toolchain")
print("=== 6. sessions index ===")
put_text(open(TB + "/_tpl_sessions.md", encoding="utf-8").read(), "sessions/INDEX.md", "sessions")
put_text(run(["openclaw", "sessions", "list"])[:60000], "sessions/sessions_index.txt", "sessions")
put_text("state db: D:/B166ER-openclaw/state/openclaw.sqlite" + NL + "(session bodies are not exported here; see INDEX.md)", "sessions/WHERE_IS_STATE.txt", "sessions")
print("=== 7. skills index ===")
put_text(open(TB + "/_tpl_skills_index.md", encoding="utf-8").read().replace("{{SKILL_COUNT}}", str(len(skill_dirs))), "skills/INDEX.md", "skills")
put_text(NL.join(skill_index), "skills/SKILLS_INDEX.txt", "skills")
print("=== 8. verify script + manifest ===")
put(TB + "/_tpl_verify.py", "02_verify.py", "manifest")
man = {"generated": datetime.datetime.now().isoformat(timespec="seconds"), "bundle": STAMP, "files": len(MANIFEST), "skills": len(skill_dirs), "items": MANIFEST}
put_text(json.dumps(man, ensure_ascii=False, indent=2), "01_manifest.json", "manifest")
print("=== 9. readme + verify run ===")
tpl = open(TB + "/_agent_export_readme.tmpl.md", encoding="utf-8").read()
vr = run([PY, os.path.join(OUT, "02_verify.py")]).strip()
first = (vr.split(NL) or [""])[0][:90]
tpl = tpl.replace("{{GENERATED}}", datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
tpl = tpl.replace("{{FILE_COUNT}}", str(len(MANIFEST) + 2))
tpl = tpl.replace("{{TOTAL_SIZE}}", str(round(dsize(OUT) / 1048576.0, 2)) + " MB")
tpl = tpl.replace("{{SKILL_COUNT}}", str(len(skill_dirs)))
tpl = tpl.replace("{{SESSION_COUNT}}", "-")
tpl = tpl.replace("{{VERIFY}}", first)
put_text(tpl, "00_README_怎么用这个包.md", "readme")
print("   verify: " + first)
print("=== 10. secret scan ===")
SUSPECT = ["ark-", "sk-", "Bearer ", "api_key", "apikey", "appid"]
hits = []
for r2, dirs, files in os.walk(OUT):
    for f in files:
        fp = os.path.join(r2, f)
        try:
            if os.path.getsize(fp) > 2000000: continue
            s = open(fp, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        for k in SUSPECT:
            if k in s:
                hits.append(os.path.relpath(fp, OUT) + " :: " + k)
print("   suspect hits: " + str(len(hits)))
for h in hits[:25]:
    print("      " + h)
print("=== 11. tree ===")
print("   bundle: " + OUT)
print("   files: " + str(len(MANIFEST) + 3) + "  size: " + str(round(dsize(OUT) / 1048576.0, 2)) + " MB")
for d in sorted(os.listdir(OUT)):
    dp = os.path.join(OUT, d)
    if os.path.isdir(dp):
        c = sum(len(f) for _, _, f in os.walk(dp))
        print("      " + d + "/ (" + str(c) + " files)")
    else:
        print("      " + d + " (" + str(os.path.getsize(dp)) + "B)")
print("BUNDLE_PATH=" + OUT)