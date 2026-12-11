import io, os, sys, json, collections
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = r'D:\B166ER-openclaw\workspace\skills\source-matrix-infographic\scripts'
sys.path.insert(0, HERE)
import make_source_matrix as MSM
ROOT = MSM.ROOT
OUT = os.path.join(ROOT, 'output', 'info_source_matrix_v2')
os.makedirs(OUT, exist_ok=True)
PAGES = MSM.PAGES
TPL = os.path.join(MSM.DATA, 'tpl_v2.html')
CSS = os.path.join(MSM.DATA, 'tpl_v2.css')
SCAN = os.path.join(ROOT, 'output', 'source_scan_v2', 'scan_result.json')
TSV = os.path.join(ROOT, 'skills', 'source-matrix-scanner', 'data', 'sources.tsv')
REG_N = 0
REG_CLS = set()
if os.path.exists(TSV):
    for ln in open(TSV, encoding='utf-8'):
        ln = ln.strip()
        if not ln or ln.startswith('#') or ln.startswith('---'):
            continue
        parts = ln.split('|')
        if len(parts) < 6:
            continue
        REG_N += 1
        REG_CLS.add(parts[1])
rows = []
if os.path.exists(SCAN):
    rows = json.load(open(SCAN, encoding='utf-8')).get('rows', [])
def stat():
    if not rows:
        return {'n': 92, 'cls': 16, 'direct': 73, 'g2': 0, 'y2': 0, 'o2': 0, 'r2': 0}
    c = collections.Counter(r['tier'] for r in rows)
    return {'n': len(rows), 'cls': len(set(r['cls'] for r in rows)),
            'direct': sum(1 for r in rows if r.get('direct_ok')),
            'g2': c.get('G2', 0), 'y2': c.get('Y2', 0), 'o2': c.get('O2', 0), 'r2': c.get('R2', 0)}
