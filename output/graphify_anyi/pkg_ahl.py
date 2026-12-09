import io, os, sys, json, glob, time, shutil, subprocess
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = r'D:\B166ER-openclaw\workspace'
W = os.path.join(ROOT, 'output', 'graphify_anyi', 'ahl')
GD = os.path.join(ROOT, 'AHL项目', '_图谱')
ENV = dict(os.environ); ENV['PYTHONIOENCODING'] = 'utf-8'
sp = os.path.join(W, 'ahl_graph_stats.json')
DEADLINE = time.time() + 1500
while time.time() < DEADLINE and not os.path.exists(sp):
    n = len(glob.glob(os.path.join(W, 'graphs', '*', 'graph.json')))
    print('[%s] 分图 %d/7' % (time.strftime('%H:%M:%S'), n), flush=True)
    time.sleep(45)
if not os.path.exists(sp):
    print('图谱未完成')
    raise SystemExit(0)
s = json.load(open(sp, encoding='utf-8'))
print('stats:', json.dumps(s, ensure_ascii=False))
os.makedirs(GD, exist_ok=True)
src_map = [(os.path.join(W, 'merged', 'graphify-out', 'graph.json'), 'ahl_graph.json'),
            (os.path.join(W, 'merged', 'graph.html'), 'ahl_graph.html'),
            (sp, 'ahl_graph_stats.json')]
for src, dst in src_map:
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(GD, dst))
        print('   复制', dst, '%.1f MB' % (os.path.getsize(os.path.join(GD, dst)) / 1048576.0))
idx = open(os.path.join(ROOT, 'output', 'graphify_anyi', '_ahl_graph_index.md'), encoding='utf-8').read()
idx = idx.replace('> 规模：见 ahl_graph_stats.json（节点 / 关系 / 社区）',
                  '> 规模：**%d 节点 / %d 关系 / %d 社区** ｜ 语料：代码 %d 文件 ＋ 文本 %d 文件 ｜ 分图 %d' % (s.get('nodes',0), s.get('links',0), s.get('communities',0), s.get('code_files',0), s.get('text_files',0), s.get('graphs',0)))
open(os.path.join(GD, '00_AHL图谱_索引.md'), 'w', encoding='utf-8', newline='\n').write(idx)
print('索引已写')
SC = os.path.join(ROOT, 'toolbox', 'selfcheck.py')
sc = open(SC, encoding='utf-8').read()
if 'def c82()' not in sc:
    blk = []
    blk.append('')
    blk.append('# ---------------- C82 AHL 知识图谱在位且新鲜（2026-12-10） ----------------')
    blk.append('@check("C82", "AHL 知识图谱在位、规模达标且不过期（30 天）",')
    blk.append('       "Eric 2026-12-10：把 AHL 的概念与源代码建成可随时调阅的图；图谱必须可被抽查，且不悄悄过期")')
    blk.append('def c82():')
    blk.append('    g = os.path.join(ROOT, "AHL项目", "_图谱", "ahl_graph.json")')
    blk.append('    sp = os.path.join(ROOT, "AHL项目", "_图谱", "ahl_graph_stats.json")')
    blk.append('    if not os.path.exists(g):')
    blk.append('        return False, "AHL 图谱缺失：AHL项目/_图谱/ahl_graph.json（跑 build_ahl_graph.py 重建）", []')
    blk.append('    if not os.path.exists(sp):')
    blk.append('        return False, "AHL 图谱统计缺失：ahl_graph_stats.json", []')
    blk.append('    try:')
    blk.append('        s = json.load(open(sp, encoding="utf-8"))')
    blk.append('    except Exception as e:')
    blk.append('        return False, "图谱统计不可读 %s" % str(e)[:40], []')
    blk.append('    age = (time.time() - os.path.getmtime(g)) / 86400.0')
    blk.append('    n = int(s.get("nodes", 0))')
    blk.append('    if age > 30:')
    blk.append('        return False, "AHL 图谱已过期 %.0f 天（上限 30），需重建" % age, []')
    blk.append('    if n < 500:')
    blk.append('        return False, "AHL 图谱规模异常：节点 %d（下限 500）" % n, []')
    blk.append('    return True, "AHL 图谱在位：%d 节点 / %d 关系 / %d 社区 ｜ 距今 %.1f 天" % (n, s.get("links",0), s.get("communities",0), age), []')
    sc = sc.rstrip() + chr(10).join(blk) + chr(10)
    open(SC, 'w', encoding='utf-8', newline='\n').write(sc)
    print('selfcheck 已加 C82')
print('PACKAGE_DONE')