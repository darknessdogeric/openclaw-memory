import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def P(rel):
    return os.path.join(HERE, rel.replace("/", os.sep))

checks = []
def ck(name, cond, detail=""):
    checks.append((name, bool(cond), detail))

ck("README one-pager exists", os.path.exists(P("00_README_怎么用这个包.md")))

for f in ["persona/SOUL.md", "persona/IDENTITY.md", "rules/AGENTS.md", "rules/USER.md", "memory/MEMORY.md"]:
    ck("layer file " + f, os.path.exists(P(f)))

try:
    msize = os.path.getsize(P("memory/MEMORY.md"))
    ck("MEMORY.md non-trivial", msize > 50000, str(msize) + "B")
except Exception as e:
    ck("MEMORY.md non-trivial", False, str(e)[:60])

try:
    idx = open(P("skills/SKILLS_INDEX.txt"), encoding="utf-8").read().split(chr(10))
    names = [x for x in idx if x.strip()]
    dirs = [d for d in os.listdir(P("skills")) if os.path.isdir(os.path.join(P("skills"), d))]
    ck("skills index matches dirs", len(names) == len(dirs), "index=" + str(len(names)) + " dirs=" + str(len(dirs)))
except Exception as e:
    ck("skills index matches dirs", False, str(e)[:60])

try:
    snap = open(P("knowledge/kb_registry_snapshot.txt"), encoding="utf-8", errors="replace").read()
    ck("knowledge snapshot non-empty", len(snap) > 500, str(len(snap)) + " chars")
    ck("knowledge howtofetch exists", os.path.exists(P("knowledge/HOW_TO_FETCH.md")))
except Exception as e:
    ck("knowledge snapshot non-empty", False, str(e)[:60])

try:
    cfg = open(P("runtime/openclaw.redacted.json"), encoding="utf-8").read()
    ck("runtime config redacted", "***REDACTED***" in cfg)
    pat = re.compile(r"(sk|ark)-[A-Za-z0-9_\-]{20,}")
    real = pat.findall(cfg)
    ck("no plaintext key in runtime config", len(real) == 0, str(len(real)) + " hits")
except Exception as e:
    ck("runtime config redacted", False, str(e)[:60])

ck("secrets manifest exists", os.path.exists(P("runtime/SECRETS_MANIFEST.md")))

try:
    ck("sessions index present", os.path.exists(P("sessions/sessions_index.txt")))
    ck("no session body files", not os.path.exists(P("sessions/bodies")))
except Exception as e:
    ck("sessions index present", False, str(e)[:60])

try:
    ti = open(P("toolchain/TOOLBOX_INVENTORY.txt"), encoding="utf-8").read()
    ck("toolchain inventory non-empty", len(ti.split(chr(10))) > 5, str(len(ti.split(chr(10)))) + " entries")
except Exception as e:
    ck("toolchain inventory non-empty", False, str(e)[:60])

ok = sum(1 for c in checks if c[1])
bad = [c for c in checks if not c[1]]
print("RECOVERY-DRILL: " + str(ok) + "/" + str(len(checks)) + " passed")
for n, o, d in checks:
    print(("  PASS " if o else "  FAIL ") + n + ((" (" + d + ")") if d else ""))
print("RESULT: " + ("RECOVERABLE" if not bad else "NOT-RECOVERABLE"))
sys.exit(1 if bad else 0)