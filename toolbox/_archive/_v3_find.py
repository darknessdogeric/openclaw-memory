import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb'
hits = []
for base, dirs, files in os.walk(kb):
    for fn in files:
        if not fn.endswith('.md'): continue
        p = os.path.join(base, fn)
        if '10-30' in fn or '10月30' in fn or '科创部' in fn or '数字化转型' in fn or '讨论纪要' in fn:
            hits.append(p)
for p in hits:
    print(os.path.relpath(p, kb))