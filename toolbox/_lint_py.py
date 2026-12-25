import sys, re
HEADS = ("for ", "while ", "def ", "class ", "with ", "elif ", "except", "finally")
bad = []
for path in sys.argv[1:]:
    try:
        lines = open(path, encoding="utf-8").read().split(chr(10))
    except Exception as e:
        print("READ-FAIL " + path + " " + str(e)[:60])
        continue
    for i, l in enumerate(lines, 1):
        s = l.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith(HEADS) and not s.endswith(":"):
            bad.append((path, i, s[:90]))
        if s.startswith("for ") or s.startswith("while "):
            if s.count("(") != s.count(")"):
                bad.append((path, i, "UNBALANCED " + s[:80]))
if bad:
    for p, i, s in bad:
        print("LINT " + p + ":" + str(i) + " " + s)
    sys.exit(1)
print("LINT-OK")