S = stat()
def build(key):
    W, H = PAGES[key]
    tpl = open(TPL, encoding='utf-8').read()
    kpis = []
    kpis.append(f'<div class="kpi"><div class="n">{REG_N}<small> 源</small></div><div class="t">登记在册 · 覆盖 {len(REG_CLS)} 类</div><div class="s">较 v1.0 的 79 源新增 {REG_N - 79} 源</div></div>')
    kpis.append(f'<div class="kpi"><div class="n">{len(REG_CLS)}<small> 类</small></div><div class="t">原 13 类 ＋ 新增 N/O/P</div><div class="s">补上「看项目」这一维</div></div>')
    kpis.append(f'<div class="kpi"><div class="n">5<small> 层</small></div><div class="t">取数成本分层 T0–T4</div><div class="s">与机构分类正交并行</div></div>')
    kpis.append(f'<div class="kpi"><div class="n">0<small> 付费API</small></div><div class="t">直连 ＋ 三家免费检索</div><div class="s">Tavily 402 / JINA 401 已绕开</div></div>')
    old_b = '一次人工排查 → 一张静态表。<br>取得率只有一个数字：<b>31 / 79</b>。<br>「取得」把官方原文与媒体转述混在一起。<br>发现新源靠人记得去翻。'
    new_b = '<b>自动巡检器</b>：注册表驱动，可定期重跑。<br>每源留存 URL 与正文片段（可机读）。<br>取得率一拆为<b>可得率</b>与<b>直得率</b>。<br>新增源写进注册表即可纳入下一轮。'
    sec1_extra = ''
    sec1_extra = ("<div class='card o' style='margin-top:10px'><div class='h' style='font-size:12px;font-weight:800;color:#B08A46;letter-spacing:.06em;margin-bottom:6px'>开工第一件事：两个付费通道全断了</div>"
                    "<div class='b' style='font-size:14px;line-height:1.6;color:#3A352C'>"
                    "Tavily Search API 返回 <b style='color:#A82A26'>402 Payment Required</b>（账号因未结余额被停用）｜JINA Reader 返回 <b style='color:#A82A26'>401 Unauthorized</b>（key 失效）｜"
                    "而 so.com / duckduckgo / 直连全部可用。<br>"
                    "<b style='color:#A82A26'>结论</b>：巡检链路重构为「直连优先 ＋ 三家免费检索兜底」，不再依赖任何付费 API —— 这反而消除了「配额耗尽即全盘失效」的单点风险。"
                    "</div></div>")
    th = '<th>层</th><th>定义</th><th>取数动作</th><th>可否直接作结论</th>'
    rowsdef = [
        ('T0', '直连即得', '1 次 GET', '可（单源须标注）', 'g'),
        ('T1', '站内翻页', '首页 → 栏目 → 报告', '可', 'g'),
        ('T2', '检索定位', '检索式 → 定位 → 抓取', '可，但须回原文核', 'o'),
        ('T3', '付费 / 需订阅', '只能拿到摘要与转引', '<b>不可</b>（仅可引转引）', 'o'),
        ('T4', '打不动', '多路尝试后放弃', '不可', ''),
    ]
    tb = []
    for t, dd, act, ok, cl in rowsdef:
        cls = (' class="%s"' % cl) if cl else ''
        tb.append(f'<tr><td class="t">{t}</td><td>{dd}</td><td class="mut">{act}</td><td{cls}>{ok}</td></tr>')
    sec3 = []
    sec3.append('<b>原 13 类全是「看行业」的</b> —— 协会、研究、OTA、统计、媒体、证券、上市集团、审计银行、资本市场、资产、金融。')
    sec3.append('<b>但酒店投资决策要的一手数据是「看项目」的</b>：改造造价、工期、招标范围、中标价 —— 只在公共资源交易平台的招标公告里。')
    sec3.append('老分类里没有它的位置，<b>所以永远没有人去取</b>。这不是取数能力问题，是<b>分类框架本身的缺口</b>。')
    th2 = '<th>类</th><th>新增源</th><th>本轮实证</th>'
    tb2 = []
    tb2.append('<tr><td class="t">N</td><td>招采与造价<br><span class="mut">公共资源交易平台</span></td><td>北京万商花园改造：<b>8,000 万元</b>／281 间／217 日历天 → 推导 <b>约 28.5 万元每间</b>；鉴湖智能化 <b>19 项子系统</b>清单</td></tr>')
    tb2.append('<tr><td class="t">O</td><td>人力与供应链<br><span class="mut">招聘薪资平台数据</span></td><td>迈点《2026 酒店薪酬图谱》：全岗位年薪 ＋ <b>城市／等级／业态</b>三系数 ＋ 基本工资与绩效占比</td></tr>')
    tb2.append('<tr><td class="t">P</td><td>政策与地方<br><span class="mut">省市文旅与标准</span></td><td>四川省文旅厅国庆市场情况：<b>4,602.96 万人次</b>／旅游总花费 <b>340.87 亿元</b>／<b>成都酒店预订热度全国第一</b></td></tr>')
    foot_l = '来源：信源矩阵 v2.0（2026-12-12 全量巡检）· 方法论《取数成本分层 v1.0》<br>数据均为公开信源实测，未取原文者一律不引数值。'
    foot_r = '<b>ERIC &amp; B166ER</b><br>2026-12-12'
    rep = {
        '@@TITLE@@': '信源矩阵 v2.0',
        '@@KICKER@@': '方法论升级 · 全量巡检',
        '@@KICKERR@@': '2026-12-12 ｜ 92 源 · 16 类',
        '@@H1@@': '信源矩阵从<span class="b">「一张表」</span><br>变成<span class="b">「一台机器」</span>',
        '@@LEDE@@': '真正被换掉的是<b>轴</b>：不再问「这是哪类机构」，而问「<b>要拿到它的一手数据，得走几步</b>」。这一步换轴，顺带补上了分类法里从未有过的<b>项目级信源</b>。',
        '@@KPIS@@': ''.join(kpis),
        '@@SEC1NOTE@@': '人工排查 → 自动巡检',
        '@@OLDB@@': old_b,
        '@@NEWB@@': new_b,
        '@@SEC1EXTRA@@': sec1_extra,
        '@@SEC2NOTE@@': '与机构分类正交并行',
        '@@SEC2LEDE@@': '13 类回答不了取数时最常问的三个问题：能不能拿到一手？得走几步？拿到能不能当结论用？<b>机构类型答不了这三个</b> —— 一个协会的报告和一个咨询公司的报告，在「能不能直接引用」上可能完全一样。',
        '@@TH@@': th,
        '@@TBODY@@': ''.join(tb),
        '@@SEC2NOTE2@@': '★ 换轴后的直接结果：<b>「取得 39%」被拆成可得率与直得率</b> —— 原口径把媒体转述与官方原文混在一起，系统性高估了取数质量；同时定位到「唯一路径」，例如逐月 RevPAR 全球只有 STR 付费（T3）＋ 券商月度转载（T2）两条，<b>这是结构性事实，不是没找</b>。',
        '@@SEC3LI@@': ''.join('<li>' + x + '</li>' for x in sec3),
        '@@SEC3NOTE@@': '本轮已新增 N／O／P 三类，并把该缺口写进矩阵 v2.0 正本。',
        '@@TH2@@': th2,
        '@@TBODY2@@': ''.join(tb2),
        '@@SEC4NOTE@@': '★ 这三条都取到了<b>一手原文</b>，不是摘要。附带收获：巡检自动抓出了「单一来源不可信」的实证 —— 成都 2025 年游客量同时存在 <b>2.9 亿／3.22 亿／3.2 亿</b> 三个数（分别是第三方报告引的早期预计数、官方预计数、官方实际完成数），<b>必须回原文才能定案</b>。',
        '@@FOOTL@@': foot_l,
        '@@FOOTR@@': foot_r,
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    css = open(CSS, encoding='utf-8').read()
    tpl = tpl.replace('@@CSS@@', css)
    fit = "<div class='fit' data-h='%d'>" % H
    tpl = tpl.replace('@@FIT@@', fit)
    tpl = tpl.replace('@@JS@@', MSM.FITJS)
    tpl = tpl.replace("<div class='page'>", "<div class='page %s'>" % ('p9' if key == '9x16' else 'p3'))
    return tpl
if __name__ == '__main__':
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    res = {}
    for key in ['9x16', '3x4']:
        if only and key != only:
            continue
        W, H = PAGES[key]
        hp = os.path.join(OUT, 'srcmatrix_v2_%s.html' % key)
        pp = os.path.join(OUT, 'srcmatrix_v2_%s.png' % key)
        open(hp, 'w', encoding='utf-8', newline='\n').write(build(key))
        res[key] = MSM.qa(hp, W, H, pp, key)
        print(f'  HTML {os.path.getsize(hp)} B | PNG {os.path.getsize(pp)} B')
    print('汇总:', res)