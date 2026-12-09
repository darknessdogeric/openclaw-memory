import io, os, sys, re, json, collections
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
AHL = r'D:\B166ER-openclaw\workspace\AHL项目'
OUT = os.path.join(AHL, '_图谱')
os.makedirs(OUT, exist_ok=True)
PAT = re.compile(r'\bAHL-([A-Z]{1,3})-([A-Za-z0-9]{1,4})\b')
SKILL = re.compile(r'\b(SKILL[-\s]?([A-Za-z0-9_\-]*\d[A-Za-z0-9_\-]*))\b')
AGENT = re.compile(r'(\d+\s*大\s*AGENT|AGENT\s*集群|客诉管家|收益管理矩阵|私域运营矩阵|OTA运营矩阵|CRM会员矩阵|预订管家|入住管家|退房管家|反馈管家)')
doc_ids = {}; docs = []
for b, ds, fs in os.walk(AHL):
    if '_图谱' in b: continue
    for f in fs:
        e = os.path.splitext(f)[1].lower()
        if e not in ('.md', '.txt', '.py', '.json', '.html', '.csv', '.puml'): continue
        p = os.path.join(b, f)
        try: t = open(p, encoding='utf-8', errors='replace').read()
        except Exception: continue
        rel = os.path.relpath(p, AHL); docs.append(rel)
        ids = set('AHL-%s-%s' % (g[0], g[1]) for g in PAT.findall(t))
        for g in SKILL.findall(t): ids.add(g[0].strip())
        ids |= set(AGENT.findall(t))
        ids = set(x.strip() for x in ids if x and len(str(x).strip()) >= 3 and not str(x).strip().isdigit())
        if ids: doc_ids[rel] = sorted(ids)
full = collections.Counter()
for rel, ids in doc_ids.items():
    for i in ids: full[i] += 1
doms = collections.Counter()
for i in full:
    m = PAT.match(i)
    if m: doms[m.group(1)] += 1
rows = []
for rel, ids in sorted(doc_ids.items(), key=lambda x: -len(x[1]))[:120]: rows.append({'doc': rel, 'concepts': ids})
json.dump({'built_at': '2026-12-10', 'docs': len(docs), 'docs_with_concepts': len(doc_ids),
           'concepts': [[k, v] for k, v in full.most_common()], 'domains': dict(doms),
           'doc_concepts': rows},
          open(os.path.join(OUT, 'ahl_concept_inventory.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
DOM = {'C': 'C 端产品（预订/入住/客诉/退房/反馈管家、场景服务）', 'B': 'B 端产品（核心运营）',
       'BO': 'B 端运营矩阵（私域/OTA 运营）', 'BR': 'B 端收益管理矩阵', 'BM': 'B 端营销获客矩阵',
       'CS': 'C 端场景化服务', 'CC': 'C 端内容发现', 'D': '数据底座（向量/标签/实时流）',
       'M': '匹配引擎', 'V': '向量数据服务', 'P': '预测分析', 'S': 'SKILL 平台', 'A': 'AGENT 编排',
       'BD': '业务数据', 'CB': 'C 端业务', 'CL': 'C 端内容', 'I': '基础设施', 'T': '工具/技术'}
L = ['# AHL 概念体系 · 产品标识清单（确定性盘点）', '',
     '> 生成日期：2026-12-10 ｜ 方法：全语料正则抽取（产品码 AHL-域-编号、SKILL 编号、AGENT 集群名），不依赖 LLM 判定',
     '> 语料：AHL项目 全量 %d 文档 ｜ 含概念文档 %d ｜ 唯一概念标识 %d' % (len(docs), len(doc_ids), len(full)),
     '', '## 一、按产品域', '', '| 域 | 标识数 | 含义 |', '|---|---|---|']
for d, n in doms.most_common(18): L.append('| %s | %d | %s |' % (d, n, DOM.get(d, '—')))
L += ['', '## 二、出现最多的概念标识 TOP 40', '', '| 概念 | 覆盖文档数 |', '|---|---|']
for k, v in full.most_common(40): L.append('| %s | %d |' % (k.replace('|', '／'), v))
L += ['', '## 三、共现最高的文档（概念密集处）', '', '| 文档 | 概念数 |', '|---|---|']
for r in rows[:25]: L.append('| %s | %d |' % (r['doc'][-88:].replace('|', '／'), len(r['concepts'])))
L += ['', '## 四、用法', '',
      '- 机器可读版：同目录 ahl_concept_inventory.json（含 docs→concepts 映射与共现）',
      '- 图谱查询：见同目录 00_AHL图谱_索引.md',
      '- 维护：语料变更后重跑 output/graphify_anyi/build_ahl_graph.py 与 output/graphify_anyi/ahl_product_ids.py', '']
open(os.path.join(OUT, 'AHL_产品概念清单_v1.0.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
print('docs=%d with_concepts=%d concepts=%d' % (len(docs), len(doc_ids), len(full)))
print('domains=%s' % dict(doms.most_common(18)))
print('TOP15=%s' % [(k, v) for k, v in full.most_common(15)])