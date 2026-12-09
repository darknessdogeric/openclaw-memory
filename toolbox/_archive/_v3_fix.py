import io, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\build_ahl_2027_model_v3.py'
t = io.open(p, encoding='utf-8').read()
old = '    return dict(aip=aip, meter_rev=meter_rev, var_cost=var_cost,'
new = '    return dict(aip=aip, meter_rev=meter_rev, var_cost=var_cost, out_pkg=out_pkg, out_srv=out_srv, out_val=out_val,'
if old in t:
    t = t.replace(old, new, 1)
    print('patched dict')
else:
    print('dict already ok')
old2 = 'if False else D[2027]["out"]'
new2 = ''
if old2 in t:
    t = t.replace(old2, new2, 1)
    print('patched row')
else:
    print('row already ok')
io.open(p, 'w', encoding='utf-8', newline=chr(10)).write(t)
print('written')