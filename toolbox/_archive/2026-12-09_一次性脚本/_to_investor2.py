# -*- coding: utf-8 -*-
import io, re
w = 'D:/B166ER-openclaw/workspace/toolbox/'
new_main = io.open(w + '_card_main.txt', encoding='utf-8').read()
new_small = io.open(w + '_card_small.txt', encoding='utf-8').read()

t = io.open(w + '_ymz_ig5.html', encoding='utf-8').read()
i = t.find('对安逸的行动建议')
assert i > 0, 'anchor1 missing'
s = t.rfind("  <div class='card wide'>", 0, i)
e = t.find("\n  </div>", i)
assert s > 0 and e > i
e = e + len("\n  </div>")
t = t[:s] + new_main + t[e:]
t = t.replace('、安逸内部资料。BP 中未定版信息按未定版处理。', '。BP 中未定版信息按未定版处理。')
io.open(w + '_ymz_ig6.html', 'w', encoding='utf-8', newline='\n').write(t)
print('main ok', len(t), '| 安逸 in main:', '安逸' in t)

c = io.open(w + '_ymz_card.html', encoding='utf-8').read()
a = c.find("<div class='act'>")
assert a > 0, 'act anchor missing'
depth = 0
b = a
for k in range(a, len(c)):
    if c[k:k+2] == "<d" and c[k:k+6] == "<div>":
        depth += 1
    elif c[k:k+7] == "</div>":
        depth -= 1
        if depth == 0:
            b = k + 7
            break
assert b > a, 'act end not found'
c = c[:a] + new_small + c[b:]
c = c.replace('、安逸内部资料。BP 未定版信息按未定版处理。', '。BP 未定版信息按未定版处理。')
io.open(w + '_ymz_card2.html', 'w', encoding='utf-8', newline='\n').write(c)
print('card ok', len(c), '| 安逸 in card:', '安逸' in c)