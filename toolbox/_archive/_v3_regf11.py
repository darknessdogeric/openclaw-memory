import io, os, sys, time
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
reg = os.path.join(ROOT, 'toolbox', '_archive', '_protected_root_scripts.txt')
t = io.open(reg, encoding='utf-8').read()
line = '_f11.py | 非本项目脚本，2026-12-08 10:57 由其他任务写入的房价考核评分表处理脚本，内容与 AI 项目无关；非本人所建，不删除，登记保留以免被清理'
if '_f11.py' not in t:
    lines = t.split(chr(10))
    out = []
    for l in lines:
        out.append(l)
        if l.strip() and not l.startswith('#') and l.split('|')[0].strip() > '_f11.py':
            pass
    # 插到最后一条登记之前
    idx = None
    for i, l in enumerate(out):
        if l.strip() and not l.startswith('#'):
            idx = i
    if idx is not None:
        out.insert(idx, line)
    else:
        out.append(line)
    io.open(reg, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(out))
    print('已登记 _f11.py')
else:
    print('已登记')
print('--- 目录内登记行数 ---')
n = sum(1 for l in io.open(reg, encoding='utf-8').read().split(chr(10)) if l.strip() and not l.startswith('#'))
print(n)