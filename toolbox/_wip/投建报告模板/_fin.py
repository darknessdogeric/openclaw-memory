# -*- coding: utf-8 -*-
import io, sys, os, re, subprocess, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
MD2 = 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py'
A = '酒店投建报告标准模板_通用版V1.0_2026-12-15'
B = '酒店投建报告标准模板_使用说明_v1.0_2026-12-15'
for f in [A, B]:
    r = subprocess.run([PY, MD2, os.path.join(D, f+'.md'), os.path.join(D, f+'.docx')],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r.stdout.strip() or r.stderr.strip()[:150])

IDX = os.path.join(D, '00_酒店改造标准模板_文件索引.md')
t = io.open(IDX, encoding='utf-8').read()
print()
print('索引原字符', len(t))
NEW = """
## 一点五、投建报告标准模板（2026-12-15 新增）

| 文件 | 大小 | 性质 | 用途 | 状态 |
|---|---|---|---|---|
| 酒店投建报告标准模板_通用版V1.0_2026-12-15.md | 11.4 KB | 工作源 | 投建报告正文模板（八篇＋引用位对照表） | 现行 |
| 酒店投建报告标准模板_通用版V1.0_2026-12-15.docx | 51.4 KB | 正式件 | 32 表 / 183 行 / 998 段 | 现行 |
| 酒店投建报告标准模板_使用说明_v1.0_2026-12-15.md | 5.0 KB | 工作源 | 模板用法、引用位机制、编制流程 | 现行 |
| 酒店投建报告标准模板_使用说明_v1.0_2026-12-15.docx | 42.7 KB | 正式件 | 5 表 / 82 行 / 308 段 | 现行 |

**★ 与既有立项报告模板的分工**：立项报告＝决策前（要不要做）；投建报告＝批复后至投产（实际怎么建、花多少、建成什么样、能不能开）。两者共用同一套口径纪律与基准表，**投资与收益数字必须同源于统一测算表**。

**★ 核心设计——引用位机制**：报告不独立产生数字，每处数字标注〔统一表 XX 表名〕，读者可逐条回表核对。V3.1 全部 33 表均已在模板中建立引用位（00_参数 与 21_使用说明 落在编制流程，14_关键指标速览 挂第一篇 1.3）。

**★ 投建报告八篇**：① 投建结论与总览（投建执行对照表 ＝ 批复值 vs 实际值）② 投建依据与边界（批复链、前置许可、权属）③ 投资执行（三段式造价、变更台账、资金到位）④ 建设实施（工程量、招采、进度与停业影响）⑤ 建成资产与移交（验收、移交清单、档案）⑥ 投产筹备（品牌产品、客源价格、成本编制、渠道系统）⑦ 投后评价（目标达成度、基准对标复核、差异归因与重算触发、新鲜度登记、资产退出）⑧ 风险、待决与附件。

"""
if '一点五、投建报告标准模板' not in t:
    i = t.find('## 二、统一表 V3.0 的结构')
    if i < 0:
        i = t.find('## 二、')
    t = t[:i] + NEW.lstrip('\n') + t[i:]
    io.open(IDX, 'w', encoding='utf-8', newline='\n').write(t)
    print('索引已插入投建报告节，新字符', len(t))
else:
    print('索引已有该节')

print()
fail = []
print('=== 复跑断言 ===')
for f in [A, B]:
    tt = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    lines = tt.split('\n'); tbl = 0
    for i, l in enumerate(lines):
        if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
            tbl += 1
    z = zipfile.ZipFile(os.path.join(D, f+'.docx')); doc = z.read('word/document.xml').decode('utf-8')
    print('  %-46s MD表=%2d 字符=%5d U+FFFD=%d | DOCX表=%d 行=%d 段=%d zipOK=%s' % (
        f[:44], tbl, len(tt), tt.count(chr(0xFFFD)), doc.count('<w:tbl>'),
        len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
    if tbl == 0 or tt.count(chr(0xFFFD)) > 0 or z.testzip() is not None: fail.append(f)

tA = io.open(os.path.join(D, A+'.md'), encoding='utf-8').read()
tB = io.open(os.path.join(D, B+'.md'), encoding='utf-8').read()
SH = ['基准_01','基准_02','基准_03','基准_04','基准_05','基准_06','基准_07',
 '00_参数','01_定级校验','02_现状基线','03_改造范围','04_投资估算','05_资金来源','06_市场细分',
 '07_收入结构','08_人工成本','09_成本结构','10_损益表','11_价格体系','12_现金流','13_敏感性',
 '14_关键指标速览','15_双维分级归位','16_双参照系核对','17_客源结构判断','18_价格带与依据','19_造价三段式',
 '22_渠道成本结构','23_能耗与碳','24_情景与爬坡','25_估值与退出','20_基准对标校验','21_使用说明']
miss = [s for s in SH if s not in tA and s not in tB]
print('  V3.1 表引用覆盖: %d/33  未引用: %s' % (33-len(miss), miss if miss else '无'))
if miss: fail.append('表引用')
for k in ['投建执行对照表','变更管理台账','数据新鲜度登记表','引用位对照表','投后评价']:
    if k not in tA: fail.append('缺 '+k)
print()
print('结果：%s' % ('★ 全部通过' if not fail else 'FAIL '+str(fail)))
