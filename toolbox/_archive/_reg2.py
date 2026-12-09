import os, io, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
tb = os.path.join(ROOT, 'toolbox')
arc = os.path.join(tb, '_archive')
# 两个字面上被引用的脚本仍在位？
for n in ['_c35_impl.py','_c38_impl.py','_c68_impl.py','_diag.py','_mk_mt_docx.py','_hb_tick.py','_mk_chair_gongwen3.py']:
    print(' ', n, 'root' if os.path.exists(os.path.join(tb,n)) else ('archive' if os.path.exists(os.path.join(arc,n)) else 'MISSING'))
print()
# 登记集合内容核对
reg = os.path.join(arc, '_protected_root_scripts.txt')
for l in io.open(reg, encoding='utf-8').read().splitlines():
    if l.strip() and not l.startswith('#'):
        print(' ', l[:110])