# -*- coding: utf-8 -*-
"""Remark AI + 波浪新文化 + ERIC & B166ER · 商业计划书 v2.1 演示文稿生成器
设计系统沿用原 v1.1 版：16:9 (12192000x6858000 EMU)、MiSans/Alimama ShuHeiTi、
ink #111418 / teal #0E7C74 / lime #C7E86B / coral #E56B4F / gold #D6A244 / gray #68706F
"""
import sys, os
sys.stdout.reconfigure(encoding='utf-8')
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

OUT = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.1_演示版_2026-12-13.pptx"

INK    = RGBColor(0x11,0x14,0x18)
TEAL   = RGBColor(0x0E,0x7C,0x74)
LIME   = RGBColor(0xC7,0xE8,0x6B)
CORAL  = RGBColor(0xE5,0x6B,0x4F)
GOLD   = RGBColor(0xD6,0xA2,0x44)
GRAY   = RGBColor(0x68,0x70,0x6F)
LGRAY  = RGBColor(0xC9,0xCD,0xC6)
CREAM  = RGBColor(0xF4,0xF1,0xEA)
PAPER  = RGBColor(0xFB,0xFA,0xF7)
WHITE  = RGBColor(0xFF,0xFF,0xFF)

DISP = "Alimama ShuHeiTi"
BODY = "MiSans"
W, H = 12192000, 6858000
M = 609600            # 左边距
RIGHT = 11226800      # 右边界（页码列）
CW = RIGHT - M        # 内容宽度

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(W), Emu(H)
BLANK = prs.slide_layouts[6]

def _setfont(run, size, color, bold=False, font=BODY):
    run.font.size = Pt(size); run.font.bold = bold
    run.font.color.rgb = color; run.font.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:latin','a:ea','a:cs'):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {}); rPr.append(el)
        el.set('typeface', font)

OVERFLOW = []
BOXES = []          # (page, x, y, w, est_bottom, snippet)
COLLIDE = []

