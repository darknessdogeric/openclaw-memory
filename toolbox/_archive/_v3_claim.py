import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
pat = ['强制接入','统一大模型','专属智能体','基座已建','大模型已','微调已','重复建设']
found = []
for base, dirs, files in os.walk(ROOT):
    dirs[:] = [d for d in dirs if d not in ('.git','node_modules','__pycache__','.chroma_db','.tmp','.venv')]
    for fn in files:
        if not fn.endswith('.md'): continue
        p = os.path.join(base, fn)
        rel = os.path.relpath(p, ROOT)
        if not (rel.startswith('anyi-ops-kb') or rel.startswith('memory')): continue
        try:
            t = io.open(p, encoding='utf-8', errors='replace').read()
        except Exception:
            continue
        if len(t) > 3_000_000: continue
        for i, l in enumerate(t.split(chr(10))):
            if any(k in l for k in pat):
                found.append((rel, i+1, l.strip()[:170]))
                break
print('files with hits:', len(found))
for rel, i, l in found[:40]:
    print(' %s:%d' % (rel, i))
    print('   ', l)