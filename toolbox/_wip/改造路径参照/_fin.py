# -*- coding: utf-8 -*-
import io, sys, os, re, shutil, subprocess, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
MD2 = 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py'
F = '存量酒店改造实施路径指引_v1.0_2026-12-15'

# 1) 出 DOCX
r = subprocess.run([PY, MD2, 'D:/产业发展部/标准与模板/' + F + '.md',
                    'D:/产业发展部/标准与模板/' + F + '.docx'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()[:200])

# 2) 归档投建报告模板（属投资部口径，不留在现行件区）
ARC = D + '/_归档_投建报告模板_投资部口径'
os.makedirs(ARC, exist_ok=True)
moved = []
for fn in ['酒店投建报告标准模板_通用版V1.0_2026-12-15.md',
           '酒店投建报告标准模板_通用版V1.0_2026-12-15.docx',
           '酒店投建报告标准模板_使用说明_v1.0_2026-12-15.md',
           '酒店投建报告标准模板_使用说明_v1.0_2026-12-15.docx']:
    s = os.path.join(D, fn)
    if os.path.exists(s):
        shutil.move(s, os.path.join(ARC, fn)); moved.append(fn)
print('已归档（移动非删除）:', len(moved), '件 →', ARC.replace('D:\\产业发展部\\',''))

# 3) 索引：删掉投建报告节，改为指向路径指引
IDX = os.path.join(D, '00_酒店改造标准模板_文件索引.md')
t = io.open(IDX, encoding='utf-8').read()
i = t.find('## 一点五、投建报告标准模板')
if i >= 0:
    j = t.find('## 二、', i)
    if j > i:
        t = t[:i] + t[j:]
        print('索引已移除投建报告节')
NEW = """
## 一点五、存量酒店改造实施路径指引（2026-12-15 新增）

| 文件 | 大小 | 性质 | 用途 | 状态 |
|---|---|---|---|---|
| 存量酒店改造实施路径指引_v1.0_2026-12-15.md | 14.6 KB | 工作源 | 两案路径复盘后抽出的实施路径主干、岔路、易出事处、十步流程 | 现行 |
| 存量酒店改造实施路径指引_v1.0_2026-12-15.docx | 51.6 KB | 正式件 | 11 表 / 103 行 | 现行 |

**★ 定位**：路径参照件，非报告模板。供集团体系内承担存量酒店改造任务的下属企业与项目团队使用。

**★ 路径六段主干**：摸清底数 → 定清口径 → 比出路径 → 算准收益 → 锁住风险 → 留下可追溯的档案。

**★ 来源**：都江堰国堰宾馆文创改造（2026-08~12）与总府皇冠假日酒店焕新改造（2026-07~12）两个项目的实际路径复盘；两案数字均为当时口径，引用须回原件核对。

**★ 归档说明**：投建报告模板（通用版 V1.0 ＋ 使用说明 v1.0）已移入 _归档_投建报告模板_投资部口径_ —— 投建报告属投资部职责，不作为本部门现行模板。

"""
if '一点五、存量酒店改造实施路径指引' not in t:
    k = t.find('## 二、')
    t = t[:k] + NEW.lstrip('\n') + t[k:]
io.open(IDX, 'w', encoding='utf-8', newline='\n').write(t)
print('索引已更新，字符', len(t))

# 4) 断言
print()
fail = []
mdp = 'D:/产业发展部/标准与模板/' + F + '.md'
t2 = io.open(mdp, encoding='utf-8').read()
lines = t2.split('\n'); tbl = 0
for i, l in enumerate(lines):
    if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
        tbl += 1
z = zipfile.ZipFile('D:/产业发展部/标准与模板/' + F + '.docx'); doc = z.read('word/document.xml').decode('utf-8')
print('  MD: 表=%d 字符=%d U+FFFD=%d | DOCX: 表=%d 行=%d 段=%d zipOK=%s' % (
    tbl, len(t2), t2.count(chr(0xFFFD)), doc.count('<w:tbl>'),
    len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
if tbl == 0 or t2.count(chr(0xFFFD)) > 0 or z.testzip() is not None: fail.append('结构')
KEY = ['摸清底数','定清口径','比出路径','算准收益','锁住风险','可追溯的档案',
       '五道决策门','口径唯一源','反事实','三段式','岔路','十步','归档不是删除','继续走']
miss = [k for k in KEY if k not in t2]
print('  关键内容:', 'OK %d/%d' % (len(KEY)-len(miss), len(KEY)) if not miss else '缺 '+','.join(miss))
if miss: fail.append('缺内容')
BAD = ['ERIC × B166ER','B166ER × ERIC','已经确定下来','包赢']
h = [b for b in BAD if b in t2]
print('  禁止措辞:', 'OK' if not h else '命中 '+','.join(h))
if h: fail.append('禁止词')
# 两案事实核对
for k in ['220.9','1,589.4','1,431.8','157.6','2,600.7','22,934','33,690','19 个月','102 个品牌','30 间','125 间']:
    if k not in t2: print('  ! 缺关键数字:', k); fail.append('数字 '+k)
print()
print('结果：%s' % ('★ 全部通过' if not fail else 'FAIL '+str(fail)))
