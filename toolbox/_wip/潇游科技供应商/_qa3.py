# -*- coding: utf-8 -*-
import io, sys, os, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/供应商/潇游科技'
A = '潇游科技_供应商档案与能力评估_v1.0_2026-12-14'
B = '潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14'
C = '00_潇游科技_文件索引'
BT = chr(96)
fail = []
print('=== 断言 1：MD 表格 / 标题 / 编码 ===')
for f in [A, B, C]:
    p = os.path.join(D, f + '.md')
    t = io.open(p, encoding='utf-8').read()
    lines = t.split('\n')
    tbl = 0
    for i, l in enumerate(lines):
        if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            tbl += 1
    heads = len([l for l in lines if l.startswith('#')])
    esc = t.count(chr(92) + BT)
    print('  %-44s 表格=%2d 标题=%2d 字符=%5d U+FFFD=%d 反斜杠反引号=%d' % (f[:42], tbl, heads, len(t), t.count(chr(0xFFFD)), esc))
    if tbl == 0: fail.append(f + ' 无表格')
    if t.count(chr(0xFFFD)) > 0: fail.append(f + ' 含 U+FFFD')
    if esc > 0: fail.append(f + ' 含转义残留')
    if len(t) < 2000: fail.append(f + ' 内容过短')

print()
print('=== 断言 2：DOCX 结构 ===')
for f in [A, B]:
    p = os.path.join(D, f + '.docx')
    z = zipfile.ZipFile(p); doc = z.read('word/document.xml').decode('utf-8')
    n_tbl = doc.count('<w:tbl>'); n_tr = len(re.findall(r'<w:tr[ >]', doc))
    n_tc = len(re.findall(r'<w:tc>', doc)); n_p = len(re.findall(r'<w:p[ >]', doc))
    ok = z.testzip() is None
    print('  %-44s 表格=%d 表行=%d 单元格=%d 段落=%d zipOK=%s' % (f[:42], n_tbl, n_tr, n_tc, n_p, ok))
    if n_tbl == 0 or not ok: fail.append(f + ' DOCX 结构异常')

print()
print('=== 断言 3：关键内容存在性 ===')
checks = [
 (A, ['91510100MA62QRA33F','杨茜','赛肯思','839806','可观宇宙','SecondNature','IFLA','2017-02-24','9075421','数据新鲜度登记表','未定版','东安湖','三鱼萌狮','锦江数智产业港','全国宣传干部学院','中央文化和旅游管理干部学院']),
 (B, ['边界','路径','前置条件','待 Eric 裁决','未定版','未与对方确认','国堰','熊猫专列','华龙','新中体','三岔湖天府山庄','古尔沟','雅安茶山','拒绝一次性支付策划服务费','体旅融合','三鱼萌狮']),
 (C, ['硬结论','版本陷阱','未定版','未复制进本文件夹','赛肯思','新中体','场景落点候选池','知识库落点']),
]
for f, kws in checks:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    miss = [k for k in kws if k not in t]
    print('  %-44s %s' % (f[:42], ('OK %d/%d 命中' % (len(kws)-len(miss), len(kws))) if not miss else '缺: '+','.join(miss)))
    if miss: fail.append(f + ' 缺内容')

print()
print('=== 断言 4：错字与禁止措辞 ===')
BAD = ['ERIC ' + chr(0xD7) + ' B166ER','B166ER ' + chr(0xD7) + ' ERIC','已经确定下来','包赢','肯定能','必将','潇游科技供应商','潇游科技宣传册']
for f in [A, B, C]:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    hits = [b for b in BAD if b in t]
    print('  %-44s %s' % (f[:42], 'OK' if not hits else '命中: '+','.join(hits)))
    if hits: fail.append(f + ' 命中禁止词')

print()
print('=== 断言 5：来源件未改动 ===')
import hashlib
src = 'D:/产业发展部/供应商/潇游科技宣传册.pdf'
h = hashlib.md5(open(src,'rb').read()).hexdigest()
same = (h == 'dc6f2e4ad54de2a147916bd167690513')
print('  原件 MD5=%s 与初始一致=%s' % (h, same))
if not same: fail.append('原件被改动')

print()
print('=== 断言 6：KB 落点 ===')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
for rel in ['02_项目/酒店场景营造供应商/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md',
            '02_项目/体旅融合/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md',
            '02_项目/体旅融合/2026-08-07-新中体体旅融合洽谈.md',
            '02_项目/酒店智能网关项目/06_智能网关类候选供应商实力排序_2026-11-24.md']:
    p = os.path.join(KB, rel.replace('/', os.sep))
    ok = os.path.exists(p)
    print('  %-70s %s' % (rel[:68], 'OK' if ok else '缺失'))
    if not ok: fail.append('KB 缺失 ' + rel)
# 交叉引用内容
t1 = io.open(os.path.join(KB,'02_项目','体旅融合','2026-08-07-新中体体旅融合洽谈.md'), encoding='utf-8').read()
t2 = io.open(os.path.join(KB,'02_项目','酒店智能网关项目','06_智能网关类候选供应商实力排序_2026-11-24.md'), encoding='utf-8').read()
print('  新中体文件含交叉引用:', '场景营造层的供应商补位' in t1)
print('  智能网关清单含边界附节:', '场景营造类' in t2)
if '场景营造层的供应商补位' not in t1: fail.append('新中体交叉引用缺失')
if '场景营造类' not in t2: fail.append('网关边界附节缺失')

print()
print('='*50)
print('断言结果：%s' % ('全部通过' if not fail else 'FAIL %d 项' % len(fail)))
for x in fail: print('  -', x)
