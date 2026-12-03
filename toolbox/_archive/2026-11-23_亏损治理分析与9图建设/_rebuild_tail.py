# -*- coding: utf-8 -*-
"""整段重建 selfcheck.py 的 run() 尾部，按原始缩进还原"""
import io, os, sys, py_compile, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SC = os.path.join(WS, 'toolbox', 'selfcheck.py')
L = open(SC, encoding='utf-8').read().split('\n')

i = next((k for k, l in enumerate(L) if l.startswith('def run(as_json=False):')), None)
print('run() 起始行:', i)
if i is None:
    print('!! 未找到 def run'); sys.exit(1)

TAIL = '''def run(as_json=False):
    res = []
    npass = 0
    for c in CHECKS:
        try:
            ok, msg, det = c["fn"]()
        except Exception as e:
            ok, msg, det = False, "检查执行异常 %s" % str(e)[:60], []
        if ok:
            npass += 1
        res.append({"id": c["id"], "title": c["title"], "rule": c["rule"], "ok": ok, "msg": msg, "det": det})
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
        print("  %d/%d 通过" % (npass, len(res)))
    return 0 if npass == len(res) else 1

if __name__ == "__main__":
    sys.exit(run("--json" in sys.argv))
'''

new = L[:i] + TAIL.split('\n')
open(SC, 'w', encoding='utf-8').write('\n'.join(new))
print('run() 尾部已整段重建，总行数:', len(new))

try:
    py_compile.compile(SC, doraise=True)
    print('语法检查: OK')
except Exception as e:
    print('语法检查失败:', str(e)[:200])
    sys.exit(1)

r = subprocess.run([sys.executable, SC], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
out = r.stdout or ''
print('')
print('\n'.join(out.split('\n')[-16:]))
if r.stderr:
    print('STDERR:', r.stderr[-500:])
