# -*- coding: utf-8 -*-
import io, sys, os, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/标准与模板/酒店改造方案标准模板'
IDX = os.path.join(D, '00_酒店改造标准模板_文件索引.md')
t = io.open(IDX, encoding='utf-8').read()
t = t.replace('| 存量酒店改造实施路径指引_v1.0_2026-12-15.md | 14.6 KB | 工作源 |',
              '| 存量酒店改造实施路径指引_v1.0_2026-12-15.md | 14.6 KB（7,243 字符） | 工作源 |')
t = t.replace('| 存量酒店改造实施路径指引_v1.0_2026-12-15.docx | 51.6 KB | 正式件 | 11 表 / 103 行 | 现行 |',
              '| 存量酒店改造实施路径指引_v1.0_2026-12-15.docx | 45.9 KB | 正式件 | 10 表 / 74 行 / 325 段 | 现行 |')
io.open(IDX, 'w', encoding='utf-8', newline='\n').write(t)
print('索引数字已校准')

mdp = 'D:/产业发展部/标准与模板/存量酒店改造实施路径指引_v1.0_2026-12-15.md'
t2 = io.open(mdp, encoding='utf-8').read()
lines = t2.split('\n'); tbl = 0
for i, l in enumerate(lines):
    if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
        tbl += 1
z = zipfile.ZipFile('D:/产业发展部/标准与模板/存量酒店改造实施路径指引_v1.0_2026-12-15.docx')
doc = z.read('word/document.xml').decode('utf-8')
fail = []
print()
print('=== 复跑断言 ===')
print('  MD: 表=%d 字符=%d 字节=%d U+FFFD=%d | DOCX: 表=%d 行=%d 段=%d zipOK=%s' % (
    tbl, len(t2), len(t2.encode('utf-8')), t2.count(chr(0xFFFD)), doc.count('<w:tbl>'),
    len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
if tbl == 0 or t2.count(chr(0xFFFD)) > 0 or z.testzip() is not None: fail.append('结构')
KEY = ['摸清底数','定清口径','比出路径','算准收益','锁住风险','可追溯的档案',
       '五道决策门','口径唯一源','反事实基准','三段式','岔路','十步','归档是移动不是删除','照着走']
miss = [k for k in KEY if k not in t2]
print('  关键内容:', 'OK %d/%d' % (len(KEY)-len(miss), len(KEY)) if not miss else '缺 '+','.join(miss))
if miss: fail.append('缺内容')
NUM = ['220.9','1,589.4','1,431.8','157.6','2,600.7','22,934','33,690','19 个月','102 个品牌','30 间','125 间','1,659.3','941.4','0.63']
nmiss = [k for k in NUM if k not in t2]
print('  两案关键数字:', 'OK %d/%d' % (len(NUM)-len(nmiss), len(NUM)) if not nmiss else '缺 '+','.join(nmiss))
if nmiss: fail.append('数字')
BAD = ['ERIC × B166ER','B166ER × ERIC','已经确定下来','包赢','必将']
h = [b for b in BAD if b in t2]
print('  禁止措辞:', 'OK' if not h else '命中 '+','.join(h))
if h: fail.append('禁止词')
# 归档目录确认
ARC = D + '/_归档_投建报告模板_投资部口径'
print('  投建报告模板归档:', len(os.listdir(ARC)), '件（移动非删除，原件保留）')
print()
print('结果：%s' % ('★ 全部通过' if not fail else 'FAIL '+str(fail)))
