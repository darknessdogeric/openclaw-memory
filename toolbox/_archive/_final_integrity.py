import os, io, sys, re, time
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
tb = os.path.join(ROOT, 'toolbox')
arc = os.path.join(tb, '_archive')
names = set()
for d in (tb, arc):
    for fn in os.listdir(d):
        p = os.path.join(d, fn)
        if os.path.isfile(p) and fn.startswith('_') and fn.endswith(('.py','.ps1','.bat','.cmd')):
            names.add(fn)
PAT = re.compile('|'.join(re.escape(n) for n in sorted(names)).encode())
hits = {}
t0 = time.time()
n = 0
SKIP = {'.git','node_modules','__pycache__','.chroma_db','.venv','venv','.pytest_cache'}
for base, dirs, files in os.walk(ROOT):
    rel = os.path.relpath(base, ROOT)
    dirs[:] = [d for d in dirs if d not in SKIP]
    if not (rel == '.' or rel.startswith(('anyi-ops-kb','memory','toolbox'))):
        dirs[:] = []
        continue
    for fn in files:
        if not fn.endswith(('.py','.ps1','.md','.json','.txt','.yaml','.yml','.bat','.cmd','.csv','.html')):
            continue
        p = os.path.join(base, fn)
        try:
            data = open(p,'rb').read()
        except Exception:
            continue
        if len(data) > 4_000_000:
            continue
        n += 1
        for m in set(PAT.findall(data)):
            hits.setdefault(m.decode('utf-8','replace'), set()).add(os.path.relpath(p, ROOT))
print('scanned', n, 'in', round(time.time()-t0,1), 's | referenced', len(hits))
missing = [(k, sorted(v)[0]) for k, v in sorted(hits.items())
           if not os.path.exists(os.path.join(tb, k)) and not os.path.exists(os.path.join(arc, k))]
print('\n引用但文件不存在 =', len(missing))
for k, s in missing:
    print('  ', k, '<-', s)
left = sorted(fn for fn in os.listdir(tb) if fn.startswith('_') and fn.endswith(('.py','.ps1','.bat','.cmd')))
print('\n根目录下开线脚本 =', len(left))
reg = os.path.join(arc, '_protected_root_scripts.txt')
parsed = set()
for l in io.open(reg, encoding='utf-8').read().splitlines():
    l = l.strip()
    if l and not l.startswith('#'):
        parsed.add(l.split('|')[0].strip())
print('登记集合 ≠ 实际：', sorted(parsed ^ set(left)))
tmp = [fn for fn in os.listdir(arc) if fn.startswith('_v2_')]
print('剩余 _v2_ 临时脚本 =', tmp)