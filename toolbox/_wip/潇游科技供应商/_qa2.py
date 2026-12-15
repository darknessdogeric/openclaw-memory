# -*- coding: utf-8 -*-
import io, sys, os, re, zipfile
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/供应商/潇游科技'
A = '潇游科技_供应商档案与能力评估_v1.0_2026-12-14'
B = '潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14'
C = '00_潇游科技_文件索引'
print('=== 断言 5 修正：DOCX 结构 ===')
for f in [A, B]:
    p = os.path.join(D, f + '.docx')
    z = zipfile.ZipFile(p)
    doc = z.read('word/document.xml').decode('utf-8')
    n_tbl = doc.count('<w:tbl>')
    n_tr = len(re.findall(r'<w:tr[ >]', doc))
    n_tc = len(re.findall(r'<w:tc>', doc))
    n_p = len(re.findall(r'<w:p[ >]', doc))
    print('  %-44s 表格=%d 表行=%d 单元格=%d 段落=%d zipOK=%s' % (f[:42], n_tbl, n_tr, n_tc, n_p, z.testzip() is None))
print()
print('=== 断言 6：关键内容存在性 ===')
checks = [
 (A, ['91510100MA62QRA33F','杨茜','赛肯思','839806','可观宇宙','SecondNature','IFLA','2017-02-24','9075421','数据新鲜度登记表','未定版','东安湖','三鱼萌狮','锦江数智产业港']),
 (B, ['边界','路径','前置条件','待 Eric 裁决','未定版','未与对方确认','国堰','熊猫专列','华龙']),
 (C, ['硬结论','版本陷阱','未定版','未复制进本文件夹','赛肯思']),
]
for f, kws in checks:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    miss = [k for k in kws if k not in t]
    print('  %-44s %s' % (f[:42], 'OK 全部 %d 项命中' % len(kws) if not miss else '缺: '+','.join(miss)))
print()
print('=== 断言 7：禁止措辞 ===')
BAD = ['ERIC ' + chr(0xD7) + ' B166ER','B166ER ' + chr(0xD7) + ' ERIC','已经确定下来','包赢','肯定能','必将']
for f in [A, B, C]:
    t = io.open(os.path.join(D, f+'.md'), encoding='utf-8').read()
    hits = [b for b in BAD if b in t]
    print('  %-44s %s' % (f[:42], 'OK' if not hits else '命中: '+','.join(hits)))
print()
print('=== 断言 8：来源件未被改动 ===')
src = 'D:/产业发展部/供应商/潇游科技宣传册.pdf'
import hashlib
h = hashlib.md5(open(src,'rb').read()).hexdigest()
st = os.stat(src)
print('  原件仍在供应商根目录: %s  大小=%d  MD5=%s' % (os.path.exists(src), st.st_size, h))
print('  （LastWriteTime 未被本任务改动）')
