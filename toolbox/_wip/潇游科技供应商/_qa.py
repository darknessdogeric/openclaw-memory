# -*- coding: utf-8 -*-
import io, sys, os, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/供应商/潇游科技'
FILES = ['潇游科技_供应商档案与能力评估_v1.0_2026-12-14',
         '潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14',
         '00_潇游科技_文件索引']
print('=== 断言 1-4：MD 表格/段落/编码 ===')
for f in FILES:
    p = os.path.join(D, f + '.md')
    t = io.open(p, encoding='utf-8').read()
    lines = t.split('\n')
    tbl = 0
    for i, l in enumerate(lines):
        if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            tbl += 1
    heads = len([l for l in lines if l.startswith('#')])
    print('  %-46s 表格=%2d 标题=%2d 字符=%5d U+FFFD=%d' % (f[:44], tbl, heads, len(t), t.count(chr(0xFFFD))))

print()
print('=== 断言 5：DOCX 结构 ===')
import zipfile
for f in FILES[:2]:
    p = os.path.join(D, f + '.docx')
    if not os.path.exists(p):
        print('  缺失', p); continue
    z = zipfile.ZipFile(p)
    names = z.namelist()
    doc = z.read('word/document.xml').decode('utf-8')
    n_tbl = doc.count('<w:tbl>')
    n_p = doc.count('<w:p ')+doc.count('<w:p>')
    n_tr = doc.count('<w:tr ')
    print('  %-46s 大小=%d 表格=%d 表行=%d 段落=%d zipOK=%s' % (f[:44], os.path.getsize(p), n_tbl, n_tr, n_p, z.testzip() is None))

print()
print('=== 断言 6：关键内容存在性 ===')
checks = [
 ('潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md', ['91510100MA62QRA33F','杨茜','赛肯思','839806','可观宇宙','SecondNature','IFLA','2017-02-24','9075421','数据新鲜度登记表','未定版']),
 ('潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14.md', ['边界','路径','前置条件','待 Eric 裁决','未定版','未与对方确认']),
 ('00_潇游科技_文件索引.md', ['硬结论','版本陷阱','未定版','未复制进本文件夹']),
]
for f, kws in checks:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    miss = [k for k in kws if k not in t]
    print('  %-46s %s' % (f[:44], 'OK 全部命中' if not miss else '缺: '+','.join(miss)))

print()
print('=== 断言 7：禁止出现的旧标 / 危险措辞 ===')
BAD = ['ERIC ' + chr(0xD7) + ' B166ER','B166ER ' + chr(0xD7) + ' ERIC','已经确定下来','包赢']
for f in FILES:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    hits = [b for b in BAD if b in t]
    print('  %-46s %s' % (f[:44], 'OK' if not hits else '命中: '+','.join(hits)))
