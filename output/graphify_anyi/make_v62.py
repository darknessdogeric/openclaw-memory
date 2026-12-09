import io, os, sys, subprocess, json, glob
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
ROOT = r'D:\B166ER-openclaw\workspace'
D = os.path.join(ROOT, 'AHL项目', 'raw', 'sources', '张实项目总控', '05-AHL-去中心化旅行平台', '02-商业融资', '商业计划书最新版本')
SRC = os.path.join(D, 'AHL-LLM商业计划书_v6.1_优化稿.md')
DST = os.path.join(D, 'AHL-LLM商业计划书_v6.2_优化稿.md')
CH = open(os.path.join(ROOT, 'output', 'graphify_anyi', '_v62_chapters.md'), encoding='utf-8').read()
t = open(SRC, encoding='utf-8').read()
t = t.replace('# AHL-LLM 商业计划书 v6.1（优化稿）', '# AHL-LLM 商业计划书 v6.2（审计后优化稿）')
t = t.replace('> 版本：v6.1 ｜ 日期：2026-12-09', '> 版本：v6.2 ｜ 日期：2026-12-10')
old1 = '| 现有技术资产 | PP&SOP 知识库 100 万+知识实体、500 万+关系边，覆盖 8 大品牌 SOP；准确率 >98%、覆盖率 >90% |'
new1 = '| 现有技术资产 | PP&SOP 知识库已建成并持续扩充（覆盖 8 大品牌 SOP）；实体数／关系边／准确率以随附的技术资产包实测导出为准（见第五章） |'
if old1 in t: t = t.replace(old1, new1, 1)
else: print('未匹配 技术资产行')
old2 = '| 推理成本 | DeepSeek V3 API 成本约为 GPT-4o 的 1/20；vLLM+FP8 量化吞吐提升 3 倍 |'
new2 = '| 推理成本 | 以 DeepSeek 系基座为主，API 单价约为 GPT-4o 的 1/20；自部署走 vLLM＋FP8，实测吞吐与单位调用成本随资产包披露 |'
if old2 in t: t = t.replace(old2, new2, 1)
else: print('未匹配 推理成本行')
anchor = '## 九、团队与组织'
if anchor in t:
    t = t.replace(anchor, CH + anchor, 1)
else:
    t = t.rstrip() + chr(10) + CH
t = t.replace('## 十、融资计划', '## 十一、融资计划')
t = t.replace('## 十一、合规、数据与风险', '## 十二、合规、数据与风险')
t = t.replace('## 十二、附录：测算说明与口径', '## 十三、附录：测算说明与口径')
open(DST, 'w', encoding='utf-8', newline=chr(10)).write(t)
print('v6.2 md: %d 字符' % len(t))
ENV = dict(os.environ); ENV['PYTHONIOENCODING'] = 'utf-8'
def sh(a, t=900):
    r = subprocess.run(a, capture_output=True, timeout=t, env=ENV, cwd=ROOT)
    return (r.stdout + r.stderr).decode('utf-8', 'replace').strip(), r.returncode
DOCX = os.path.join(D, 'AHL-LLM商业计划书_v6.2_优化稿.docx')
o, rc = sh([sys.executable, os.path.join(ROOT, 'skills', 'docx-md-bridge', 'scripts', 'md_to_docx.py'), DST, DOCX])
print('md_to_docx rc=%d %s' % (rc, o[-40:]))
o2, _ = sh([sys.executable, os.path.join(ROOT, 'skills', 'docx-page-count', 'scripts', 'docx_pages.py'), '--pages-only', DOCX])
print(o2[:700])
W = os.path.join(ROOT, 'output', 'graphify_anyi', 'ahl')
sp = os.path.join(W, 'ahl_graph_stats.json')
print('graph stats 存在:', os.path.exists(sp))
for d in sorted(glob.glob(os.path.join(W, 'graphs', '*'))):
    g = os.path.join(d, 'graph.json')
    if os.path.exists(g):
        j = json.load(open(g, encoding='utf-8'))
        print('  %-6s 节点 %5d 边 %5d' % (os.path.basename(d), len(j.get('nodes', [])), len(j.get('links', []))))