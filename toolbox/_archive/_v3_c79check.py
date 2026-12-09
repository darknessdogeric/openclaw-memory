import sys, io, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, r'D:\\B166ER-openclaw\\workspace\\toolbox')
import selfcheck as sc
for c in sc.CHECKS:
    if c['id'] in ('C75','C77','C78','C79','C63','C64'):
        ok, msg, det = c['fn']()
        print(('PASS' if ok else 'FAIL'), c['id'], '|', msg[:120])