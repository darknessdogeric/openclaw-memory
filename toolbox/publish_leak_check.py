import os, sys, json, argparse

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

TOOLBOX = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(TOOLBOX)
VAULT = os.path.join(WORKSPACE, "obsidian-vault")
MARKERS_FILE = os.path.join(TOOLBOX, "_internal_markers.txt")

def load_markers():
    out = []
    try:
        with open(MARKERS_FILE, encoding="utf-8") as f:
            for l in f:
                s = l.strip()
                if s: out.append(s)
    except Exception:
        pass
    return out

def scan(limit_per_marker=40):
    markers = load_markers()
    hits = {}
    total = 0
    for r2, dirs, files in os.walk(VAULT):
        dirs[:] = [d for d in dirs if d not in (".obsidian", ".git")]
        for f in files:
            if not f.endswith(".md"): continue
            p = os.path.join(r2, f)
            rel = os.path.relpath(p, VAULT).replace(os.sep, "/")
            try:
                t = open(p, encoding="utf-8", errors="replace").read()
            except Exception:
                continue
            matched = [m for m in markers if m in f or m in t]
            if matched:
                total += 1
                for m in matched:
                    hits.setdefault(m, []).append(rel)
    return markers, hits, total

def main():
    ap = argparse.ArgumentParser(description="发布层泄漏自检：obsidian-vault 内不得出现内部件")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--strict", action="store_true", help="有命中即退出码 1（用于挂 cron/selfcheck）")
    a = ap.parse_args()
    if not os.path.isdir(VAULT):
        print("vault not found: " + VAULT)
        return 0
    markers, hits, total = scan()
    if a.json:
        print(json.dumps({"total": total, "markers": {k: v for k, v in hits.items()}}, ensure_ascii=False, indent=2))
    else:
        print("[publish_leak_check] vault=" + VAULT)
        print("[publish_leak_check] markers=" + str(len(markers)) + " 命中文件 " + str(total) + " 件")
        for m in sorted(hits):
            print("   " + m + " → " + str(len(hits[m])) + " 件")
            for x in hits[m][:8]:
                print("      " + x[:140])
        if total == 0:
            print("   ✓ 未发现内部件特征")
    if a.strict and total > 0:
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())