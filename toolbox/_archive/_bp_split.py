import io, sys
sys.stdout.reconfigure(encoding='utf-8')
base = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\'
src = base + 'build_bp_model_v1.py'
lines = io.open(src, encoding='utf-8').read().split(chr(10))
# 原首段到 '# __P2__' 为止（其后是之前合并的内容，要丢弃）
end = None
for i, l in enumerate(lines):
    if l.strip() == '# __P2__':
        end = i
        break
print('p1 end line', end)
p1 = lines[:end+1]
p1 = [l.replace(chr(0x201C), chr(39)).replace(chr(0x201D), chr(39)) for l in p1]
io.open(base + '_bp_p1.py', 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(p1))
print('wrote _bp_p1.py lines', len(p1))