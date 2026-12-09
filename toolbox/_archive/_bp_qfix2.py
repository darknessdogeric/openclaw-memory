import io, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_archive\\_bp_p3.py'
lines = io.open(p, encoding='utf-8').read().split(chr(10))
for i, l in enumerate(lines):
    if '根因' in l and 'note(' in l:
        print('LINE', i+1)
        print(repr(l))
        # 整行重写：用 ASCII 单引号包裹，内容用「」
        content = '三层收入的关系：底座服务费回收固定成本；场景能力费回收效果价值（即溢价位）；计量不单独成为收入项。因此外部价格不可能只回收单位变动成本——这是「不能按用量收费」的根因。'
        lines[i] = 'r = note(ws, r, "' + content + '")'
        print(' -> rewritten')
io.open(p, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))