import json, os, hashlib, sys

HERE = os.path.dirname(os.path.abspath(__file__))

def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

man = json.load(open(os.path.join(HERE, "01_manifest.json"), encoding="utf-8"))
bad = []
n = 0
for it in man["items"]:
    p = os.path.join(HERE, it["path"].replace("/", os.sep))
    if not os.path.exists(p):
        bad.append(it["path"] + " MISSING")
        continue
    n += 1
    if md5(p) != it["md5"]:
        bad.append(it["path"] + " MD5-MISMATCH")

print("checked=" + str(n) + " bad=" + str(len(bad)))
for b in bad[:30]:
    print("  " + b)
sys.exit(1 if bad else 0)