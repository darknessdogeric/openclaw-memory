import io, os, sys, glob
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb'
pat = ['统一大模型','基座','微调','智能体','已建','未建','相关数据中台']
for base, dirs, files in os.walk(kb):
    for fn in files:
        if not fn.endswith('.md'): continue
        p = os.path.join(base, fn)
        if '2026-10-30' not in fn and '10-30' not in fn and '科创' not in fn and '数字化' not in fn:
            continue
        t = io.open(p, encoding='utf-8', errors='replace').read()
        hits = []
        for i, l in enumerate(t.split(chr(10))):
            if any(k in l for k in pat):
                hits.append((i+1, l.strip()[:150]))
        if hits:
            print('===', os.path.relpath(p, kb))
            for i, l in hits[:14]:
                print('  %4d %s' % (i, l))
            print()