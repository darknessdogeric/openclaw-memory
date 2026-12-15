# -*- coding: utf-8 -*-
import io, sys, os, re, shutil, subprocess, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
BASE = 'D:/产业发展部/标准与模板'
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
MD2 = 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py'
F = '酒店改造项目方案标准模板_集团版V1.0_2026-12-15'

r = subprocess.run([PY, MD2, os.path.join(D, F+'.md'), os.path.join(D, F+'.docx')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()[:200])

# 路径指引归档（内容已浓缩进模板附录三）
ARC = BASE + '/_归档_路径指引初稿_已并入模板'
os.makedirs(ARC, exist_ok=True)
moved = []
for fn in ['存量酒店改造实施路径指引_v1.0_2026-12-15.md',
           '存量酒店改造实施路径指引_v1.0_2026-12-15.docx']:
    s = os.path.join(BASE, fn)
    if os.path.exists(s):
        shutil.move(s, os.path.join(ARC, fn)); moved.append(fn)
print('路径指引初稿已归档（移动非删除）:', len(moved), '件')

# 索引更新：移除路径指引节，改加新模板
IDX = os.path.join(D, '00_酒店改造标准模板_文件索引.md')
t = io.open(IDX, encoding='utf-8').read()
i = t.find('## 一点五、存量酒店改造实施路径指引')
if i >= 0:
    j = t.find('## 二、', i)
    if j > i:
        t = t[:i] + t[j:]
        print('索引已移除路径指引节')
NEW = """
## 一点五、酒店改造项目方案标准模板（集团版 V1.0 · 2026-12-15 新增）

| 文件 | 大小 | 性质 | 用途 | 状态 |
|---|---|---|---|---|
| 酒店改造项目方案标准模板_集团版V1.0_2026-12-15.md | 26.9 KB | 工作源 | 下属企业可直接填写的集团版方案模板 | 现行 |
| 酒店改造项目方案标准模板_集团版V1.0_2026-12-15.docx | 51.9 KB | 正式件 | 通用十章 ＋ 专项 S1–S8 ＋ 附录四份 | 现行 |

**★ 定位**：集团版方案模板（怎么改、做成什么样、值不值、怎么落地）——与立项报告模板（要不要做、请不请批）分工明确，两者共用同一套口径纪律与基准表。

**★ 三档深度**：A 快速版（合规或功能整改为主）｜B 标准版（单一路径＋品牌或分期）｜C 完整版（多路径、外部品牌或外部资金）。**深度宁浅勿深**，但存在两条以上实质路径、需外部品牌授权、需引入外部资金、资产规模大到需论证价值者，一律 C 档。

**★ 结构**：通用部分十章（结论与请示／现状与必要性／市场与价格带／定位与品牌／范围与技术标准／投资与资金／经营测算／路径比选／组织与实施／风险待决与附件）＋ 专项章节 S1–S8 ＋ 附录四份（三档深度对照、填报检查清单、两案提炼实施要点、数据新鲜度登记要求）。**通用部分不得增删改序；不适用项写明理由而非删除。**

**★ 核心机制**：① 每个数字必挂〔统一表 XX 表名〕，无表号的数字不得出现 ② 事实／预测／判断分列 ③ 已定版／未定版／待确认三类标注 ④ 反事实基准为全章地基，全部结论取增量口径 ⑤ 决策门每道可停，最大敞口封死第一期 ⑥ 填表用空白模板，不含任何项目数字

**★ 提炼依据**：国堰立项报告 v3.10（十章）｜总府改造方案 v32.0（十一章）｜总府可研报告 v31.0（十四章）——三件主件章节取并集，共性上提为通用章节、差异下沉为专项章节。

**★ 归档说明**：存量酒店改造实施路径指引初稿（其六段主干、九个易错点、五道决策门已浓缩进本模板附录三）已移入 _归档_路径指引初稿_已并入模板_；投建报告模板已移入 _归档_投建报告模板_投资部口径_（属投资部职责）。

"""
if '一点五、酒店改造项目方案标准模板' not in t:
    k = t.find('## 二、')
    t = t[:k] + NEW.lstrip('\n') + t[k:]
io.open(IDX, 'w', encoding='utf-8', newline='\n').write(t)
print('索引已更新，字符', len(t))

# 断言
print()
fail = []
t2 = io.open(os.path.join(D, F+'.md'), encoding='utf-8').read()
lines = t2.split('\n'); tbl = 0
for i, l in enumerate(lines):
    if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
        tbl += 1
z = zipfile.ZipFile(os.path.join(D, F+'.docx')); doc = z.read('word/document.xml').decode('utf-8')
print('  MD: 表=%d 字符=%d 字节=%d U+FFFD=%d' % (tbl, len(t2), len(t2.encode('utf-8')), t2.count(chr(0xFFFD))))
print('  DOCX: 表=%d 行=%d 段=%d zipOK=%s' % (doc.count('<w:tbl>'),
      len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
if tbl == 0 or t2.count(chr(0xFFFD)) > 0 or z.testzip() is not None: fail.append('结构')

CH = ['第一章','第二章','第三章','第四章','第五章','第六章','第七章','第八章','第九章','第十章',
      'S1','S2','S3','S4','S5','S6','S7','S8','A 快速版','B 标准版','C 完整版',
      '填报检查清单','数据新鲜度登记表','反事实基准','三段式','决策门','〔统一表']
m1 = [k for k in CH if k not in t2]
print('  关键结构 %d/%d' % (len(CH)-len(m1), len(CH)))
if m1: fail.append('结构要素'+str(m1))
# 不应含案例项目数字
CASE = ['220.9','1,589.4','2,600.7','22,934','33,690','19 个月','102 个品牌','157.6','1,659.3','941.4','39.73','IFLA']
m2 = [k for k in CASE if k in t2]
print('  案例数字未混入:', 'OK' if not m2 else '混入 '+','.join(m2))
if m2: fail.append('案例数字'+str(m2))
BAD = ['ERIC × B166ER','B166ER × ERIC','已经确定下来','包赢','必将']
h = [b for b in BAD if b in t2]
print('  禁止措辞:', 'OK' if not h else '命中 '+','.join(h))
if h: fail.append('禁止词')
print()
print('结果：%s' % ('★ 全部通过' if not fail else 'FAIL '+str(fail)))
