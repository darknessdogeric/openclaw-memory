# -*- coding: utf-8 -*-
"""make_xinhua_map.py — 新化文印现象信息图生成器（单一 HTML 源 · 两版输出 · 三层质检）

用途：把「一个贫困县靠手艺人做出全国 70% 图文快印市场」这个现象，
      解读成一套可迁移的产业组织方式，并落到酒店业的启示。
版式：9:16 (1080x1920) / 3:4 (1080x1440)，2x 高清。
纪律：模板零 % 格式化 → 用 @@TOKEN@@ + .replace()
"""
import io, sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(r"D:\产业发展部", "行业观点", "新化文印现象")
os.makedirs(OUT, exist_ok=True)

CW, CH = 1080, 1980
VARIANTS = {
    "9x16": dict(page=(1080, 1920), scale=0.96970, ox=16, oy=0),
    "3x4":  dict(page=(1080, 1440), scale=0.72727, ox=147, oy=0),
}

def catmull(pts):
    d = "M" + " L".join(["%.1f,%.1f" % p for p in pts[:2]])
    p0 = pts[0]
    for i in range(len(pts) - 1):
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6.0, p1[1] + (p2[1] - p0[1]) / 6.0)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6.0, p2[1] - (p3[1] - p1[1]) / 6.0)
        d += " C%.1f,%.1f %.1f,%.1f %.1f,%.1f" % (c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
        p0 = p1
    return d

PX = {1978: 84.0, 1988: 260.3, 1996: 400.5, 2006: 576.8, 2016: 753.0, 2026: 930.0}
PV = {1978: 2, 1988: 8, 1996: 30, 2006: 56, 2016: 78, 2026: 94}
Y0, Y1 = 170.0, 26.0
def yv(v):
    return Y0 - (v / 100.0) * (Y0 - Y1)
PTS = [(PX[y], yv(PV[y])) for y in sorted(PX)]
PATH = catmull(PTS)
AREA = PATH + " L930,170 L84,170 Z"

YEARS = [(1978, 84, "start"), (1990, 295.5, "mid"), (2000, 471.8, "mid"),
         (2010, 648.0, "mid"), (2020, 824.3, "mid"), (2026, 930.0, "end")]

SVG = """<svg viewBox="0 0 964 208" width="964" height="208" xmlns="http://www.w3.org/2000/svg">
<path d="__AREA__" fill="#E3CE9B" fill-opacity="0.55"/>
<path d="__PATH__" fill="none" stroke="#A6761B" stroke-width="3.2" stroke-linecap="round"/>
<line x1="84" y1="26" x2="84" y2="170" stroke="#D8CFBB" stroke-width="1.2"/>
<line x1="84" y1="170" x2="944" y2="170" stroke="#D8CFBB" stroke-width="1.2"/>
__YEARS__
__MARKS__
<text x="86" y="192" font-size="12.5" fill="#9A8F7F" font-family="Microsoft YaHei,sans-serif">纵轴＝相对覆盖率（趋势示意，非实测序列）</text>
</svg>"""

yv_ = []
for yr, x, anch in YEARS:
    yv_.append('<text x="%s" y="188" font-size="13" fill="#8A7F6F" text-anchor="%s" font-family="Segoe UI,Arial">%s</text>' % (x, anch, yr))
YEARS_SVG = "\n".join(yv_)

MARKS = [
    (84, yv(2), "1"),
    (400.5, yv(30), "2"),
    (753.0, yv(78), "3"),
]
mk = []
for cx, cy, t in MARKS:
    mk.append('<circle cx="%.1f" cy="%.1f" r="11" fill="#A6761B"/>' % (cx, cy))
    mk.append('<text x="%.1f" y="%.1f" font-size="13" font-weight="700" fill="#FFFFFF" text-anchor="middle" font-family="Segoe UI,Arial">%s</text>' % (cx, cy + 4.6, t))
MARKS_SVG = "\n".join(mk)
SVG = SVG.replace("__AREA__", AREA).replace("__PATH__", PATH).replace("__YEARS__", YEARS_SVG).replace("__MARKS__", MARKS_SVG)
TPL = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
*{margin:0;padding:0;box-sizing:border-box}
html,body{background:#EFE9DC}
body{width:@@PW@@px;height:@@PH@@px;overflow:hidden;position:relative;
 background:
  radial-gradient(1200px 900px at 50% 40%, rgba(166,118,27,.07), transparent 62%),
  linear-gradient(180deg,#F6F2E9 0%,#EFE9DC 55%,#F3EEE4 100%);}
.canvas{position:absolute;left:@@OX@@px;top:@@OY@@px;width:1080px;height:1980px;
 transform:scale(@@SCALE@@);transform-origin:top left;
 background:
  radial-gradient(1100px 820px at 50% 38%, rgba(166,118,27,.08), transparent 64%),
  linear-gradient(180deg,#FFFFFF 0%,#FBF8F2 46%,#F7F2E9 100%);
 box-shadow:0 0 0 1px #E2D9C8;}
.pad{position:absolute;left:56px;width:968px}
.mono{font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif}
.cjk{font-family:"Microsoft YaHei","DengXian","PingFang SC",sans-serif}

/* header */
.kicker{top:46px;display:flex;align-items:center;gap:14px}
.kicker .dot{width:9px;height:9px;background:#A6761B;border-radius:2px;transform:rotate(45deg)}
.kicker .t{font-size:20px;letter-spacing:3px;color:#8A5E0A;font-weight:600}
.h1{top:82px;font-size:52px;line-height:1.22;color:#221D17;font-weight:700;letter-spacing:1px}
.h1 .hl{color:#A6761B}
.lede{top:218px;font-size:19px;line-height:1.5;color:#5A5045;min-height:88px}
.rule{top:308px;height:2px;background:linear-gradient(90deg,#A6761B 0%,rgba(166,118,27,.14) 46%,rgba(166,118,27,0) 100%)}

/* block */
.bt{font-size:24px;color:#221D17;font-weight:700;letter-spacing:.5px}
.bt .num{color:#A6761B;font-family:"Segoe UI",Arial,sans-serif;margin-right:12px;font-weight:600}
.bt .sub{font-size:15.5px;color:#8A7F6F;font-weight:400;margin-left:14px;letter-spacing:0}

/* A facts */
.pill{top:366px;display:flex;gap:18px}
.pc{width:310px;height:140px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:10px;padding:16px 15px}
.pc .n{font-size:34px;color:#A6761B;font-weight:700;line-height:1.1}
.pc .n small{font-size:14px;color:#8A7F6F;font-weight:400;margin-left:5px}
.pc .b{font-size:14.5px;line-height:1.52;color:#5A5045;margin-top:8px}
.strip{top:518px;height:46px;background:linear-gradient(90deg,rgba(166,118,27,.11),rgba(166,118,27,.01));
 border-left:3px solid #A6761B;display:flex;align-items:center;padding:0 18px;
 font-size:16.5px;color:#3A3229;letter-spacing:.3px}
.strip b{color:#8A5E0A;font-weight:700}

/* B chart */
.chart{top:640px;height:214px;background:#FFFFFF;border:1px solid #E2D9C8;border-radius:10px;overflow:hidden}
.chart svg{display:block;width:964px;height:212px}
.caption{top:866px;font-size:14.5px;line-height:1.55;color:#5A5045}
.caption b{color:#8A5E0A}

/* C mechanism */
.mech{top:964px;display:flex;flex-direction:column;gap:8px}
.mrow{display:flex;align-items:flex-start;gap:11px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:8px;padding:9px 13px}
.mrow .k{flex:0 0 96px;font-size:15px;color:#8A5E0A;font-weight:700;line-height:1.5}
.mrow .v{flex:1;font-size:14.5px;line-height:1.5;color:#4A4239}
.mrow .v b{color:#221D17}

/* D hotel */
.htop{top:1256px;height:96px;background:#EEF3F5;border-left:3px solid #5E7C8C;
 padding:10px 16px;font-size:16px;line-height:1.55;color:#3F5560}
.htop b{color:#2F5A6B}
.htop .lab{color:#5E7C8C;font-weight:700;margin-right:8px}
.hlist{top:1364px;display:flex;flex-direction:column;gap:9px}
.hrow{display:flex;gap:11px;align-items:flex-start}
.hrow .n{flex:0 0 22px;width:22px;height:22px;border-radius:50%;background:#A6761B;color:#FFFFFF;
 font-size:12.5px;font-weight:700;display:flex;align-items:center;justify-content:center;margin-top:2px}
.hrow .tx{font-size:15px;line-height:1.55;color:#4A4239;flex:1}
.hrow .tx b{color:#221D17}

/* E bottom pair */
.duo{top:1535px;display:flex;gap:20px}
.dcol{width:474px;height:186px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:8px;padding:13px 16px}
.dcol h3{font-size:17.5px;color:#221D17;font-weight:700;margin-bottom:7px}
.dcol h3 .t{color:#A6761B}
.dcol li{font-size:13.5px;line-height:1.5;color:#4A4239;list-style:none;padding-left:12px;position:relative}
.dcol li:before{content:"";position:absolute;left:0;top:8px;width:5px;height:5px;background:#A6761B;transform:rotate(45deg)}
.dcol p{font-size:13.5px;line-height:1.5;color:#4A4239}
.dcol .muted{color:#9A8F7F}
.dcol .q{color:#8A5E0A;font-weight:600}

/* footer */
.fin{top:1733px;border-top:2px solid #C9A45C;padding-top:13px;display:flex;gap:24px;align-items:flex-start}
.fin .c1{flex:1}
.fin .ct{font-size:18.5px;color:#221D17;font-weight:700;line-height:1.55}
.fin .ct b{color:#A6761B}
.fin .qs{font-size:15px;color:#8A7F6F;margin-top:7px;letter-spacing:.2px}
.fin .qs u{text-decoration:none;color:#8A5E0A;font-weight:700}
.foot{top:1886px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.srcline{font-size:12px;color:#9A8F7F;letter-spacing:.2px;line-height:1.45;flex:1}
.sign{font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif;font-size:15px;letter-spacing:2.6px;
 color:#8A5E0A;font-weight:600;white-space:nowrap;padding-bottom:1px}
.sign .amp{color:#B58A1E;padding:0 4px}
</style></head><body>
<div class="canvas">

  <div class="pad kicker"><span class="dot"></span><span class="t">县域产业观察 · 新化文印 · 2026</span></div>
  <div class="pad h1 cjk">一个贫困县，<br>吃下了<span class="hl">全国七成</span>的打印店</div>
  <div class="pad lede cjk">湖南娄底新化县洋溪镇，9.1 万人口，5.3 万人在做文印。它不是"低端产业"，而是一套被验证过的<b>分布式产业组织方式</b>——而这套方式，酒店业还没抄。</div>
  <div class="pad rule"></div>

  <div class="pad bt cjk" style="top:326px"><span class="num">01</span>事实<span class="sub">先确认它有多大</span></div>
  <div class="pad pill">
    <div class="pc"><div class="n mono">1200<small>亿元</small></div><div class="b cjk">文印产业年产值，占全国文印行业 70% 以上市场份额</div></div>
    <div class="pc"><div class="n mono">10<small>万家+</small></div><div class="b cjk">图文快印门店，遍布全国 32 个省、660 多座城市</div></div>
    <div class="pc"><div class="n mono">70<small>%</small></div><div class="b cjk">洋溪镇 60% 的家庭都会组装或维修二手复印机、打印机</div></div>
  </div>
  <div class="pad strip cjk">全国 30 万文印从业者中，<b>新化人占了绝大部分</b>；而这 30 万人，多数来自一个国家级贫困县</div>

  <div class="pad bt cjk" style="top:596px"><span class="num">02</span>它是怎么长出来的<span class="sub">一条 50 年的曲线</span></div>
  <div class="pad chart">__SVG__</div>
  <div class="pad caption cjk">① <b>1978</b> 邹联经从上海师傅处学会修打字机，回乡授徒；② <b>徒带徒</b> ——第一代弟子带出 500 多名徒弟，分赴全国开图文店；③ <b>2017</b> 县里成立"新印科技"，把散兵游勇组织成公司＋散户的平台。</div>

  <div class="pad bt cjk" style="top:922px"><span class="num">03</span>真正的机制<span class="sub">它赢在哪一层</span></div>
  <div class="pad mech">
    <div class="mrow"><span class="k">技艺可迁移</span><span class="v cjk">学的是<b>维修二手复印机</b>——门槛低到一台旧机器、一门手艺就能上路，不需要学历、不需要资本、不需要本地关系</span></div>
    <div class="mrow"><span class="k">组织在地缘</span><span class="v cjk">用<b>师徒制</b>代替招聘，用<b>亲缘链</b>代替市场投放——30 万从业者不是被"招"来的，是被"带"出来的，扩张成本近乎为零</span></div>
    <div class="mrow"><span class="k">需求极碎</span><span class="v cjk">打印是<b>应急、即时、本地</b>的活：谁离得近、谁修得快、谁便宜，谁就赢。碎片化需求让<b>小散门店</b>比大品牌更有优势</span></div>
    <div class="mrow"><span class="k">政府做后台</span><span class="v cjk">返乡邀约、门店免租三年、税费减免、货柜运费补贴、产业链务链长制——<b>把个体户组织成产业</b>，这层后台单靠市场长不出来</span></div>
  </div>

  <div class="pad htop cjk"><span class="lab">→ 对酒店业</span>酒店业同样存在大量<b>本地服务型、即时型、极碎片化</b>的环节（保洁、维修、布草、客用品配送、区域预订代理），也同样面临"招不到人、留不住人、养不起区域团队"的困局。</div>
  <div class="pad hlist">
    <div class="hrow"><span class="n">1</span><span class="tx cjk"><b>别只学业态，要学组织方式。</b>新化的护城河不是打印，是"师徒制＋地缘组织＋政府背书"这套<b>零成本扩张的组织能力</b>——酒店业缺的不是标准品，是能复制这套能力的人。</span></div>
    <div class="hrow"><span class="n">2</span><span class="tx cjk"><b>找那些"被大公司看不上"的市场。</b>新化的起点是修二手机器。酒店业里同样存在被连锁品牌放弃的<b>低线城市、单体老店、区域服务空白</b>——组织能力先行者可以在那里建网络。</span></div>
    <div class="hrow"><span class="n">3</span><span class="tx cjk"><b>产业链要"在地化"，不是"集中化"。</b>新化把制造、再制造、耗材、维修、门店全留在县域，就近配套。<b>酒店的区域化不是把区域公司开进写字楼，而是让供应链和服务网络长在本地。</b></span></div>
  </div>

  <div class="pad duo">
    <div class="dcol">
      <h3 class="cjk">它<span class="t">不</span>是奇迹，是<span class="t">可复制</span>的</h3>
      <ul>
        <li class="cjk">1978 年起点只有<b>一门手艺</b>，不依赖任何前沿技术</li>
        <li class="cjk">2017 年才做"公司＋散户"，此前 39 年靠地缘自组织</li>
        <li class="cjk">产值 1200 亿是<b>结果</b>，机制是<b>组织方式</b></li>
      </ul>
      <p class="cjk" style="margin-top:8px"><span class="q">可复制性检验：</span>换一个县、换一个行业，这套机制还成立吗？</p>
    </div>
    <div class="dcol">
      <h3 class="cjk">它也有<span class="t">天花板</span>与<span class="t">风险</span></h3>
      <ul>
        <li class="cjk">上游耗材与再制造仍被美日韩垄断，技术卡脖子未解</li>
        <li class="cjk">门店盈利薄，<b>本质是辛苦生意</b>，抗周期能力弱</li>
        <li class="cjk">数字办公与自助打印，<b>正在从需求端侵蚀</b>这个市场</li>
      </ul>
      <p class="cjk muted" style="margin-top:8px">机制可学，规模与赛道不可照搬</p>
    </div>
  </div>

  <div class="pad fin">
    <div class="c1">
      <div class="ct cjk">结论：新化文印不是"农民做生意"的传奇，是<b>一次县域级组织能力的胜利</b>。<br>酒店业真正的差距不在产品、不在资本，而在<b>能不能把分散的服务网络组织起来</b>。</div>
      <div class="qs cjk">自检三问：<u>① 我们的服务网络是谁在组织</u>　<u>② 扩张成本靠人力还是靠组织</u>　<u>③ 有没有一片市场我们压根没进</u></div>
    </div>
  </div>
  <div class="pad foot">
    <span class="srcline">数据来源：娄底市人民政府官网「新化文印」专页（2023）· 湖南日报「一纸文印 向新启程」（2026-08）· 经济导报「文印之都」（2018）· 新化县文印产业总结表彰会议（2023）</span>
    <span class="sign">ERIC<span class="amp">&amp;</span>B166ER</span>
  </div>

</div></body></html>"""
PROBE = """
() => {
  const R = {ov:[],out:[],clip:[],blk:[]};
  const cv = document.querySelector('.canvas');
  const cb = cv.getBoundingClientRect();
  const sc = cb.width/1080;
  const els = [...document.querySelectorAll('.pad,.pc,.strip,.step,.concl,.warn,.tbl,.pre,.dcol,.fin,.foot')];
  for (const e of els){
    const b = e.getBoundingClientRect();
    if (b.height===0 && b.width===0) continue;
    // 溢出自身
    if (e.scrollHeight - e.clientHeight > 2 && e.clientHeight>0) R.ov.push((e.className||'')+' 纵向溢出 '+(e.scrollHeight-e.clientHeight)+'px');
    if (e.scrollWidth - e.clientWidth > 2 && e.clientWidth>0) R.ov.push((e.className||'')+' 横向溢出 '+(e.scrollWidth-e.clientWidth)+'px');
    // 越出画布
    const L=(b.left-cb.left)/sc, T=(b.top-cb.top)/sc, Rr=(b.right-cb.left)/sc, B=(b.bottom-cb.top)/sc;
    if (L<-1||T<-1||Rr>1081||B>1981) R.out.push((e.className||'')+' 越出 '+Math.round(L)+','+Math.round(T)+'→'+Math.round(Rr)+','+Math.round(B));
  }
  // 块级重叠
  const blocks=[...document.querySelectorAll('.pad')].map(e=>({c:e.className,b:e.getBoundingClientRect()}));
  for(let i=1;i<blocks.length;i++){
    const a=blocks[i-1].b,b=blocks[i].b;
    const ov=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
    const oh=Math.min(a.right,b.right)-Math.max(a.left,b.left);
    if(ov>1&&oh>1) R.blk.push((blocks[i-1].c||'')+' ⨯ '+(blocks[i].c||'')+' 纵向重叠 '+Math.round(ov)+'px');
  }
  const vw=window.innerWidth, vh=window.innerHeight;
  const vb=document.body.getBoundingClientRect();
  const cc=cv.getBoundingClientRect();
  R.vp=[Math.round(cc.left-vb.left),Math.round(cc.top-vb.top),Math.round(cc.right-vb.left),Math.round(cc.bottom-vb.top)];
  R.fitOK = (cc.left-vb.left >= -1) && (cc.top-vb.top >= -1) && (cc.right-vb.left <= vw+1) && (cc.bottom-vb.top <= vh+1);
  if(!R.fitOK) R.out.push("画布超出视口 "+R.vp.join(",")+" 视口 "+vw+"x"+vh);
  R.canvas=[cv.scrollWidth,cv.scrollHeight];
  R.nText=document.querySelectorAll('.cjk').length;
  R.main=[...document.querySelectorAll('.bt')].map(e=>e.textContent.trim().slice(0,26));
  return R;
}
"""


def build(key):
    P = VARIANTS[key]
    W, H = P["page"]
    html = (TPL.replace("@@PW@@", str(W)).replace("@@PH@@", str(H))
            .replace("@@SCALE@@", str(P["scale"])).replace("@@OX@@", str(P["ox"])).replace("@@OY@@", str(P["oy"])))
    return html.replace("__SVG__", SVG)

def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"), wait_until="networkidle")
        pg.wait_for_timeout(700)
        pr = pg.evaluate(PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    hard = (len(pr["ov"]) == 0 and len(pr["out"]) == 0 and len(pr["blk"]) == 0)
    print("=== QA %s ===" % tag)
    print("  画布 scroll=%s" % pr["canvas"])
    print("  溢出自身: %d" % len(pr["ov"]))
    for o in pr["ov"]: print("     ", o)
    print("  越出画布: %d" % len(pr["out"]))
    for o in pr["out"]: print("     ", o)
    print("  块级重叠: %d" % len(pr["blk"]))
    for o in pr["blk"]: print("     ", o)
    print("  文本块 %d ｜ 版块: %s" % (pr["nText"], " | ".join(pr["main"])))
    print("  -> %s" % ("硬质检通过（L3 视觉核验待人工）" if hard else "★ 未通过"))
    return hard




if __name__ == "__main__":
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    res = {}
    for key in ["9x16", "3x4"]:
        if only and key != only: continue
        P = VARIANTS[key]; W, H = P["page"]
        wh = "2160x3840" if key == "9x16" else "2160x2880"
        stem = "新化文印现象_信息图_%s_%s_v1.0_2026-12-05" % (key, wh)
        hp = os.path.join(OUT, stem + ".html")
        pp = os.path.join(OUT, stem + ".png")
        with open(hp, "w", encoding="utf-8", newline=chr(10)) as f:
            f.write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(pp)))
        print()
    print(chr(10).join(["汇总: " + json.dumps(res, ensure_ascii=False)]))
