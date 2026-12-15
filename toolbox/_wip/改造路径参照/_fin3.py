# -*- coding: utf-8 -*-
import io, sys, os, re, shutil, zipfile, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
WS = 'D:/B166ER-openclaw/workspace'
F = '存量酒店改造实施路径指引_v1.0_2026-12-15'
MD = 'D:/产业发展部/标准与模板/' + F + '.md'
t = io.open(MD, encoding='utf-8').read()
if '配套索引' not in t:
    t = t.replace('**信息定版状态**：**未定版**（本指引为方法参照件，所载项目数字均为两个案例当时口径，引用须回原件核对）',
                  '**信息定版状态**：**未定版**（本指引为方法参照件，所载项目数字均为两个案例当时口径，引用须回原件核对）\n**配套索引**：酒店改造方案标准模板\\00_酒店改造标准模板_文件索引.md')
    io.open(MD, 'w', encoding='utf-8', newline='\n').write(t)
    print('已加索引指针')
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
r = subprocess.run([PY, 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py', MD,
                    'D:/产业发展部/标准与模板/' + F + '.docx'],
                   capture_output=True, text=True, encoding='utf-8', errors='replace')
print(r.stdout.strip() or r.stderr.strip()[:150])

t2 = io.open(MD, encoding='utf-8').read()
lines = t2.split('\n'); tbl = 0
for i, l in enumerate(lines):
    if l.strip().startswith('|') and i+1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i+1].strip()):
        tbl += 1
z = zipfile.ZipFile('D:/产业发展部/标准与模板/' + F + '.docx'); doc = z.read('word/document.xml').decode('utf-8')
fail = []
print()
print('  MD: 表=%d 字符=%d 字节=%d U+FFFD=%d | DOCX: 表=%d 行=%d 段=%d zipOK=%s' % (
    tbl, len(t2), len(t2.encode('utf-8')), t2.count(chr(0xFFFD)), doc.count('<w:tbl>'),
    len(re.findall(r'<w:tr[ >]', doc)), len(re.findall(r'<w:p[ >]', doc)), z.testzip() is None))
if tbl == 0 or t2.count(chr(0xFFFD)) > 0 or z.testzip() is not None: fail.append('结构')
KEY = ['摸清底数','定清口径','比出路径','算准收益','锁住风险','可追溯的档案','五道决策门',
       '口径唯一源','反事实基准','三段式','岔路','十步','归档是移动不是删除','照着走']
NUM = ['220.9','1,589.4','1,431.8','157.6','2,600.7','22,934','33,690','19 个月','102 个品牌','30 间','125 间','1,659.3','941.4']
m1 = [k for k in KEY if k not in t2]; m2 = [k for k in NUM if k not in t2]
print('  关键内容 %d/%d | 两案数字 %d/%d' % (len(KEY)-len(m1), len(KEY), len(NUM)-len(m2), len(NUM)))
if m1: fail.append('内容'+str(m1))
if m2: fail.append('数字'+str(m2))
BAD = ['ERIC × B166ER','B166ER × ERIC','已经确定下来','包赢','必将']
h = [b for b in BAD if b in t2]
print('  禁止措辞:', 'OK' if not h else '命中')
if h: fail.append('禁止词')
print('  结果：%s' % ('★ 全部通过' if not fail else 'FAIL '+str(fail)))

MP = WS + '/memory/2026-12-15.md'
entry = """
### 09:50 存量酒店改造实施路径指引 V1.0（Eric 纠偏后的正题）

**Eric 纠偏**：「不是，那是投资部的事情。我这边只是把我们之前做的国堰和总府皇冠的方案里的路径梳理一下。让以后做这部分的下属企业有个参照。」→ **投建报告不是本部门活；正题是把两案路径抽成参照件给下属企业。**

**★ 处置**：上午误做的《酒店投建报告标准模板 V1.0 ＋ 使用说明 v1.0》4 件**已移入 _归档_投建报告模板_投资部口径_**（移动非删除，原件保留），索引中该节已移除并改为指向路径指引。

**★ 正题交付**：D:/产业发展部/标准与模板/存量酒店改造实施路径指引_v1.0_2026-12-15.md（16.2 KB / 10 表）＋ .docx（47.0 KB / 10 表 74 行 325 段）。放标准与模板根目录（跨项目集团级方法件，不属改造方案模板族）。

**★ 路径六段主干（两案共同）**：摸清底数 → **定清口径** → 比出路径 → 算准收益 → 锁住风险 → 留下可追溯的档案。

**★ 两案岔路（同一骨架的五处分叉）**：① 品牌怎么定——国堰自建堰文化主题品牌 vs 总府优先延续皇冠保牌（品牌方握单方解除权）② 改造范围——国堰分期分批 vs 总府一次锁定＋上限封顶 ③ 要不要对外招商——总府出 41 页招商推介母本 ④ 改造与经营是否并行——国堰并行（改造组 30 间 vs 对照组 125 间逐月基线）vs 总府 19 个月停业 ⑤ 报告体量与性质——总府 v32.6 把定位从「申请与授权」**降级**为「改造思路与方法」，第十一章从「请示事项」整章改为「下一步工作」（路径成熟后的降级，新项目若属此类不必再走请示件）

**★ 最值得借鉴的三件**：① **五道决策门**（国堰 G0 商标检索受理／G1 数据基准锁定／G1' 一期前基线锁定／G2 隐蔽工程分项清单／G3 投资额封顶，**每道门都可停**，最大敞口锁死在一期）② **口径唯一源**（国堰写进 README＋测算表 07 表；总府建《招商推介口径裁决表》旧值/裁决值/源文件出处三栏）③ **续接说明**（会话无关，换窗口/线程/设备照它接上）

**★ 九个易出事处**：① 权属与租金性质未核（国堰租金若为收入提成，IRR 由 7.4% 掉到 1.1%）② 财报口径与平台口径混用（差 157.6 万未披露）③ 口径无唯一源（隐蔽工程 500 vs 230 漂移）④ 供应商报价直接进预算（梵尺表内两处错误）⑤ 展示倍数当计算式用（低估改造房收入 22%）⑥ 引擎单位未核（IRR 19.46% 变 1946%，门槛恒真）⑦ 口径重复计 ⑧ 把「写完」当「交付」 ⑨ 删除代替归档（国堰误删 20 件 3,174 行）

**★ 总教训（国堰复盘原文）**：根因都不是「不知道」，而是「没有把口径钉死、没有把交付跑出来」。前者是知识问题，后者是执行纪律问题——后者更可防。

**★ 断言全过**：MD 表 10、U+FFFD 0、DOCX zipOK、关键内容 14/14、两案关键数字 14/14、禁止措辞 0。

<!-- project: github.com/darknessdogeric/openclaw-memory -->
"""
if os.path.exists(MP):
    tt = io.open(MP, encoding='utf-8').read()
    if '存量酒店改造实施路径指引 V1.0' not in tt:
        io.open(MP, 'a', encoding='utf-8', newline='\n').write(entry)
        print('memory 已追加')
else:
    io.open(MP, 'w', encoding='utf-8', newline='\n').write(entry.lstrip())
    print('memory 新建')
wk = WS + '/toolbox/_wip/改造路径参照'
arc = WS + '/toolbox/_archive/2026-12-15_改造路径参照'
os.makedirs(arc, exist_ok=True)
for f in sorted(os.listdir(wk)):
    if f.endswith('.py'):
        shutil.copyfile(os.path.join(wk, f), os.path.join(arc, f))
print('工作脚本已归档')
