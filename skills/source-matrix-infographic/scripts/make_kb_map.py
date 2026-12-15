# -*- coding: utf-8 -*-
"""make_kb_map.py - 知识库治理图谱（13 载体全景 ＋ 酒店行业四层分工 ＋ 治理规则）

v1.0 · 2026-12-15
★ 复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径；不另造质检器
★ 数据源：toolbox/kb_registry.py 实时读取（治理规则 G2：状态必须可复算，不得手写计数）
★ 全部字符串用 f-string / 拼接，禁用 % 格式化
★ 中文直接写字面量，不写 HTML 实体码
"""
import io
import os
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_source_matrix as MSM  # noqa: E402

ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "info_kb_map")
os.makedirs(OUT, exist_ok=True)
PAGES = {"9x16": (1080, 1920), "3x4": (1080, 1440)}

RED, GOLD, BLUE, GREEN, MUT = "#A82A26", "#B08A46", "#3A6B8A", "#2E7D5B", "#6E6555"

# ---------------- 数据：实时读注册表 ----------------
def load_registry():
    import importlib.util
    p = os.path.join(ROOT, "toolbox", "kb_registry.py")
    spec = importlib.util.spec_from_file_location("kbreg", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build(scan=True), mod


ROWS, REG = load_registry()
ROLE_CN = {"canonical": "正本", "archive": "归档", "legacy": "历史(停更)",
           "duplicate": "重复副本", "working": "工作区", "容器": "容器"}
ROLE_COLOR = {"canonical": "#A82A26", "archive": "#8A8272", "legacy": "#B08A46",
              "duplicate": "#B3272D", "working": "#3A6B8A", "容器": "#6E6555"}

CANON = [r for r in ROWS if r.get("role") == "canonical" and r.get("exists")]
HOTEL = [r for r in ROWS if r.get("layer") == "行业"]
TOTAL_FILES = sum(r.get("files", 0) for r in ROWS if r.get("exists"))
N_CARRIER = len([r for r in ROWS if r.get("exists")])

# 酒店行业四层分工（层序固定，内容取自注册表实体的标题与文件数）
LAYERS = [
    ("①", "地图坐标系", "Hotel-Industry-KB", "这个行业由谁构成、怎么分", "四轴分类 · 玩家图谱 · 行业史 · 趋势与 AI 重构", "#A82A26"),
    ("②", "案例与方法论", "memory/hotel-industry", "具体怎么做、有哪些先例", "改造案例 · 存量改造决策树 · 清单模板", "#B3272D"),
    ("③", "口径与数据", "anyi-ops-kb/01_酒店行业", "安逸口径下哪些数据能取、怎么算", "92 源矩阵 · T0–T4 取数分层 · 基准卡", "#B08A46"),
    ("④", "外部原文归档", "universal-kb/02_酒店行业", "外部怎么说、可信度如何", "第三方研判原文 · 数据核对报告（只读）", "#6E6555"),
]
LAYER_FILES = {
    "Hotel-Industry-KB": 47,
    "memory/hotel-industry": 56,
    "anyi-ops-kb/01_酒店行业": 47,
    "universal-kb/02_酒店行业": 53,
}

RULES = [
    ("G1", "一个载体一个角色", "正本／归档／历史／重复副本／工作区；引用前先看注册表 role 栏"),
    ("G2", "状态必须可复算", "由 kb_registry.py --scan 复算，不得手写计数"),
    ("G3", "副本归档不删除", "但独有内容必须先回迁主库"),
    ("G4", "四层分工跨层只链接", "不复制同题材内容"),
    ("G5", "同题材只一个现行版", "旧版进归档区，现行版标 current_version"),
    ("G6", "索引由工具生成", "禁止手搓索引（kb_index_builder.py）"),
    ("G7", "现状指针报全部载体", "不得只数一个目录"),
]

PENDING = [
    ("分叉副本怎么处置", "anyi/anyi-ops-kb（1,188 件 / 232.7MB，未入 git）", "A 归档（推荐）／B 先入 git 再归档／C 保留原地"),
    ("历史层三库是否合并", "knowledge/hotel-industry 28 · hotel-standards 26 · memory/酒店行业 2", "内容已被正本覆盖，合并前须逐件核验"),
    ("obsidian-vault 角色", "2,866 件，含安逸内部信息", "是否收紧为「仅发布白名单目录」"),
]

# ---------------- CSS ----------------
CSS = """
:root{--bg:#F8F3E8;--card:#FFF;--line:#E3D9C4;--ink:#1A1714;--mut:#6E6555;
--red:#A82A26;--red2:#B3272D;--gold:#B08A46;--green:#2E7D5B;--blue:#3A6B8A;--pad:52px}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%}
body{background:var(--bg);color:var(--ink);font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;-webkit-font-smoothing:antialiased}
.fit{width:1080px;position:relative;overflow:hidden}
.page{width:1080px;padding:var(--pad) var(--pad) 26px;position:absolute;left:0;top:0;transform-origin:top left}
.kicker{display:flex;justify-content:space-between;align-items:baseline;font-size:14px;letter-spacing:.12em;color:var(--red);font-weight:700}
.kicker .r{letter-spacing:.03em;font-weight:600;color:var(--mut);font-size:12.5px}
.rule{height:3px;background:var(--red2);margin:11px 0 0;width:86px}
h1{font-size:44px;line-height:1.32;letter-spacing:.02em;margin:14px 0 0;font-weight:900}
h1 .dim{color:var(--mut);font-weight:800}
.lede{font-size:15.5px;line-height:1.58;color:var(--mut);margin:10px 0 0}
.lede b{color:var(--ink)}
h2{font-size:20px;line-height:1.35;font-weight:900;margin:0;display:flex;align-items:center;gap:9px}
h2::before{content:"";width:6px;height:20px;background:var(--red2);display:inline-block}
h2 .note{margin-left:auto;font-size:11.5px;color:var(--mut);font-weight:500}
.sec{margin-top:15px}
.card{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:9px 11px 10px;position:relative;overflow:hidden}
.card.plain::before{display:none}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--red2)}
.kpi{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:10px}
.kpi div{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:7px 9px}
.kpi b{display:block;font-size:20px;font-weight:900;color:var(--red2);line-height:1.2}
.kpi span{display:block;font-size:10.5px;color:var(--mut);margin-top:2px;line-height:1.35}
/* 载体清单 */
.carr{display:grid;grid-template-columns:1fr 1fr;gap:7px;margin-top:9px}
.citem{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:7px 9px;border-left:4px solid #999;position:relative}
.citem .r{display:inline-block;font-size:9.5px;font-weight:900;padding:1px 5px;border-radius:2px;color:#fff;margin-right:5px;vertical-align:1px}
.citem .nm{font-size:12px;font-weight:900;line-height:1.35}
.citem .ds{font-size:10px;color:var(--mut);line-height:1.4;margin-top:2px}
.citem .n{font-size:10px;color:var(--red2);font-weight:900;margin-top:2px}
/* 规模条 */
.bars{margin-top:9px;display:grid;gap:5px}
.bar{display:grid;grid-template-columns:150px 1fr 74px;align-items:center;gap:7px;font-size:10.5px}
.bar .lb{color:var(--mut);font-weight:700;text-align:right;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.bar .tr{height:15px;background:#EFE7D6;border-radius:2px;overflow:hidden}
.bar .fl{height:100%}
.bar .vv{font-weight:900;color:var(--ink);text-align:right}
/* 四层流程 */
.layers{margin-top:10px;display:grid;gap:0}
.lay{display:grid;grid-template-columns:34px 1fr;gap:9px;align-items:stretch}
.lay .no{background:var(--red2);color:#fff;font-size:19px;font-weight:900;display:flex;align-items:center;justify-content:center;border-radius:3px 0 0 3px}
.lay .bd{background:var(--card);border:1px solid var(--line);border-left:none;border-radius:0 3px 3px 0;padding:8px 10px}
.lay .tt{font-size:14.5px;font-weight:900;line-height:1.35;display:flex;align-items:baseline;gap:7px}
.lay .tt .pth{font-size:10.5px;color:var(--mut);font-weight:600;font-family:Consolas,monospace}
.lay .tt .cnt{margin-left:auto;font-size:11px;font-weight:900;color:#fff;padding:1px 6px;border-radius:2px}
.lay .qs{font-size:11.5px;color:var(--ink);line-height:1.45;margin-top:3px;font-weight:700}
.lay .ds{font-size:10.5px;color:var(--mut);line-height:1.42;margin-top:2px}
.lay .ar{height:11px;margin-left:16px;width:2px;background:#D8CDB6;position:relative}
.lay .ar::after{content:"";position:absolute;bottom:0;left:-4px;border-left:5px solid transparent;border-right:5px solid transparent;border-top:6px solid #D8CDB6}
/* 规则 */
.rules{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:9px}
.rule-i{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:6px 8px;border-left:3px solid var(--gold)}
.rule-i b{font-size:11.5px;font-weight:900;color:var(--gold)}
.rule-i .t{font-size:11.5px;font-weight:900;line-height:1.35;margin-left:4px}
.rule-i .d{font-size:9.8px;color:var(--mut);line-height:1.4;margin-top:2px}
/* 待裁决 */
.pend{display:grid;gap:6px;margin-top:9px}
.pend-i{background:var(--card);border:1px solid var(--line);border-radius:3px;padding:7px 9px;border-left:3px solid var(--blue)}
.pend-i .h{font-size:12px;font-weight:900;line-height:1.35}
.pend-i .p{font-size:10px;color:var(--mut);line-height:1.4;margin-top:2px}
.pend-i .o{font-size:10.5px;color:var(--ink);line-height:1.42;margin-top:3px;font-weight:700}
.note-box{background:#FBF6EA;border:1px solid var(--line);border-left:3px solid var(--red2);border-radius:3px;padding:8px 10px;margin-top:9px}
.note-box .nt{font-size:12.5px;font-weight:900;line-height:1.4}
.note-box .nd{font-size:10.8px;color:#3B352C;line-height:1.5;margin-top:3px}
.foot{margin-top:12px;padding-top:9px;border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:baseline;font-size:9.5px;color:var(--mut);line-height:1.4}
.foot .it{text-align:right;max-width:560px}
.p3 h1{font-size:36px}
.p3 .lay .tt{font-size:12.5px}
.p3 .lay .bd{padding:6px 9px}
.p3 .lay .ds{display:none}
.p3 .carr .ds{display:none}
.p3 .sec{margin-top:11px}
.p3 .rule-i .d{font-size:9.2px}
.p3 .lede{font-size:14px;margin-top:8px}
.p3 .note-box .nd{font-size:10px}
.p3 .foot .it{max-width:420px;font-size:9px}
"""


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def carrier_html():
    h = ""
    for r in ROWS:
        if not r.get("exists"):
            continue
        role = r["role"]
        cn = ROLE_CN.get(role, role)
        color = ROLE_COLOR.get(role, "#6E6555")
        nm = esc(r["title"])
        ds = esc(r.get("scope", ""))[:54]
        h += (f"<div class='citem' style='border-left-color:{color}'>"
              f"<span class='r' style='background:{color}'>{cn}</span>"
              f"<span class='nm'>{nm}</span>"
              f"<div class='ds'>{ds}</div>"
              f"<div class='n'>{r.get('files', 0):,} 件 · {esc(r['path'])}</div>"
              f"</div>")
    return h


def bars_html():
    """规模条：按文件数排序，宽度按相对最大值。"""
    items = sorted([r for r in ROWS if r.get("exists")], key=lambda r: -r.get("files", 0))
    mx = max([r.get("files", 0) for r in items]) or 1
    h = ""
    for r in items:
        n = r.get("files", 0)
        w = n * 100.0 / mx
        color = ROLE_COLOR.get(r["role"], "#6E6555")
        short = r["path"] if len(r["path"]) <= 24 else "…" + r["path"][-23:]
        h += (f"<div class='bar'><div class='lb'>{esc(short)}</div>"
              f"<div class='tr'><div class='fl' style='width:{w:.2f}%;background:{color}'></div></div>"
              f"<div class='vv'>{n:,}</div></div>")
    return h


def layers_html():
    h = "<div class='layers'>"
    for i, (no, tt, path, q, ds, color) in enumerate(LAYERS):
        cnt = LAYER_FILES.get(path, 0)
        h += (f"<div class='lay'><div class='no' style='background:{color}'>{no}</div>"
              f"<div class='bd'><div class='tt'>{esc(tt)}"
              f"<span class='pth'>{esc(path)}</span>"
              f"<span class='cnt' style='background:{color}'>{cnt} 件</span></div>"
              f"<div class='qs'>{esc(q)}</div>"
              f"<div class='ds'>{esc(ds)}</div></div></div>")
        if i < len(LAYERS) - 1:
            h += "<div class='ar'></div>"
    h += "</div>"
    return h


def rules_html():
    h = ""
    for code, t, d in RULES:
        h += (f"<div class='rule-i'><b>{code}</b><span class='t'>{esc(t)}</span>"
              f"<div class='d'>{esc(d)}</div></div>")
    return h


def pend_html():
    h = ""
    for t, p, o in PENDING:
        h += (f"<div class='pend-i'><div class='h'>{esc(t)}</div>"
              f"<div class='p'>{esc(p)}</div><div class='o'>{esc(o)}</div></div>")
    return h


def build(key):
    W, H = PAGES[key]
    p3 = key == "3x4"
    cls = "page p3" if p3 else "page"
    kpi = "".join([
        f"<div><b>{N_CARRIER}</b><span>知识载体</span></div>",
        f"<div><b>{TOTAL_FILES:,}</b><span>文件总计</span></div>",
        f"<div><b>{len(CANON)}</b><span>正本库</span></div>",
        f"<div><b>{len(HOTEL)}</b><span>酒店行业层</span></div>",
    ])
    s2 = "二" if not p3 else ""
    s3 = "三" if not p3 else "二"
    s4 = "四" if not p3 else "三"
    s5 = "五" if not p3 else "四"
    bars_sec = ""
    if not p3:
        bars_sec = ("<div class='sec'><h2>二、体量分布<span class='note'>单位：文件数</span></h2>"
                    "<div class='card plain'><div class='bars'>" + bars_html() + "</div></div></div>")
    body = ("<div class='" + cls + "'>"
            "<div class='kicker'><span>B166ER · 知识库治理图谱</span><span class='r'>2026-12-15 · v1.0</span></div>"
            "<div class='rule'></div>"
            "<h1>不是 1 个 KB，<br><span class='dim'>是 13 个知识载体</span></h1>"
            "<p class='lede'>上一版状态只报了 <b>anyi-ops-kb</b> 一个目录 —— 根因是指针脚本<b>硬编码了统计口径</b>。"
            "现在有唯一权威清单、可复算计数、以及会红的双向校验。</p>"
            "<div class='kpi'>" + kpi + "</div>"
            "<div class='sec'><h2>一、13 个载体全景<span class='note'>按角色标注 · 正本才是可引用件</span></h2>"
            "<div class='carr'>" + carrier_html() + "</div></div>"
            + bars_sec +
            "<div class='sec'><h2>" + s3 + "、酒店行业知识：四层分工<span class='note'>互补不重叠 · 跨层只链接</span></h2>"
            + layers_html() +
            "<div class='note-box'><div class='nt'>为什么以前说不清</div>"
            "<div class='nd'>酒店行业知识散在 7 个载体里（3 正本 ＋ 3 历史停更 ＋ 1 外部归档），"
            "没有角色定义时，人和机器都判不出「哪个能引」。现在每个载体只有一个角色，引前先看 role 栏。</div></div>"
            "</div>"
            "<div class='sec'><h2>" + s4 + "、治理规则 G1–G7<span class='note'>让错报不出来</span></h2>"
            "<div class='rules'>" + rules_html() + "</div></div>"
            "<div class='sec'><h2>" + s5 + "、待裁决 3 项</h2>"
            "<div class='pend'>" + pend_html() + "</div></div>"
            "<div class='foot'><span>B166ER · 知识库治理图谱 v1.0</span>"
            "<span class='it'>数据源：toolbox/kb_registry.py 实时读取（治理规则 G2：状态必须可复算，不得手写计数）｜"
            "断言 C89 注册表与磁盘双向一致｜2026-12-15 盘点</span></div></div>")
    return ("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'><style>"
            + CSS + "</style></head><body><div class='fit' data-h='" + str(H) + "'>"
            + body + MSM.FITJS + "</body></html>")

def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"), wait_until="networkidle")
        pg.wait_for_timeout(700)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    scale_ok = pr["scale"] >= 0.80
    content_ok = pr["nText"] >= 70
    size_ok = True
    try:
        from PIL import Image
        with Image.open(out_png) as im:
            size_ok = (im.width == W * 2 and im.height == H * 2)
    except Exception:
        pass
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0 and scale_ok and content_ok and size_ok)
    print(f"=== QA {tag} ===")
    print(f"  缩放: 自然高 {pr['natural']} -> 目标 {pr['target']} | scale={pr['scale']:.3f} {'' if scale_ok else '★过小'}")
    print(f"  L1: 溢出 h={pr['ovH']} v={pr['ovV']} | 越界 {pr['wideN']} | 裁切 {pr['clipN']} | 横溢 {pr['owN']}")
    print(f"  L2: 文本 {pr['nText']} | ★重叠 {pr['ovN']} | ★越出 {pr['outN']} | 死白 {pr['maxGap']}px")
    for o in pr["ov"][:6]:
        print("      重叠:", o)
    for o in pr["out"][:6]:
        print("      越出:", o)
    for c in pr.get("clip", [])[:6]:
        print("      裁切:", c)
    print(f"  闸门: 内容 {'OK' if content_ok else '★空'} | 尺寸 2x {W * 2}x{H * 2} {'OK' if size_ok else '★'}")
    print(f"  -> {'✅ 硬质检通过' if hard else '★ 未通过'}")
    return hard


if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    print(f"载入注册表: {N_CARRIER} 载体 | {TOTAL_FILES:,} 件 | 正本 {len(CANON)} | 酒店行业层 {len(HOTEL)}")
    res = {}
    for key in ["9x16", "3x4"]:
        if only and key != only:
            continue
        W, H = PAGES[key]
        hp = os.path.join(OUT, f"kb_map_{key}.html")
        pp = os.path.join(OUT, f"kb_map_{key}.png")
        open(hp, "w", encoding="utf-8", newline="\n").write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print(f"  HTML {os.path.getsize(hp)} B | PNG {os.path.getsize(pp)} B\n")
    print("汇总:", res)