def _est_h(text, size, w, spacing=1.25, space_after=3):
    cpl = max(4, int((w - 228600) / (size * 12700)))
    lines = 0
    for ln in str(text).split("\n"):
        lines += max(1, -(-len(ln) // cpl))
    return lines * size * 12700 * spacing + space_after * 12700

def tb(slide, x, y, w, h, text, size=11, color=INK, bold=False, font=BODY,
       align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.25, space_after=3, wrap=True):
    box = slide.shapes.add_textbox(Emu(int(x)), Emu(int(y)), Emu(int(w)), Emu(int(h)))
    tf = box.text_frame; tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n") if isinstance(text, str) else list(text)
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        r = p.add_run(); r.text = ln
        _setfont(r, size, color, bold, font)
    need = _est_h(text, size, w, spacing, space_after)
    BOXES.append((len(prs.slides.__iter__.__self__._sldIdLst), int(x), int(y), int(w), int(y+need), str(text)[:26].replace("\n","/")))
    if need > h * 1.18:
        OVERFLOW.append((len(prs.slides.__iter__.__self__._sldIdLst), str(text)[:38].replace("\n","/"), int(need), int(h)))
    return box

def rect(slide, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sp = slide.shapes.add_shape(shape, Emu(int(x)), Emu(int(y)), Emu(int(w)), Emu(int(h)))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid(); sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line; sp.line.width = Pt(0.75)
    sp.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        try: sp.adjustments[0] = radius
        except Exception: pass
    sp.text_frame.word_wrap = True
    return sp

def slide_base(kicker, title, num, bg=PAPER, title_color=None):
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, W, H, fill=bg)
    tc = title_color if title_color is not None else (WHITE if bg == INK else INK)
    tb(s, M, 304800, 8890000, 228600, kicker, size=11, color=TEAL, bold=True, font=DISP, spacing=1.0)
    tb(s, M, 596900, 10795000, 533400, title, size=26, color=tc, bold=True, font=DISP, spacing=1.15)
    tb(s, RIGHT, 304800, 355600, 228600, num, size=11, color=LGRAY, bold=True, font=DISP, align=PP_ALIGN.RIGHT, spacing=1.0)
    rect(s, M, 1219200, 10972800, 12700, fill=LGRAY)
    return s

def footer(s, source, note="v2.1｜讨论稿（未定版）"):
    rect(s, M, 6280000, 10972800, 12700, fill=LGRAY)
    tb(s, M, 6420000, 8890000, 200000, source, size=8, color=GRAY, spacing=1.0)
    tb(s, RIGHT-2600000, 6420000, 2600000, 200000, note, size=8, color=LGRAY, align=PP_ALIGN.RIGHT, spacing=1.0)

def head_rule(s, x, y, w, text, color=INK, size=12):
    tb(s, x, y, w, 254000, text, size=size, color=color, bold=True, font=DISP, spacing=1.1)
    rect(s, x, y+300000, w, 12700, fill=color)

def card(s, x, y, w, h, title, body, accent=TEAL, tsize=11, bsize=9.5, fill=WHITE, tcolor=None):
    iw = w - 381000
    area = max(180000, h - 620000)
    sz = bsize
    while sz > 7.0 and _est_h(body, sz, iw, 1.35) > area:
        sz -= 0.5
    if _est_h(body, sz, iw, 1.35) > area:
        OVERFLOW.append(("card", str(body)[:34], int(_est_h(body, sz, iw, 1.35)), area))
    rect(s, x, y, w, h, fill=fill)
    rect(s, x, y, 38100, h, fill=accent)
    tb(s, x+228600, y+182880, iw, 254000, title, size=tsize, color=tcolor or INK, bold=True, font=DISP, spacing=1.1)
    tb(s, x+228600, y+520700, iw, area, body, size=sz, color=GRAY, spacing=1.35)

def kpi(s, x, y, w, h, value, label, unit="", accent=TEAL, vsize=26):
    rect(s, x, y, w, h, fill=WHITE)
    rect(s, x, y, w, 38100, fill=accent)
    iw = w - 381000
    vs = vsize
    while vs > 9 and _est_h(value, vs, iw, 1.15) > vs*12700*1.6:
        vs -= 0.5
    vh = max(int(vs*12700*1.5), int(_est_h(value, vs, iw, 1.15)))
    tb(s, x+190500, y+170000, iw, vh, value, size=vs, color=INK, bold=True, font=DISP, spacing=1.15)
    uy = y + 170000 + vh + 20000
    us = 8
    while us > 6.5 and _est_h(unit, us, iw, 1.15) > us*12700*1.9:
        us -= 0.5
    uh = max(int(us*12700*1.5), int(_est_h(unit, us, iw, 1.15)))
    tb(s, x+190500, uy, iw, uh, unit, size=us, color=accent, bold=True, spacing=1.15)
    ly = uy + uh + 20000
    lh = int(y + h - ly - 90000)
    ls = 8.5
    while ls > 6.0 and _est_h(label, ls, iw, 1.3) > lh:
        ls -= 0.5
    if lh > 100000:
        tb(s, x+190500, ly, iw, lh, label, size=ls, color=GRAY, spacing=1.3)

def rows_table(s, x, y, w, cols, rows, head_fill=INK, head_color=WHITE, rh=330000, size=9, hsize=9, zebra=True):
    """cols: [(标题, 宽比)]; rows: [[str,...]]"""
    tot = sum(c[1] for c in cols)
    widths = [int(w*c[1]/tot) for c in cols]
    rect(s, x, y, w, rh, fill=head_fill)
    cx = x
    for i,(t,_) in enumerate(cols):
        tb(s, cx+114300, y+80000, widths[i]-114300, rh-100000, t, size=hsize, color=head_color, bold=True, font=DISP, spacing=1.1)
        cx += widths[i]
    ry = y + rh
    for ri,row in enumerate(rows):
        if zebra and ri % 2 == 1:
            rect(s, x, ry, w, rh, fill=CREAM)
        rect(s, x, ry+rh-6350, w, 6350, fill=LGRAY)
        cx = x
        for i,cell in enumerate(row):
            col = INK if i == 0 else GRAY
            sz = size
            while sz > 7.0 and _est_h(str(cell), sz, widths[i]-114300, 1.25) > rh-90000:
                sz -= 0.5
            tb(s, cx+114300, ry+70000, widths[i]-114300, rh-90000, str(cell), size=sz, color=col, bold=(i==0), spacing=1.25)
            cx += widths[i]
        ry += rh
    return ry

def callout(s, x, y, w, h, label, text, accent=CORAL, tsize=9.5, max_bottom=6150000):
    iw = w - 381000
    area = max(200000, h - 520000)
    sz = tsize
    while sz > 7.5 and _est_h(text, sz, iw, 1.4) > area:
        sz -= 0.5
    need = _est_h(text, sz, iw, 1.4)
    if need > area:
        nh = min(max_bottom - y, int(need + 520000))
        if nh > h:
            h = nh
        area = max(200000, h - 520000)
    rect(s, x, y, w, h, fill=WHITE)
    rect(s, x, y, w, 38100, fill=accent)
    tb(s, x+190500, y+140000, iw, 250000, label, size=10.5, color=accent, bold=True, font=DISP, spacing=1.1)
    tb(s, x+190500, y+430000, iw, area, text, size=sz, color=INK, spacing=1.4)

def bullets(s, x, y, w, items, size=9.5, color=GRAY, gap=274000, marker=TEAL):
    cy = y
    for it in items:
        need = _est_h(it, size, w-152400, 1.35)
        hh = max(gap, int(need) + 40000)
        rect(s, x, cy+52000, 63500, 63500, fill=marker)
        tb(s, x+152400, cy, w-152400, hh, it, size=size, color=color, spacing=1.35)
        cy += hh
    return cy

def timeline(s, x, y, w, phases, rh=640000):
    """phases: [(阶段, 标题, 关键动作, 决策门)]"""
    n = len(phases)
    seg = int(w/n)
    for i,(ph, ttl, act, gate) in enumerate(phases):
        px = x + i*seg
        rect(s, px, y, seg-38100, 10160, fill=LGRAY)
        rect(s, px, y, 50800, 10160, fill=[TEAL,LIME,GOLD,CORAL,GRAY,TEAL][i % 6])
        tb(s, px, y+150000, seg-200000, 254000, ph, size=10, color=INK, bold=True, font=DISP, spacing=1.1)
        tb(s, px, y+420000, seg-200000, 254000, ttl, size=9, color=TEAL, bold=True, spacing=1.25)
        tb(s, px, y+720000, seg-200000, 700000, act, size=8.5, color=GRAY, spacing=1.3)
        tb(s, px, y+1500000, seg-200000, 500000, "门：" + gate, size=8, color=CORAL, spacing=1.3)

# ---------------- 封面图片（自原 v1.1 演示稿提取） ----------------
import zipfile, shutil
OLD = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\Remark AI × 波浪新文化｜全球儿童 IP 与 AI 内容合资商业计划书.pptx"
IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cover_panda.png")
if not os.path.exists(IMG):
    with zipfile.ZipFile(OLD) as z:
        with open(IMG, "wb") as f:
            f.write(z.read("ppt/media/image1_1.png"))

# ============================== S1 封面 ==============================
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, W, H, fill=INK)
pic = s.shapes.add_picture(IMG, Emu(0), Emu(0), Emu(int(W*0.62)), Emu(H))
rect(s, int(W*0.42), 0, int(W*0.58), H, fill=INK)
rect(s, int(W*0.42), 0, int(W*0.58), H, fill=None, line=None)
tb(s, M, 640000, 10000000, 400000, "REMARK AI ｜ 波浪新文化 ｜ ERIC & B166ER", size=13, color=LIME, bold=True, font=DISP, spacing=1.0)
tb(s, M, 1750000, 10000000, 1300000, "全球儿童 IP 与 AI 内容\n合作商业计划书", size=40, color=WHITE, bold=True, font=DISP, spacing=1.25)
tb(s, M, 3150000, 10000000, 300000, "GLOBAL KIDS IP & AI CONTENT VENTURE", size=13, color=TEAL, bold=True, font=DISP, spacing=1.0)
rect(s, M, 3620000, 2600000, 38100, fill=CORAL)
tb(s, M, 3820000, 9000000, 600000, "以低成本内容验证，放大角色价值；\n连接全球分发、商品与线下场景。", size=13, color=LGRAY, spacing=1.45)
tb(s, M, 5700000, 6000000, 300000, "v2.1｜讨论稿（未定版）", size=11, color=WHITE, bold=True, font=DISP, spacing=1.0)
tb(s, M, 6060000, 5000000, 300000, "2026-12-13｜编制：ERIC & B166ER", size=9.5, color=GRAY, spacing=1.0)
tb(s, RIGHT-3600000, 6060000, 3600000, 300000, "封面图片：Vecteezy｜非 Panda Peace 官方形象", size=8, color=GRAY, align=PP_ALIGN.RIGHT, spacing=1.0)

# ============================== S2 执行摘要 ==============================
s = slide_base("EXECUTIVE SUMMARY", "结论先行：值得做，但不能按「谈合资」的方式谈", "02", bg=INK)
tb(s, M, 1430000, 7000000, 700000, "波浪的资产是实的、Remark AI 的主张是新的、平台政策刚刚收紧。\n正确打法：先跑通一个 IP，再谈股权；并且确保没有 Remark AI 也能活。", size=11.5, color=WHITE, spacing=1.45)
facts = [("01", "Remark AI 只有 B 级证据", "公开检索未见可核验实体；remark.ai 域名已被同名电商 AI 公司占用。资源不能一次性作价。", CORAL),
         ("02", "成本叙事有口径陷阱", "8.8 美元是原始生成口径；成片交付约 $400/分钟（≈¥2,900），传统制作约 $4,500/分钟。", GOLD),
         ("03", "平台 7 月刚收紧", "YouTube 2026-07-16 明确三类「非原创内容」失去广告资格，8 月清理约 13 万频道。", CORAL),
         ("04", "李源是 Eric 体系内的人", "AHL 技术顾问（非常驻）＋ Remark AI 创始人 = 同一人三重身份，须设关联交易防火墙。", TEAL)]
fy = 2400000
for i,(no, ttl, body, ac) in enumerate(facts):
    yy = fy + i*920000
    rect(s, M, yy, 228600, 228600, fill=ac)
    tb(s, M, yy+45000, 228600, 200000, no, size=9, color=INK, bold=True, font=DISP, align=PP_ALIGN.CENTER, spacing=1.0)
    tb(s, M+320000, yy, 6000000, 254000, ttl, size=11, color=WHITE, bold=True, font=DISP, spacing=1.1)
    tb(s, M+320000, yy+280000, 6000000, 500000, body, size=9, color=LGRAY, spacing=1.35)
kx = 7300000; kw = 4822800
for i,(v,u,l,ac) in enumerate([("140→860→2,140","万元｜Y1→Y2→Y3 收入","Track 1 自持 ＋ Track 2 北美渠道",TEAL),
                                ("−90／＋160／＋360","万元｜经营净利","Y2 转正；Track 2 归零时 Y3 仍约 −210 万",LIME),
                                ("零股权起步","阶段 1｜可撤销服务协议","现金封顶 ¥120 万；30 天可终止",CORAL),
                                ("M1–M5 里程碑","至多 40% 分期释放","不预付；证据门 60 天交齐",GOLD)]):
    yy = 1500000 + i*1200000
    rect(s, kx, yy, kw, 1080000, fill=WHITE)
    rect(s, kx, yy, 38100, 1080000, fill=ac)
    tb(s, kx+200000, yy+200000, 2450000, 380000, v, size=14, color=INK, bold=True, font=DISP, spacing=1.15)
    tb(s, kx+200000, yy+640000, 2450000, 240000, u, size=8, color=ac, bold=True, spacing=1.0)
    tb(s, kx+2750000, yy+200000, 1950000, 700000, l, size=8.5, color=GRAY, spacing=1.35)
footer(s, "来源：所附商业计划书 v2.1 第一、二章；财务均为测算假设，非任何一方承诺。", "v2.1｜讨论稿（未定版）")

# ============================== S3 决策地图 ==============================
s = slide_base("DECISION MAP", "本次需要形成的决策，与全篇阅读路径", "03")
dec = [("01", "载体", "阶段 1 零股权服务协议 → 阶段 2 里程碑股权", TEAL),
       ("02", "命名", "WAVE MOON／波月影业（不用 Remark）", TEAL),
       ("03", "权属", "存量归波浪；共同孵化按三因子定股", TEAL),
       ("04", "边界", "安逸集团资源零进入；三重身份防火墙", CORAL),
       ("05", "证据门", "Remark AI 12 项反向尽调 60 天交齐", CORAL)]
for i,(no,ttl,body,ac) in enumerate(dec):
    y = 1560000 + i*700000
    rect(s, M, y, 4900000, 600000, fill=WHITE)
    rect(s, M, y, 38100, 600000, fill=ac)
    tb(s, M+200000, y+160000, 400000, 300000, no, size=12, color=ac, bold=True, font=DISP, spacing=1.0)
    tb(s, M+700000, y+150000, 1200000, 300000, ttl, size=11, color=INK, bold=True, font=DISP, spacing=1.0)
    tb(s, M+1900000, y+160000, 2900000, 320000, body, size=9, color=GRAY, spacing=1.3)
paths = [("01", "机会与成本", "04–06"), ("02", "三方能力与身份", "07–13"), ("03", "合作方式与股权", "14–17"),
         ("04", "政策与合规约束", "18–19"), ("05", "产品与漏斗", "20"), ("06", "执行与风险", "21–24")]
rect(s, 5700000, 1560000, 5522800, 4300000, fill=WHITE)
tb(s, 5900000, 1760000, 5100000, 300000, "阅读路径", size=11, color=INK, bold=True, font=DISP, spacing=1.0)
for i,(no,ttl,pg) in enumerate(paths):
    y = 2200000 + i*560000
    tb(s, 5900000, y, 500000, 280000, no, size=10, color=TEAL, bold=True, font=DISP, spacing=1.0)
    tb(s, 6450000, y, 2900000, 280000, ttl, size=10, color=INK, spacing=1.1)
    tb(s, 9500000, y, 1500000, 280000, "P " + pg, size=9, color=GRAY, align=PP_ALIGN.RIGHT, spacing=1.0)
    rect(s, 5900000, y+300000, 5100000, 6350, fill=CREAM)
callout(s, 5900000, 5620000, 5100000, 420000, "阅读提示", "全篇结论只建立在 A 级证据与已签字的 B 级证据之上。", TEAL)
footer(s, "来源：所附商业计划书 v2.1 第十三、十六章；页码为本演示文稿页码。")

# ============================== S4 机会 ==============================
s = slide_base("01 MARKET", "全球儿童内容第一入口：规模来自复看与长期累积", "04")
head_rule(s, M, 1560000, 5200000, "CoComelon 主频道", color=TEAL)
for i,(v,u,l) in enumerate([("2.03 亿","订阅","Social Blade／YouStatz"),("2,309 亿","累计播放","截至 2026-12-12"),("2,212","视频数","平均单部 1.04 亿")]):
    kpi(s, M + i*1760000, 2000000, 1680000, 1100000, v, l, u, accent=TEAL, vsize=20)
head_rule(s, 6300000, 1560000, 5200000, "Peppa Pig – Nursery Rhymes", color=LIME)
for i,(v,u,l) in enumerate([("401 万","订阅","vidIQ 2026-11-29"),("28.48 亿","累计播放","3,362 支视频"),("US$2.9 万","广告收入模型估算","／月｜vidIQ 模型值，非实际入账")]):
    kpi(s, 6300000 + i*1760000, 2000000, 1680000, 1100000, v, l, u, accent=LIME, vsize=20)
for i,(no,ttl,body) in enumerate([("01","高重复观看","幼儿复看行为"),
                                   ("02","全球通用题材","巴士／字母／睡前"),
                                   ("03","推荐机制累积","内容方法论＋时间")]):
    x = M + i*1760000
    rect(s, x, 3350000, 1680000, 1000000, fill=WHITE)
    tb(s, x+160000, 3500000, 400000, 280000, no, size=10, color=CORAL, bold=True, font=DISP, spacing=1.0)
    tb(s, x+160000, 3830000, 1400000, 280000, ttl, size=10.5, color=INK, bold=True, font=DISP, spacing=1.1)
    tb(s, x+160000, 4120000, 1400000, 240000, body, size=8.5, color=GRAY, spacing=1.2)
callout(s, 6300000, 3350000, 5322800, 1000000, "护城河不在动画技术", "在复看行为、全球通用题材与推荐机制——都不是技术壁垒，而是方法论加时间。新进入者的正确打法：用极低成本批量试错，找到可复看的题材与角色，再集中重投。", TEAL)
callout(s, M, 4550000, 10972800, 900000, "进入策略", "先用内容验证市场，再开发商品：不要先生产商品再找消费者。这是本项目全部经济学的地基，也是与纯工具方案的根本分野。", LIME)
footer(s, "来源：Social Blade／YouStatz（对话引述，2026-12-12）；vidIQ（2026-11-29）。第三方公司名称仅用于市场论证。")

# ============================== S5 成本三口径 ==============================
s = slide_base("01 COST CURVE", "成本三口径校正：8.8 美元是原始生成，不是成片交付", "05")
callout(s, M, 1500000, 10972800, 620000, "口径陷阱", "同一件事至少三个价格，差 5–40 倍。对外报价与内部预算必须先统一口径，否则模型从第一行就错。", CORAL)
rows_table(s, M, 2260000, 10972800,
    [("口径", 16), ("含义", 30), ("数值", 22), ("as-of", 14)],
    [["原始生成", "模型 API 一次成功的素材成本", "720P 约 ¥60/分钟；1080P/2K 约 $1–$100/分钟", "2026-09 牌价"],
     ["成片交付", "含重生成、分镜、审校、剪辑，达可发布标准", "约 $400/分钟（≈¥2,900）；国内团队口径 ¥1,000/分钟起", "2026-10／2026-01"],
     ["传统制作", "对照基线", "约 $4,500/分钟", "2026-10"]],
    rh=400000, size=9.5)
head_rule(s, M, 3700000, 5300000, "两个数为什么都对", color=TEAL)
bullets(s, M, 4120000, 5300000, [
    "8.8 美元是内部 Demo 的原始生成成本，不含人审、剪辑与交付标准",
    "重生成是隐形放大器：首版可用率通常仅 50%–70%，每重跑一次再付一次",
    "所以真正该管的不是每分钟单价，而是每被采纳秒成本"], size=9.5)
head_rule(s, 6300000, 3700000, 5300000, "每被采纳秒成本（唯一跨口径指标）", color=CORAL)
rect(s, 6300000, 4120000, 5322800, 1150000, fill=WHITE)
tb(s, 6480000, 4260000, 5000000, 900000, "该批内容全部投入 ÷ 通过人审、可发布且被平台接受的秒数。\n目标：Y1 ≤ ¥15 → Y3 ≤ ¥10。\n它是唯一能跨口径比较、也能对客户报价的指标。", size=10, color=INK, spacing=1.5)
footer(s, "来源：国内主流视频模型 API 牌价（2026-09）；国际价格雷达（2026-10）；媒体访谈口径（2026-01）。")

# ============================== S6 变现结构 ==============================
s = slide_base("01 MONETIZATION", "中国样本证明流量可得，长期价值仍靠角色与多层变现", "06")
head_rule(s, M, 1560000, 5200000, "《呱呱历险记》｜中国 AI 萌系动画样本", color=CORAL)
for i,(v,u,l,ac) in enumerate([("4 亿+","两个多月全平台播放","腾讯新闻 2026-11-28",CORAL),
                                ("1.8 亿","单集最高播放","",CORAL),
                                ("136.9 万","抖音粉丝","",CORAL),
                                ("10 万+","单条商单报价｜元","",CORAL)]):
    kpi(s, M + i*1340000, 2000000, 1260000, 1150000, v, l, u, accent=ac, vsize=15)
tb(s, M, 3260000, 5200000, 420000, "创作者已转向盲盒、手办、书包等衍生品；同类动物 IP 账号密集涌现。角色辨识度与故事创意成为稀缺资产。", size=9.5, color=GRAY, spacing=1.4)
head_rule(s, 6300000, 1560000, 5200000, "儿童内容变现基准｜2026", color=TEAL)
rows_table(s, 6300000, 2000000, 5322800,
    [("项目", 48), ("基准", 32), ("口径", 20)],
    [["YouTube 儿童广告 CPM", "$2–8", "上下文广告"],
     ["创作者分成", "55%／45%（长／短）", "平台政策"],
     ["周边单件净利润", "$5–20", "强品牌频道"],
     ["内容授权（小型库）", "$1,000–50,000+/年", "大 IP 另议"],
     ["品牌合作／单", "$500–10,000+", "≥1 万订阅"]],
    rh=360000, size=9)
callout(s, M, 3980000, 10972800, 700000, "四层叠加才构成可持续模型", "内容 → 商品 → 授权 → 线下。单靠广告分成，401 万订阅的儿歌频道模型估算月收入也仅约 2.9 万美元——所以波浪的线下与商品能力不是附属，而是主战场。", LIME)
callout(s, M, 4820000, 10972800, 700000, "赛道拥挤度提醒", "2026 上半年中国厂商贡献海外短剧约 93% 收入与 85% 下载量（DataEye），YouTube 横屏短剧播放增量 546 亿。差异化必须落在角色与商品，不在产量。", GOLD)
footer(s, "来源：腾讯新闻（2026-11-28）；行业基准整理（2026）；vidIQ 模型值不代表实际入账；DataEye（2026 H1）。")

# ============================== S7 商业模型 ==============================
s = slide_base("01 BUSINESS MODEL", "一个主模型，两条收入曲线", "07")
steps = [("01","内容验证","数据选题"),("02","全球分发","多语言／平台"),("03","角色放大","精品／复看"),("04","商品与线下","供应链／场景"),("05","IP 授权","区域／联名")]
for i,(no,ttl,sub) in enumerate(steps):
    x = M + i*2200000
    rect(s, x, 1600000, 2000000, 900000, fill=WHITE)
    rect(s, x, 1600000, 2000000, 38100, fill=[TEAL,LIME,GOLD,CORAL,TEAL][i])
    tb(s, x+180000, 1780000, 500000, 280000, no, size=10, color=[TEAL,LIME,GOLD,CORAL,TEAL][i], bold=True, font=DISP, spacing=1.0)
    tb(s, x+180000, 2060000, 1700000, 280000, ttl, size=11, color=INK, bold=True, font=DISP, spacing=1.0)
    tb(s, x+180000, 2320000, 1700000, 240000, sub, size=8.5, color=GRAY, spacing=1.2)
    if i < 4:
        tb(s, x+2020000, 1960000, 200000, 300000, "→", size=14, color=LGRAY, bold=True, spacing=1.0)
rect(s, M, 2700000, 10972800, 900000, fill=INK)
tb(s, M+300000, 2830000, 3000000, 300000, "第二收入曲线", size=11, color=LIME, bold=True, font=DISP, spacing=1.0)
tb(s, M+300000, 3130000, 9000000, 300000, "IP 授权方  →  AI 批量内容代工  →  全球平台分发  →  分账", size=11, color=WHITE, spacing=1.2)
tb(s, 9200000, 2830000, 2000000, 500000, "毛利更高\n不承担自有 IP 孵化风险", size=8.5, color=LGRAY, align=PP_ALIGN.RIGHT, spacing=1.3)
head_rule(s, M, 3800000, 5300000, "真正壁垒在哪里", color=TEAL)
bullets(s, M, 4220000, 5300000, ["验证方法论：低成本试错 + 严格淘汰阈值",
    "全球合规分发：平台政策与未成年人规范",
    "从内容到商品与线下的转化能力"], size=9.5)
head_rule(s, 6300000, 3800000, 5300000, "与纯工具方案的根本差异", color=CORAL)
tb(s, 6300000, 4220000, 5300000, 900000, "把一部影片的制作成本降低 90%，不如让同样的预算验证 10 倍的创意——后者才是娱乐工业客户愿意付溢价的原因，也是 Moonbug 类客户真正的采购理由。", size=9.5, color=GRAY, spacing=1.45)
footer(s, "来源：所附商业计划书 v2.1 第五、九章；第三方公司名称仅用于市场论证与路径探讨，不代表已建立合作。")

# ============================== S8 波浪能力盘点 ==============================
s = slide_base("02 WAVE NEW CULTURE", "波浪新文化：IP、运营、商品与私域的一站式资产", "08")
tb(s, M, 1420000, 10972800, 260000, "本页全部为对方公司介绍册口径，尚未经独立尽调；波浪是三方中议价能力最强、也最不依赖我们的一方。", size=9, color=CORAL, spacing=1.2)
blocks = [("授权 IP 矩阵","Garfield／Snoopy／Sanrio／Toy Story／One Piece／小王子／哆啦A梦／阿童木／芝麻街／Teenie Weenie 等",TEAL),
          ("自有 IP","Panda Peace／Panda Republic 第 4 代（含 AI 系列与非遗联名）／Let's Go Panda 科普公益／Hao Fu Qi／HUG ME LIFE CLUB 私域",LIME),
          ("政府与公共文化项目","三星堆艺术大赛（主办方含四川省文旅厅、德阳市政府、四川省文物局、香港贸发局）／刘慈欣科幻漫画宇宙沉浸式运营",GOLD),
          ("线下 IP 运营","100 场级 IP 赛事／主题市集／快闪／衍生品设计与供应链／非遗联名",CORAL),
          ("新媒体与私域","抖音／小红书／视频号自有矩阵｜抖音本地生活官方合作伙伴｜1 万+ 会员｜数十个亲子社群｜3–12 岁家庭",TEAL)]
for i,(ttl,body,ac) in enumerate(blocks):
    if i < 3:
        x = M + i*3700000; y = 1800000; w = 3550000
    elif i == 3:
        x = M; y = 3050000; w = 5350000
    else:
        x = M + 5570000; y = 3050000; w = 5350000
    card(s, x, y, w, 1150000, ttl, body, accent=ac, tsize=10.5, bsize=8.5)
callout(s, M, 4400000, 10972800, 620000, "Panda Peace 国际曝光", "巴黎设计周中国周官方礼品｜2025 米兰时装周｜中亚外国外长会｜全球妇女峰会｜伙伴：成都大熊猫繁育研究基地、香港海洋公园。", LIME)
callout(s, M, 5150000, 10972800, 620000, "但缺一环", "线上全球分发与低成本内容产能——这正是 Remark AI 与 Eric 侧的位置；缺了它，波浪的资产难以放大到全球尺度。", CORAL)
footer(s, "来源：Wave New Culture — English Company Profile（32 页，2026-12-13 收件）；对方口径、待尽调。")

# ============================== S9 波浪运营实绩 ==============================
s = slide_base("02 OPERATING PROOF", "运营实绩：百万级客流已验证，线上分发仍是缺口", "09")
head_rule(s, M, 1560000, 5300000, "Garfield 主题市集客流｜万人次", color=TEAL)
for i,(city,v) in enumerate([("佛山","8"),("邯郸","10"),("青岛小麦岛","50"),("洛阳泉舜","60")]):
    x = M + i*1350000
    rect(s, x, 2000000, 1250000, 850000, fill=WHITE)
    tb(s, x+150000, 2130000, 950000, 260000, city, size=9, color=GRAY, spacing=1.0)
    tb(s, x+150000, 2400000, 950000, 400000, v, size=24, color=INK, bold=True, font=DISP, spacing=1.0)
tb(s, M, 2950000, 5300000, 500000, "美食市集：沈阳 5 万｜北京蓝色港湾 10 万\n成都 Sanrio／Toy Story 快闪：10 万+ 客流、50 万+ 销售额（2026.07.17–08.23）", size=9, color=GRAY, spacing=1.4)
head_rule(s, 6300000, 1560000, 5300000, "能力量级", color=LIME)
for i,(v,u,l) in enumerate([("100 场","IP 体育赛事｜亿级流量","100+ 品牌联名，400 万+ 高净值用户触达"),("5,000–18,000","Snoopy 趣味跑单场参与","KEEP 线上跑单期 51.4 万 UV、10.8 万报名")]):
    kpi(s, 6300000 + i*2700000, 2000000, 2600000, 1150000, v, l, u, accent=LIME, vsize=20)
callout(s, M, 3600000, 10972800, 750000, "结构性缺口（也是本项目的立足点）", "波浪已验证线下人群触达与商品转化，但线上全球分发与低成本内容产能是短板——这正是三方互补成立的原因：波浪给 IP、商品与场景，Remark AI 给北美创作与分发，Eric 给编排方法论、资本与数据决策。", TEAL)
callout(s, M, 4500000, 10972800, 700000, "谈判含义", "波浪是三方中议价最强、也最不依赖我们的一方。因此结构设计比价格更重要：线下与商品的利润分账协议必须与股权同期谈，不能等股权定了再补——Track 2 归零时，没有这条线，Y3 仍约 −210 万。", CORAL)
footer(s, "来源：Wave New Culture — English Company Profile（32 页，2026-12-13 收件）；对方口径、待尽调。")

# ============================== S10 Remark AI 证据分级 ==============================
s = slide_base("03 REMARK AI", "Remark AI：主张清单与证据分级", "10")
tb(s, M, 1420000, 10972800, 260000, "分级规则：A 级＝可外部核验；B 级＝对方陈述、无第三方证据；C 级＝我方推断或未验证预期。结论只允许建立在 A 级与已签字的 B 级之上。", size=9, color=GRAY, spacing=1.2)
rows_table(s, M, 1780000, 10972800,
    [("主张", 30), ("出处", 20), ("级别", 10), ("核查状态", 40)],
    [["公司名 Remark AI", "李源 2026-12-13 定名", "B", "名称确定；主体注册地、注册号、股东结构未知"],
     ["AI 影视生成平台／多智能体管线", "对方陈述", "B", "无公开产品页与第三方测评；需看演示与架构说明"],
     ["好莱坞资源（含《越狱》执行制片人 Brett Ratner 对接）", "对方陈述", "B", "Brett Ratner 身份可核（A 级）；其与 Remark AI 的关系无任何可核证据"],
     ["北美 IP 授权渠道", "对方陈述", "B", "无授权方名称、合同、期限与地域"],
     ["美国零售与分销对接", "对方陈述", "B", "无渠道名称"],
     ["与 Moonbug／René Rechtman 会面", "对话记录", "B", "会面是否已排期未知"],
     ["单条 1 分钟真人化 Demo 成本 8.8 美元", "对话记录", "B", "口径为原始生成成本；须复现并出具口径说明书"],
     ["团队成熟、可轻资产做、内容与产品可控", "转述", "B", "未见团队名单、履历与合同"]],
    rh=380000, size=8.5, hsize=9)
callout(s, M, 5300000, 10972800, 620000, "处理原则", "未落地的资源不一次性作价：改为里程碑释放股权（M1–M5），并设 60 天证据门；技术不一次性入股，走长期许可 + 优先认购权。", CORAL)
footer(s, "来源：2026-12-13 微信对话记录；公开检索（2026-12-13）。B 级主张在核验前不得进入财务模型。")

# ============================== S11 公开检索结论与品牌风险 ==============================
s = slide_base("03 REMARK AI", "公开检索结论：无同名可核实体，域名与商标已被占用", "11")
fnd = [("检索不到可核验主体", "以 Remark AI 为名、涉及影视与 AI 制片的实体，公开检索无命中。", CORAL),
       ("命中均为同名无关公司", "Remark（电商 AI 顾问，CEO Theo Satloff，2025-07 A 轮 1,600 万美元）；Remark Holdings（实时视频分析）。", GOLD),
       ("remark.ai 域名已被占用", "归属上述电商 AI 公司；remarkai.ai、remark.studio、remark.tv 均无有效站点。", CORAL)]
for i,(ttl,body,ac) in enumerate(fnd):
    card(s, M, 1560000 + i*1150000, 5400000, 1020000, ttl, body, accent=ac, tsize=10.5, bsize=9)
head_rule(s, 6300000, 1560000, 5300000, "对合作结构的三条直接影响", color=TEAL)
bullets(s, 6300000, 2000000, 5300000, ["好莱坞资源不能一次性作价 → 改里程碑释放股权（M1–M5）",
    "技术不一次性入股 → 改长期许可 + 优先认购权",
    "Remark AI 兼客户供应商角色 → 须双向隔离条款"], size=9.5, gap=500000)
head_rule(s, 6300000, 3700000, 5300000, "品牌与主体建议", color=LIME)
rect(s, 6300000, 4120000, 5322800, 1250000, fill=WHITE)
tb(s, 6480000, 4260000, 5000000, 1050000, "合资品牌：WAVE MOON Entertainment Inc.（波月影业）\n账号主体：合资体（海外）持有 YouTube／TikTok／Instagram\n国内运营：成都实体承接商品与线下结算\nRemark AI 定位：技术供应商 + 渠道引荐方，不作品牌方", size=9.5, color=INK, spacing=1.55)
callout(s, M, 5050000, 5400000, 700000, "知识库结论", "Eric 的记忆与知识库全域检索，Remark AI 从未出现——首次进入决策语境，无历史合作记录可印证。", TEAL)
footer(s, "来源：公开检索（2026-12-13）；remark.ai 官网与报道；Eric 知识库全域检索（2026-12-13）。")

# ============================== S12 李源三重身份 ==============================
s = slide_base("03 IDENTITY", "李源的三重身份与关联交易防火墙", "12")
ids = [("AHL 技术思路辅助", "Eric 内部决策口径：非常驻、不担任 CTO、不主导工程、阶段性到场跟进。", "投入按「辅助型／阶段性」预期，不按全职创始团队估。", TEAL),
       ("AHL 外部技术首席顾问", "2026-08-10 起：顾问费另算以避免关联交易；另有乐山试点联络函待跟进。", "与 Remark AI 关系必须书面切割，互不转化资源。", GOLD),
       ("AHL 对外「CTO」", "叙述版人物设定（华科 AI 博士／10 年+ AI 研发／上海市 AI 行业协会专家）。", "仅限对外叙述，不得作为内部事实依据；技术能力仍按 B 级处理。", CORAL)]
for i,(ttl,body,imp,ac) in enumerate(ids):
    x = M + i*3700000
    rect(s, x, 1560000, 3550000, 2100000, fill=WHITE)
    rect(s, x, 1560000, 3550000, 38100, fill=ac)
    tb(s, x+220000, 1740000, 3100000, 300000, ttl, size=11, color=INK, bold=True, font=DISP, spacing=1.1)
    tb(s, x+220000, 2120000, 3100000, 800000, body, size=9, color=GRAY, spacing=1.4)
    rect(s, x+220000, 3000000, 3100000, 6350, fill=LGRAY)
    tb(s, x+220000, 3120000, 3100000, 450000, imp, size=9, color=ac, bold=True, spacing=1.4)
head_rule(s, M, 3900000, 10972800, "四条硬性安排（可直接写进协议）", color=TEAL)
arr = [("01","关联交易防火墙","三份协议分别签、分别定价、成果归属分别约定；互不引用、互不担保、互不抵扣"),
       ("02","技术资产三类清单","AHL 既有资产不出资、不免费，只走许可与咨询；AHL 真实数据不得进入合资体"),
       ("03","不得互相背书","AHL 材料不引 Remark AI 资源；本项目材料不引 AHL 对外叙述；第三方背书不跨项目"),
       ("04","投入度按阶段性管理","关键路径不依赖个人；技术验收须第三方可交付复现，不以口头演示为准")]
for i,(no,ttl,body) in enumerate(arr):
    x = M + (i % 2)*5500000
    y = 4300000 + (i // 2)*800000
    rect(s, x, y, 5300000, 700000, fill=WHITE)
    rect(s, x, y, 38100, 700000, fill=[TEAL,LIME,GOLD,CORAL][i])
    tb(s, x+190000, y+120000, 400000, 280000, no, size=10, color=[TEAL,LIME,GOLD,CORAL][i], bold=True, font=DISP, spacing=1.0)
    tb(s, x+620000, y+110000, 2200000, 280000, ttl, size=10, color=INK, bold=True, font=DISP, spacing=1.1)
    tb(s, x+620000, y+390000, 4500000, 290000, body, size=8, color=GRAY, spacing=1.25)
footer(s, "来源：memory/ahl-core-team.md（2026-06-22）与 2026-08 日记；计划书 v2.1 第 2.6、6.8 节。")

# ============================== S13 三方互补矩阵 ==============================
s = slide_base("04 COMPLEMENTARITY", "三方互补：缺一不可，也各有各的议价权", "13")
rows_table(s, M, 1560000, 10972800,
    [("维度", 22), ("波浪新文化", 26), ("Remark AI（待核）", 26), ("ERIC & B166ER", 26)],
    [["IP 与角色", "强：授权 IP 池 + 自有 IP", "无", "无"],
     ["全球在线分发与低成本内容产能", "弱（国内新媒体强）", "强（待核）", "中：agent 编排层"],
     ["好莱坞与北美渠道", "无", "待核（B 级）", "无"],
     ["线下场景与人群触达", "强", "无", "中（须合规）"],
     ["商品与供应链", "强", "北美零售对接（待核）", "无"],
     ["资本与股东层", "中", "待核", "强"],
     ["To B 客户关系", "中", "强（待核）", "中"]],
    rh=380000, size=9)
callout(s, M, 4700000, 10972800, 620000, "合作成立前，Eric 侧必须自己解决的三个缺口", "① 技术不可替代性：编排层做成平台无关、可插拔；② 渠道不可替代性：自建 To B 销售能力；③ 资本之外的对价：架构 + 运营体系 + 数据看板打包计价——否则你只是出资方。", CORAL)
footer(s, "来源：所附商业计划书 v2.1 第三章；波浪数据为对方口径；Remark AI 主张为 B 级证据。")

# ============================== S14 三段式结构 ==============================
s = slide_base("04 STRUCTURE", "合作方式：先服务、后股权、里程碑释放", "14")
ph = [("阶段 1｜试点 0–3 月","零股权 · 可撤销服务协议","技术按量／内容按条／代运营按 GMV","证据门未过 → 自动终止，现金封顶 ¥120 万"),
      ("阶段 2｜里程碑 3–12 月","证据门 + 里程碑股权","M1–M5 逐项核验释放；技术走长期许可","里程碑 90 天未达成 → 冻结未释放部分"),
      ("阶段 3｜12 月后","自持双轨","Track 1 自持；Track 2 北美渠道作上行期权","Track 2 连续两季未产出 → 降级为纯服务采购")]
timeline(s, M, 1600000, 10972800, ph)
head_rule(s, M, 3400000, 5300000, "证据门（60 天交齐，否则不进股权谈判）", color=CORAL)
bullets(s, M, 3820000, 5300000, ["主体与股权结构、税务居民、美元签约能力",
    "代码与模型权属、训练数据不侵权说明",
    "8.8 美元口径复现三次 + 成本分布",
    "前 10 客户与实际回款、现金跑道与优先权",
    "好莱坞书面依据（邮件／纪要／LOI）",
    "商标域名状态、E&O 保险与赔偿责任能力"], size=9, gap=330000, marker=CORAL)
head_rule(s, 6300000, 3400000, 5300000, "止损线与红线", color=TEAL)
bullets(s, 6300000, 3820000, 5300000, ["阶段 1 现金封顶 ¥120 万，Eric 侧 ≤ ¥60 万；单月支出 ≤ ¥25 万",
    "试点协议 30 天可撤销；账号与数据按投入比例分配",
    "安逸集团（国资体系）资源零进入",
    "客户资产双向隔离：Moonbug 等 To B 资料不得进自有 IP",
    "AI 生成内容全流程标识；未成年人内容双人审"], size=9, gap=330000, marker=TEAL)
footer(s, "来源：所附商业计划书 v2.1 第 6.1–6.8 节；金额均为测算假设，非承诺。")

# ============================== S15 里程碑股权 ==============================
s = slide_base("04 STRUCTURE", "里程碑股权：资源不预付，按可核验成果分次释放", "15")
rows_table(s, M, 1560000, 10972800,
    [("里程碑", 10), ("验证标准（可核验）", 44), ("释放股权", 14), ("时点", 12)],
    [["M1","主体与权属清晰：注册文件、实控人、IP／代码归属声明、商标与域名状态","5%","T+2 月"],
     ["M2","技术可复现：口径复现报告 + 角色一致性演示 + 每被采纳秒成本达标 + 连续 3 批稳定交付","5%","T+4 月"],
     ["M3","北美渠道兑现：≥1 家美国客户合同 + ≥1 笔实际回款","10%","T+8 月"],
     ["M4","好莱坞兑现：≥1 份可签 LOI／合作协议（含经济条款与时间表）","10%","T+12 月"],
     ["M5","联合孵化 IP 出成绩：① 频道达订阅门 或 ② 周边动销率 ≥30%","10%","T+18 月"],
     ["合计","—","40%","不预付"]],
    rh=400000, size=9.5)
head_rule(s, M, 4300000, 5300000, "其余两方", color=TEAL)
bullets(s, M, 4720000, 5300000, ["波浪 35%：自有 IP 排他授权 + 内容／商品／线下团队与供应链 + 少量现金",
    "Eric 25%（现金为主）：架构、运营体系、资本、个人渠道与数据资源"], size=9.5, gap=380000)
head_rule(s, 6300000, 4300000, 5300000, "现金与股权错配的补偿", color=GOLD)
bullets(s, 6300000, 4720000, 5300000, ["股权释放被推迟，现金比例须相应提高：建议 50／30／20（Eric／Remark AI／波浪）",
    "波浪线下赛事与快闪保留在原主体，与合资体签分账协议——与股权同等重要"], size=9.5, gap=380000, marker=GOLD)
footer(s, "来源：所附商业计划书 v2.1 第 6.2 节；股权与比例为建议值，待谈。")

# ============================== S16 双轨财务 ==============================
s = slide_base("05 FINANCE", "双轨财务：自持轨托底，北美轨作上行期权", "16")
rows_table(s, M, 1560000, 10972800,
    [("项目｜万元", 42), ("Y1", 12), ("Y2", 12), ("Y3", 12), ("说明", 22)],
    [["Track 1 广告与平台分成（自有 IP 线上）","30","120","380","儿童频道 CPM $2–8"],
     ["Track 1 品牌合作／商单","10","50","120","国内为主"],
     ["Track 1 周边销售（GMV，括号毛利）","40（12）","200（60）","700（210）","毛利约 30%"],
     ["Track 1 To B 内容代工服务费","60","200","420","现金流最快"],
     ["Track 1 自有 IP 授权","0","60","120","弹性最大"],
     ["Track 1 小计（不依赖 Remark AI）","140","630","1,240","—"],
     ["Track 2 北美渠道授权分成","0","150","400","依赖 Remark AI"],
     ["Track 2 北美品牌与好莱坞项目","0","80","500","依赖 Remark AI"],
     ["收入合计","140","860","2,140","—"],
     ["成本合计","230","700","1,780","—"],
     ["经营净利","−90","＋160","＋360","Y2 转正"]],
    rh=300000, size=8.5, hsize=9)
callout(s, M, 5300000, 5300000, 620000, "三句实话", "① Track 2 归零时 Y3 仍约 −210 万；② 保守情景累计 −645 万；③ 首期 6 个月 Eric 侧现金约 ¥120–150 万。", CORAL)
callout(s, 6300000, 5300000, 5322800, 620000, "结构性含义", "Plan B 要成立，必须把波浪线下赛事与商品利润以分账方式接入（+300–500 万/年），否则只是活着，不是赚钱。", LIME)
footer(s, "来源：所附商业计划书 v2.1 第 6.3 节；全部为测算假设，非任何一方承诺；Track 2 为条件性收入。")

# ============================== S17 Plan B 与三个缺口 ==============================
s = slide_base("05 INDEPENDENCE", "Plan B：没有 Remark AI，项目也能成立的最小闭环", "17")
head_rule(s, M, 1560000, 5300000, "Plan B 四步（不依赖 Remark AI）", color=TEAL)
pb = [("01","客户切入","从国内 IP 公司与景区／品牌方的 AI 内容代工切入，用项目换客户关系与案例"),
      ("02","验证","3 个自有 IP 频道跑通「概念—放量—复看」漏斗，复看率 ≥25% 才扩产"),
      ("03","收入重心","To B 服务费（现金流最快）＋商品毛利（毛利最高）＋授权（弹性最大），广告只当基本盘"),
      ("04","对外叙事","不是「AI 视频生成器」，而是「可验证、可放大、可授权的 IP 孵化与内容代工能力」")]
for i,(no,ttl,body) in enumerate(pb):
    y = 2000000 + i*900000
    rect(s, M, y, 5300000, 800000, fill=WHITE)
    rect(s, M, y, 38100, 800000, fill=TEAL)
    tb(s, M+200000, y+150000, 400000, 280000, no, size=10, color=TEAL, bold=True, font=DISP, spacing=1.0)
    tb(s, M+650000, y+140000, 1400000, 280000, ttl, size=10.5, color=INK, bold=True, font=DISP, spacing=1.0)
    tb(s, M+2150000, y+150000, 3000000, 560000, body, size=8.5, color=GRAY, spacing=1.35)
head_rule(s, 6300000, 1560000, 5300000, "Eric 侧三个不可替代缺口（不解决就只是出资方）", color=CORAL)
gaps = [("技术不可替代性","把编排层做成平台无关、任何模型可插拔，并对合资体开放——否则价值只剩钱",TEAL),
        ("渠道不可替代性","自建 To B 销售能力：从给国内 IP 公司做内容代工起步，积累可转移的客户关系",LIME),
        ("资本之外的对价","架构 + 运营体系 + 数据看板打包成可估值的投后价值，而不是日常支持",GOLD)]
for i,(ttl,body,ac) in enumerate(gaps):
    card(s, 6300000, 2000000 + i*1200000, 5322800, 1080000, ttl, body, accent=ac, tsize=10.5, bsize=9)
callout(s, M, 5560000, 10972800, 560000, "止损逻辑", "Track 2 归零仍亏 → 阶段 1 现金封顶 ¥120 万、零股权、30 天可撤销；把损失上限写进结构，而不是写进祈祷。", CORAL)
footer(s, "来源：所附商业计划书 v2.1 第 6.4、6.5 节。")

# ============================== S18 平台政策 ==============================
s = slide_base("06 POLICY", "平台政策硬约束：YouTube 已明确三类失去广告资格的内容", "18")
tb(s, M, 1420000, 10972800, 260000, "2026-07-16 合作伙伴计划澄清；2025-07 由「重复内容」更名为「非原创内容」；2026-08 报道清理约 13 万个频道。", size=9, color=GRAY, spacing=1.2)
pol = [("01","通用、重复、模板化","基于模板、变化极小、无法提供独特创意或教育价值的批量视频", CORAL),
       ("02","令人不适或操纵情绪","如摆拍的动物救援等以操纵观众情绪为目的的内容", GOLD),
       ("03","AI 人格冒充人类专家","在健康、财务、法律、政治等敏感话题上以 AI 形象充当真人专家", CORAL)]
for i,(no,ttl,body,ac) in enumerate(pol):
    x = M + i*3700000
    rect(s, x, 1800000, 3550000, 1500000, fill=WHITE)
    rect(s, x, 1800000, 3550000, 38100, fill=ac)
    tb(s, x+220000, 1980000, 400000, 280000, no, size=10, color=ac, bold=True, font=DISP, spacing=1.0)
    tb(s, x+220000, 2280000, 3100000, 300000, ttl, size=10.5, color=INK, bold=True, font=DISP, spacing=1.15)
    tb(s, x+220000, 2660000, 3100000, 560000, body, size=9, color=GRAY, spacing=1.4)
head_rule(s, M, 3500000, 10972800, "三条硬动作", color=TEAL)
act = [("01","测试与商业频道物理隔离","概念测试在独立账号与独立主体下进行，不开广告、不做商品、不进商业频道"),
       ("02","每条商业内容留「独立创意证据链」","原创脚本、角色设定、审校记录、素材来源台账、修改留痕——这是应对审核与申诉的凭证"),
       ("03","发布节奏去模板化","题材、时长、叙事结构、视觉语言不得模板复制；KPI 用人工创意占比，而不是生成量")]
for i,(no,ttl,body) in enumerate(act):
    y = 3900000 + i*620000
    rect(s, M, y, 10972800, 540000, fill=WHITE)
    rect(s, M, y, 38100, 540000, fill=[TEAL,LIME,GOLD][i])
    tb(s, M+200000, y+110000, 400000, 280000, no, size=10, color=[TEAL,LIME,GOLD][i], bold=True, font=DISP, spacing=1.0)
    tb(s, M+650000, y+100000, 2400000, 280000, ttl, size=10, color=INK, bold=True, font=DISP, spacing=1.05)
    tb(s, M+3150000, y+110000, 7600000, 300000, body, size=9, color=GRAY, spacing=1.25)
footer(s, "来源：YouTube 合作伙伴计划政策转述报道（2026-07-16 澄清、2026-08 清理数据）。规则以平台最新公示为准。")

# ============================== S19 授权 IP 核查 ==============================
s = slide_base("06 POLICY", "第一硬约束：授权 IP 合同条款核查（A1–A6）", "19")
rows_table(s, M, 1560000, 10972800,
    [("编号", 8), ("核查项", 22), ("为什么决定成败", 50), ("结论", 20)],
    [["A1","是否允许内容化改编","不允许则线上内容线只剩自有 IP 一条腿","待核查"],
     ["A2","是否允许 AI 二次创作","多数旧合同写明未经书面同意不得改编，AI 属改编范畴","待核查"],
     ["A3","是否允许合资体使用与再许可","决定合资体能否承接商业化","待核查"],
     ["A4","期限／地域／平台","是否明确包含 YouTube、TikTok、Netflix 等境外线上平台","待核查"],
     ["A5","是否允许商品化与线下活动","波浪既有业务与合资体商品线的合法基础","待核查"],
     ["A6","独家性、保护期、最惠条款","防止被授权方或他人截胡","待核查"]],
    rh=380000, size=9)
callout(s, M, 4150000, 5300000, 900000, "未完成核查前", "一切涉及授权 IP 的线上内容收入按「未确认」处理，基准情景只按自有 IP 测算。已向波浪提交脱敏版核查清单（02 号件），只需条款编号与关键句摘录。", CORAL)
head_rule(s, 6300000, 4150000, 5300000, "其他合规项（同期推进）", color=TEAL)
bullets(s, 6300000, 4560000, 5300000, ["COPPA 与 Made for Kids：不支持个性化广告，商业重心放商品与授权",
    "AI 标识：中国《人工智能生成合成内容标识办法》（2025-09-01 施行）、美国 FTC、平台标注要求",
    "E&O 保险与赔偿：To B 合同前提，是成本项不是可选项",
    "跨境税务：优先「许可 + 服务费」结构，避免分红前置"], size=8.5, gap=300000)
footer(s, "来源：所附商业计划书 v2.1 第 8 章；核查清单见 02_授权IP合同条款核查清单_提交波浪_v1.0。")

# ============================== S20 内容与商品矩阵 ==============================
s = slide_base("07 PRODUCT", "内容与商品矩阵：先验证，再放大，最后商品化", "20")
rows_table(s, M, 1560000, 10972800,
    [("品牌线", 18), ("形态", 20), ("定位", 22), ("变现路径", 26), ("前提", 14)],
    [["Panda Stories","无对白 3D 短剧 60–90 秒","幽默治愈、跨语言零门槛","广告 → 商单 → 衍生 → 授权","自有 IP"],
     ["Panda Nursery Rhymes","儿歌频道（30／60 分钟合辑）","对标 CoComelon 的复看逻辑","广告 → 授权 → 音乐／实体专辑","自有 IP"],
     ["Panda Adventures","自然／科普／环保","与 Let's Go Panda 科普基因同源","广告（家长侧）＋公益合作","自有 IP"],
     ["Panda Merchandise","商品线","角色变现","商品毛利 ＋ 授权分成","自有 IP"],
     ["授权 IP 内容线","为授权 IP 方产内容","授权关系的在线延伸","服务费 ＋ 分成 ＋ To B 报价","A1–A6 结论"],
     ["英语母语儿歌（新孵化）","英文原创 IP","英语市场第二曲线","同前","第二年启动"]],
    rh=390000, size=8.5, hsize=9)
head_rule(s, M, 4250000, 5300000, "漏斗纪律（去模板化版）", color=TEAL)
bullets(s, M, 4650000, 5300000, ["L1 概念测试：独立账号、不开广告、题材随机化，低于阈值即弃",
    "L2 放量：表现最好的 10–15% 转可发布成片，每条留独立创意证据链",
    "L3–L7：精投 → 商品化 → 线下化 → 授权 → To B 输出"], size=9, gap=330000)
callout(s, 6300000, 4250000, 5322800, 800000, "与波浪既有能力的接口", "商品线直接接波浪第 4 代写实／非遗／AI 系列与供应链；科普线接 Let's Go Panda 的机构合作资源；线下线接 100 场级赛事与快闪能力。", LIME)
callout(s, 6300000, 5150000, 5322800, 620000, "英文母语儿歌线", "第二年启动，前提是当年跑通熊猫线；它是面向英语市场的第二曲线，不与第一年抢产能。", GOLD)
footer(s, "来源：所附商业计划书 v2.1 第五、九章；波浪能力为对方口径。")

# ============================== S21 路线图 ==============================
s = slide_base("08 EXECUTION", "路线图与决策门：不达标即停或改", "21")
timeline(s, M, 1560000, 10972800, [
    ("阶段 0｜结构与协议","0–1 月","签保密与试点服务协议（零股权）；发出 15 项尽调；启动授权合同核查；公司名定稿","三方对阶段 1 条款书面一致"),
    ("阶段 1｜证据门","1–3 月","3 个测试账号与 100 条概念片；10 个 SKU 打样；8.8 美元口径复现报告；Moonbug 会面准备","证据门 60 天未交齐 → 不进股权谈判"),
    ("阶段 2｜试点收口","3–6 月","60 条可发布内容；1 单商单；To B 提案 3 份；每被采纳秒成本基线","月收入 ≥15 万或签约 ≥1 家 To B"),
    ("阶段 3｜里程碑股权","6–12 月","M1–M4 逐项核验并释放；合资主体设立；多语言；实体商品首发","任一里程碑 90 天未达成 → 冻结未释放股权"),
    ("阶段 4｜自持复制","12–24 月","第二个 IP 矩阵；模式复制给其他中国 IP 公司；Pre-A","第二个 IP 达主 IP 50% 播放"),
    ("阶段 5｜规模化","24–36 月","全球授权与发行；净利转正","Y3 净利转正；授权收入 ≥15%")])
callout(s, M, 3300000, 10972800, 700000, "三道门背后的同一逻辑", "阶段 1 用现金上限换证据，阶段 2 用股权换成果，阶段 3 用数据换规模化。每一步的退出条件先写好，谈判才不会变成情绪博弈。", TEAL)
head_rule(s, M, 4200000, 5300000, "未来 90 天动作（Eric 侧）", color=CORAL)
bullets(s, M, 4600000, 5300000, ["7 天：定公司名并启动商标检索与申请（16/35 类、9/41/42 类）",
    "3 天：发出 Remark AI 12 项反向尽调与 9 个问题",
    "14 天：出具 8.8 美元口径复现报告与成本基线",
    "30 天：与波浪谈线下与商品分账协议；核集团场景合规形式"], size=9, gap=330000, marker=CORAL)
head_rule(s, 6300000, 4200000, 5300000, "同期限 Eric 侧的技术功课", color=TEAL)
bullets(s, 6300000, 4600000, 5300000, ["14 天：出《技术资产三类清单》（AHL 既有／本项目新建／第三方许可）",
    "14 天：与李源签《防火墙备忘录》（切割、互相披露、分别定价）",
    "60 天：编排层改造成平台无关可插拔",
    "30 天：Moonbug 会面边界与 5 页能力说明"], size=9, gap=330000)
footer(s, "来源：所附商业计划书 v2.1 第 13、16 章；门限为建议值。")

# ============================== S22 KPI 与融资 ==============================
s = slide_base("08 EXECUTION", "KPI 看板与资金节奏：成本口径与变现资格同管", "22")
rows_table(s, M, 1560000, 5400000,
    [("指标", 46), ("Y1", 18), ("Y2", 18), ("Y3", 18)],
    [["可发布成片／年","120","400","800"],
     ["概念测试条数（独立账号）","400","600","800"],
     ["单条成片综合成本","≤¥800","≤¥700","≤¥600"],
     ["每被采纳秒成本","≤¥15","≤¥12","≤¥10"],
     ["独立创意证据链完整率","100%","100%","100%"],
     ["频道订阅（累计）","30 万","120 万","400 万"],
     ["复看率（儿歌线）","≥25%","≥30%","≥35%"],
     ["周边动销率","≥30%","≥45%","≥60%"],
     ["To B 签约客户数","2","5","10"],
     ["收入（万元）","140","860","2,140"]],
    rh=330000, size=8.5, hsize=9)
head_rule(s, 6300000, 1560000, 5300000, "资金节奏", color=TEAL)
rows_table(s, 6300000, 2000000, 5322800,
    [("阶段", 22), ("金额", 20), ("用途", 58)],
    [["阶段 1 试点","¥120 万","技术按量＋内容按条＋代运营按 GMV；三方按 2:3:5 分担（Eric 侧最大）"],
     ["筹备（并行）","¥80 万","主体设立与商标、授权合同核查、法务与保险"],
     ["阶段 2","600 万","内容生产与团队 55%｜商品备货与供应链 20%｜渠道与品牌 10%｜合规法务保险 10%｜预备金 5%"],
     ["无股权现金流","—","To B 内容代工服务费在阶段 1 即可产生，是不靠股权也有的收益"]],
    rh=560000, size=8.5, hsize=9)
callout(s, M, 5250000, 10972800, 620000, "第一阶段现金封顶 ¥120 万，Eric 侧 ≤ ¥60 万", "封顶的意义不是省钱，是把试错变成可承受的学费：证据不成立时，损失是有上限的，而不是无底洞。", CORAL)
footer(s, "来源：所附商业计划书 v2.1 第 6.4、7、11、12 章；KPI 与金额为建议目标。")

# ============================== S23 风险 ==============================
s = slide_base("09 RISK", "风险登记册（精选 8 条）：每一条都有触发信号与责任人", "23")
rows_table(s, M, 1560000, 10972800,
    [("#", 5), ("风险", 23), ("触发信号", 25), ("缓释", 35), ("责任", 12)],
    [["1","Remark AI 主体或能力无法核验","60 天证据门未交齐","阶段 1 零股权、服务计费、自动终止","Eric"],
     ["2","授权 IP 不允许内容化／AI 二次创作／合资体使用","合同出现限制性条款","只用自有 IP 跑全线；授权内容线降为期权","波浪法务"],
     ["3","YouTube 非原创内容规则导致变现资格异常","商业频道广告资格异常","测试与商业账号隔离；证据链；去模板化","波浪"],
     ["4","成本口径误用导致预算失真","每被采纳秒成本超目标 50%","试点期先建成本基线；模型双冗余；超支降档","Remark"],
     ["5","单一 IP 依赖","6 个月无内容过 50 万播放","第二题材线并行，同一管线摊薄","波浪"],
     ["6","关联交易与资产混同","协议互相援引；技术资产清单缺项","三份协议独立签、分别定价；强制披露；审计权","Eric"],
     ["7","投入度预期落差（内部记录为阶段性）","关键路径依赖个人；持续延期","里程碑与证据门；验收须第三方复现；关键岗位设 B 角","Eric"],
     ["8","To B 保险与赔偿责任","客户合同要求 E&O 条款","出单方投保；无保险则加价或声明排除","Remark"]],
    rh=380000, size=8.5, hsize=9)
callout(s, M, 5150000, 10972800, 620000, "还有 6 条在完整文件里", "儿童内容合规（COPPA／Made for Kids）、AI 标识与版权、跨境资金与税务、安逸集团资源零进入、客户资产与自有 IP 互污、商品供应链与质量——完整 14 条见计划书第十七章。", TEAL)
footer(s, "来源：所附商业计划书 v2.1 第十七章；责任分工为建议值。")

# ============================== S24 口径与下一步 ==============================
s = slide_base("10 NEXT", "口径声明与下一步：五件事，按顺序做", "24")
head_rule(s, M, 1560000, 5300000, "口径声明", color=TEAL)
bullets(s, M, 2000000, 5300000, ["财务数字均为测算假设，非任何一方承诺",
    "公开数据一律标 as-of（数据所属期），附数据新鲜度登记表",
    "证据分 A／B／C 三级；结论只建在 A 级与已签字 B 级之上",
    "未定的价格、额度、周期一律写「待定」或「未确认」，不写「预计」",
    "安逸集团（国资体系）资源零进入本项目"], size=9.5, gap=400000)
head_rule(s, 6300000, 1560000, 5300000, "下一步（五件事，按顺序）", color=CORAL)
nx = [("01","7 天","定公司名 WAVE MOON，启动商标检索与申请"),
      ("02","3 天","发出 Remark AI 12 项反向尽调与 9 个问题"),
      ("03","14 天","出具 8.8 美元口径复现报告与成本基线"),
      ("04","14 天","出《技术资产三类清单》与《防火墙备忘录》"),
      ("05","30 天","与波浪谈线下与商品分账协议；核集团场景合规形式")]
for i,(no,when,what) in enumerate(nx):
    y = 2000000 + i*700000
    rect(s, 6300000, y, 5322800, 600000, fill=WHITE)
    rect(s, 6300000, y, 38100, 600000, fill=CORAL)
    tb(s, 6180000, y+150000, 500000, 280000, no, size=10, color=CORAL, bold=True, font=DISP, spacing=1.0)
    tb(s, 6700000, y+160000, 700000, 280000, when, size=9.5, color=TEAL, bold=True, font=DISP, spacing=1.0)
    tb(s, 7480000, y+150000, 4050000, 320000, what, size=9.5, color=INK, spacing=1.2)
callout(s, M, 4750000, 5300000, 700000, "交付包（桌面同名文件夹）", "商业计划书 v2.1（25 页）｜合作速览 v2.1（3 页）｜给李博士的 9 个问题（2 页）｜技术资产三类清单（6 页）｜授权 IP 合同条款核查清单（5 页）", TEAL)
callout(s, M, 5550000, 10972800, 500000, "一句话", "这件事值得做，但值得做的前提是：先跑通一个 IP，再谈股权；先证明渠道，再作价资源；先立防火墙，再谈长期。", LIME)
footer(s, "编制：ERIC & B166ER｜2026-12-13｜v2.1 讨论稿（未定版）｜数据与条款以各文件所附来源与登记表为准。")

prs.save(OUT)
print("SAVED", OUT, "slides", len(prs.slides.__iter__.__self__._sldIdLst))
# 几何碰撞检查：同一页内，两个文本框的估算底边越过对方顶边且水平重叠
for i in range(len(BOXES)):
    pg, x1, y1, w1, b1, t1 = BOXES[i]
    for j in range(i+1, len(BOXES)):
        pg2, x2, y2, w2, b2, t2 = BOXES[j]
        if pg2 != pg: continue
        if y1 > 6300000 or y2 > 6300000:
            continue
        if b1 > y2 + 120000 and b2 > y1 + 120000:
            hx = min(x1+w1, x2+w2) - max(x1, x2)
            if hx > 300000:
                COLLIDE.append((pg, t1, t2, int(min(b1,y2+b2)-max(y1,y2))))
SAFE_BOTTOM = 6250000  # 页脚文字带以下不计
for pg, x, y, w, b, t in BOXES:
    if b > SAFE_BOTTOM and y < 6300000:
        COLLIDE.append((pg, t, "BELOW-SAFE-AREA", b))
with open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\collisions_report.txt", "w", encoding="utf-8") as fh:
    if COLLIDE:
        fh.write("=== %d collisions ===\n" % len(COLLIDE))
        for pg, a, b, d in COLLIDE:
            fh.write("p%-4s %-26s <-> %-26s  %d\n" % (pg, a, b, d))
    else:
        fh.write("COLLIDE: none\n")
if COLLIDE:
    print("COLLISIONS", len(COLLIDE))
else:
    print("COLLIDE: none")
with open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\overflow_report.txt", "w", encoding="utf-8") as fh2:
    if OVERFLOW:
        fh2.write("=== %d potential overflows ===\n" % len(OVERFLOW))
        for pg, txt, need, given in OVERFLOW:
            fh2.write("p%-4s need %7d given %7d  %s\n" % (pg, need, given, txt))
    else:
        fh2.write("OVERFLOW: none")
print("SAVED+QA done")

