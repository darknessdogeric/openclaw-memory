import os, io, sys, time
sys.stdout.reconfigure(encoding='utf-8')
tb = r'D:\\B166ER-openclaw\\workspace\\toolbox'
p = os.path.join(tb, '_f11.py')
print('exists', os.path.exists(p))
if os.path.exists(p):
    st = os.stat(p)
    print('size', st.st_size, 'mtime', time.ctime(st.st_mtime))
    t = io.open(p, encoding='utf-8', errors='replace').read()
    print('--- head ---')
    for l in [x for x in t.split(chr(10)) if x.strip()][:14]:
        print('  ', l[:130])
print()
print('--- 是否被引用 ---')
import re
PAT = re.compile(r'_f11')
hits = []
for base, dirs, files in os.walk(r'D:\\B166ER-openclaw\\workspace'):
    dirs[:] = [d for d in dirs if d not in ('.git','node_modules','__pycache__','.chroma_db','.venv','.tmp')]
    for fn in files:
        if not fn.endswith(('.py','.md','.ps1','.txt','.json')):
            continue
        fp = os.path.join(base, fn)
        if os.path.abspath(fp) == os.path.abspath(p):
            continue
        try:
            data = open(fp,'rb').read()
        except Exception:
            continue
        if len(data) > 4_000_000:
            continue
        if PAT.search(data.decode('utf-8','replace')):
            hits.append(os.path.relpath(fp, r'D:\\B166ER-openclaw\\workspace'))
print('referenced by', len(hits))
for h in hits[:10]:
    print('  ', h)