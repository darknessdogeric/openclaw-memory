import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
hits = []
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in ('.git','node_modules','__pycache__','.chroma_db','.tmp','.venv')]
    for fn in files:
        if not fn.endswith(('.md','.txt','.json')): continue
        p = os.path.join(base, fn)
        rel = os.path.relpath(p, ROOT)
        if not (rel.startswith('anyi-ops-kb') or rel.startswith('memory')): continue
        try:
            t = io.open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if len(t) > 3_000_000: continue
        for i, l in enumerate(t.split(chr(10))):
            if '43.5' in l or '43.5' in l:
                hits.append((rel, i+1, l.strip()[:190]))
print('hits', len(hits))
for rel, i, l in hits[:25]:
    print(' %s:%d' % (rel, i))
    print('   ', l)