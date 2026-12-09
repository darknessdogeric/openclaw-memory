import sys, io, os, time
sys.stdout.reconfigure(encoding='utf-8', line_buffering=True)
sys.path.insert(0, r'D:\\B166ER-openclaw\\workspace\\toolbox')
import selfcheck as sc
fails = []
for c in sc.CHECKS:
    t0 = time.time()
    try:
        ok, msg, det = c['fn']()
    except Exception as e:
        ok, msg, det = False, 'EXC ' + str(e)[:100], []
    dt = time.time() - t0
    print('%s %s %.1fs | %s' % ('PASS' if ok else 'FAIL', c['id'], dt, msg[:100]), flush=True)
    if not ok:
        fails.append((c['id'], c['title'], msg, str(det)[:300]))
print('=== SUMMARY ===')
print('total', len(sc.CHECKS), 'fail', len(fails))
for f in fails:
    print('FAIL', f[0], '|', f[1])
    print('   ', f[2][:220])
    print('   ', f[3][:220])