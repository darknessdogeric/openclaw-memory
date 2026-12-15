# -*- coding: utf-8 -*-
import io, sys, os, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
A = '酒店投建报告标准模板_通用版V1.0_2026-12-15'
B = '酒店投建报告标准模板_使用说明_v1.0_2026-12-15'
BT = chr(96)
fail = []
print('=== 断言 1：MD 结构与编码 ===')
for f in [A, B]:
    t = io.open(os.path.join(D, f + '.md'), encoding='utf-8').read()
    lines = t.split('\n'); tbl = 0
    for i, l in enumerate(lines):
        if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            tbl += 1
    heads = len([l for l in lines if l.startswith('#')])
    print('  %-46s 表格=%2d 标题=%2d 字符=%5d U+FFFD=%d' % (f[:44], tbl, heads, len(t), t.count(chr(0xFFFD))))
    if tbl == 0: fail.append(f+' 无表格')
    if t.count(chr(0xFFFD)) > 0: fail.append(f+' U+FFFD')
    if len(t) < 3000: fail.append(f+' 过短')
print()
print('=== 断言 2：DOCX 结构 ===')
for f in [A, B]:
    p = os.path.join(D, f + '.docx')
    z = zipfile.ZipFile(p); doc = z.read('word/document.xml').decode('utf-8')
    print('  %-46s 表格=%d 表行=%d 段落=%d zipOK=%s' % (f[:44], doc.count('<w:tbl>'),
          len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
    if doc.count('<w:tbl>') == 0 or z.testzip() is not None: fail.append(f+' DOCX 异常')
print()
print('=== 断言 3：引用位覆盖（模板必须挂到 V3.1 的表）===')
t = io.open(os.path.join(D, A + '.md'), encoding='utf-8').read()
SHEETS = ['基准_01_双轴定义与定位规则','基准_02_全域对标总表','基准_03_成本向主表','基准_04_行业基准数据源',
 '基准_05_改造投入强度对照','基准_06_市场细分代码','基准_07_取值规则与口径纪律',
 '00_参数','01_定级校验','02_现状基线','03_改造范围','04_投资估算','05_资金来源','06_市场细分',
 '07_收入结构','08_人工成本','09_成本结构','10_损益表','11_价格体系','12_现金流','13_敏感性',
 '14_关键指标速览','15_双维分级归位','16_双参照系核对','17_客源结构判断','18_价格带与依据','19_造价三段式',
 '22_渠道成本结构','23_能耗与碳','24_情景与爬坡','25_估值与退出','20_基准对标校验','21_使用说明']
miss = []
for s in SHEETS:
    short = s.split('_')[-1] if s.startswith('基准') else s
    if short not in t and s not in t:
        miss.append(s)
print('  V3.1 表 33 张中被引用:', len(SHEETS)-len(miss), '/ 33')
print('  未被引用:', miss if miss else '无')
if miss: fail.append('有 %d 张表未被引用' % len(miss))
print()
print('=== 断言 4：关键内容存在性 ===')
checks = [
 (A, ['投建结论与总览','投建依据与边界','投资执行','建设实施','建成资产与移交','投产筹备','投后评价',
      '风险、待决事项与附件','投建执行对照表','变更管理台账','资产移交清单','数据新鲜度登记表',
      '未获定版','未定版','引用位对照表','不可逾越的底线','〔统一表']),
 (B, ['立项报告','投建报告','引用位机制','编制铁律','编制流程','33 表','使用说明']),
]
for f, kws in checks:
    tt = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    m = [k for k in kws if k not in tt]
    print('  %-46s %s' % (f[:44], ('OK %d/%d' % (len(kws)-len(m), len(kws))) if not m else '缺: '+','.join(m)))
    if m: fail.append(f+' 缺内容')
print()
print('=== 断言 5：禁止措辞 ===')
BAD = ['ERIC × B166ER','B166ER × ERIC','已经确定下来','包赢','必将','绝对可靠']
for f in [A, B]:
    tt = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    h = [b for b in BAD if b in tt]
    print('  %-46s %s' % (f[:44], 'OK' if not h else '命中: '+','.join(h)))
    if h: fail.append(f+' 禁止词')
print()
print('='*50)
print('断言结果：%s' % ('★ 全部通过' if not fail else 'FAIL %d 项' % len(fail)))
for x in fail: print('  -', x)
