import io, os, sys, json, subprocess, argparse, datetime
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = r'D:\B166ER-openclaw\workspace'
AHL = os.path.join(ROOT, 'AHL项目')
GRAPH_DIR = os.path.join(AHL, '_图谱')
GRAPH = os.path.join(GRAPH_DIR, 'ahl_graph.json')
STATS = os.path.join(GRAPH_DIR, 'ahl_graph_stats.json')
INV = os.path.join(GRAPH_DIR, 'ahl_concept_inventory.json')
EXE = r'C:\Users\ericz\.local\bin\graphify.exe'
ENV = dict(os.environ); ENV['PYTHONIOENCODING'] = 'utf-8'
def graph_path():
    if os.path.exists(GRAPH): return GRAPH
    alt = os.path.join(ROOT, 'output', 'graphify_anyi', 'ahl', 'merged', 'graphify-out', 'graph.json')
    return alt if os.path.exists(alt) else None
def q(*args, **kw):
    r = subprocess.run(args, capture_output=True, timeout=kw.get('t', 900), env=ENV)
    return (r.stdout + r.stderr).decode('utf-8', 'replace'), r.returncode
def cmd_stats():
    if not os.path.exists(STATS):
        print('图谱统计尚未生成：', STATS); return
    s = json.load(open(STATS, encoding='utf-8'))
    g = graph_path()
    age = '未知'
    if g:
        mt = datetime.datetime.fromtimestamp(os.path.getmtime(g))
        age = '%d 天前' % (datetime.datetime.now() - mt).days
    print('=== AHL 知识图谱 ===')
    print('  节点 %d ｜ 关系 %d ｜ 社区 %d' % (s.get('nodes', 0), s.get('links', 0), s.get('communities', 0)))
    print('  语料：代码 %d 文件 ＋ 文本 %d 文件 ｜ 分图 %d' % (s.get('code_files', 0), s.get('text_files', 0), s.get('graphs', 0)))
    print('  建成于 %s ｜ 图文件 %s ｜ 距今 %s' % (s.get('built_at', '?'), (g or '缺失'), age))
def cmd_query(qstr, depth=2, budget=1200, seed=None):
    g = graph_path()
    if not g:
        print('图谱缺失，请先跑 output/graphify_anyi/build_ahl_graph.py'); return
    args = [EXE, 'query', qstr, '--graph', g, '--depth', str(depth), '--budget', str(budget)]
    if seed: args += ['--seed', seed]
    o, rc = q(*args)
    print(o)
def cmd_god(top=20):
    g = graph_path()
    if not g:
        print('图谱缺失'); return
    o, rc = q(EXE, 'god-nodes', '--top', str(top), '--graph', g)
    print(o)
def cmd_path(a, b):
    g = graph_path()
    if not g:
        print('图谱缺失'); return
    o, rc = q(EXE, 'path', a, b, '--graph', g)
    print(o)
def cmd_explain(x):
    g = graph_path()
    if not g:
        print('图谱缺失'); return
    o, rc = q(EXE, 'explain', x, '--graph', g)
    print(o)
def cmd_concepts(top=30):
    if not os.path.exists(INV):
        print('概念清单缺失'); return
    d = json.load(open(INV, encoding='utf-8'))
    print('文档 %d ｜ 含概念文档 %d ｜ 唯一概念 %d' % (d['docs'], d['docs_with_concepts'], len(d['concepts'])))
    for k, v in d['concepts'][:top]:
        print('  %-36s %3d 篇' % (k[:34], v))
def cmd_find(kw):
    hits = []
    for b, ds, fs in os.walk(AHL):
        if '_图谱' in b: continue
        for f in fs:
            if kw.lower() in f.lower():
                hits.append(os.path.join(b, f))
    print('命中 %d 个' % len(hits))
    for h in hits[:40]: print('  ' + os.path.relpath(h, AHL))
if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['stats', 'query', 'god', 'path', 'explain', 'concepts', 'find'])
    ap.add_argument('args', nargs='*')
    ap.add_argument('--depth', type=int, default=2)
    ap.add_argument('--budget', type=int, default=1200)
    ap.add_argument('--seed', default=None)
    ap.add_argument('--top', type=int, default=20)
    a = ap.parse_args()
    if a.cmd == 'stats': cmd_stats()
    elif a.cmd == 'query': cmd_query(' '.join(a.args), a.depth, a.budget, a.seed)
    elif a.cmd == 'god': cmd_god(a.top)
    elif a.cmd == 'path': cmd_path(a.args[0], a.args[1])
    elif a.cmd == 'explain': cmd_explain(' '.join(a.args))
    elif a.cmd == 'concepts': cmd_concepts(a.top)
    elif a.cmd == 'find': cmd_find(' '.join(a.args))