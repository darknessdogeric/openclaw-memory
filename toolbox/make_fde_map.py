# -*- coding: utf-8 -*-
"""make_fde_map.py — FDE 物种归属信息图生成器（单一 HTML 源 · 两版输出 · 三层质检）

用途：把「FDE 该长在哪」的行业判断做成可对外的信息图（不含任何个人/企业内部内容）。
版式：9:16 (1080x1920) / 3:4 (1080x1440)，2x 高清。
纪律：模板零 % 格式化（CSS 含大量字面 %）→ 用 @@TOKEN@@ + .replace()
"""
import io, sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点", "FDE物种归属")
os.makedirs(OUT, exist_ok=True)

CW, CH = 1080, 1980
VARIANTS = {
    "9x16": dict(page=(1080, 1920), scale=0.96970, ox=16, oy=0),
    "3x4":  dict(page=(1080, 1440), scale=0.72727, ox=147, oy=0),
}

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
.h1{top:82px;font-size:54px;line-height:1.22;color:#221D17;font-weight:700;letter-spacing:1px}
.h1 .hl{color:#A6761B}
.lede{top:226px;font-size:20px;line-height:1.55;color:#5A5045}
.rule{top:300px;height:2px;background:linear-gradient(90deg,#A6761B 0%,rgba(166,118,27,.14) 46%,rgba(166,118,27,0) 100%)}

/* block */
.bt{font-size:25px;color:#221D17;font-weight:700;letter-spacing:.5px}
.bt .num{color:#A6761B;font-family:"Segoe UI",Arial,sans-serif;margin-right:12px;font-weight:600}
.bt .sub{font-size:16px;color:#8A7F6F;font-weight:400;margin-left:14px;letter-spacing:0}

/* A pills */
.pill{top:370px;display:flex;gap:20px}
.pc{width:309px;height:152px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:10px;padding:18px 16px}
.pc .n{font-size:28px;color:#A6761B;font-weight:700;line-height:1.15}
.pc .n small{font-size:15px;color:#8A7F6F;font-weight:400;margin-left:7px}
.pc .b{font-size:15px;line-height:1.58;color:#5A5045;margin-top:10px}
.strip{top:536px;height:50px;background:linear-gradient(90deg,rgba(166,118,27,.11),rgba(166,118,27,.01));
 border-left:3px solid #A6761B;display:flex;align-items:center;padding:0 20px;
 font-size:17px;color:#3A3229;letter-spacing:.3px}
.strip b{color:#8A5E0A;font-weight:700}

/* B chain + chart */
.chain{top:650px}
.step{height:40px;display:flex;align-items:center;gap:11px;font-size:18px;color:#4A4239}
.step .n{width:22px;height:22px;border-radius:50%;border:1px solid rgba(166,118,27,.55);
 color:#8A5E0A;font-size:12px;display:flex;align-items:center;justify-content:center;flex:0 0 22px}
.step .tx{flex:1}
.step .ar{color:#B3A795;font-size:15px}
.step .last{color:#221D17;font-weight:600}
.legend{top:908px;display:flex;align-items:center;gap:26px}
.legend .lg{display:flex;align-items:center;gap:9px;font-size:14.5px;color:#5A5045}
.legend .sw{width:16px;height:12px;border-radius:2px;flex:0 0 16px}
.legend .sw.a{background:#E3CE9B;border:1px solid #C9A45C}
.legend .sw.b{background:#C9D8DE;border:1px solid #9DB4BF}
.legend .note{margin-left:auto;font-size:13px;color:#9A8F7F}
.chart{top:934px;height:224px;background:#FFFFFF;border:1px solid #E2D9C8;border-radius:10px;overflow:hidden}
.chart svg{display:block;width:964px;height:222px}
.caption{top:1166px;font-size:14.5px;line-height:1.55;color:#5A5045}
.caption b{color:#8A5E0A}

/* C table */
.tbl{top:1246px;border-collapse:collapse;width:968px;table-layout:fixed}
.tbl th{font-size:16px;color:#8A7F6F;font-weight:600;text-align:left;padding:0 12px 9px;
 border-bottom:1px solid #C9A45C}
.tbl td{font-size:16px;color:#4A4239;padding:11px 12px;border-bottom:1px solid #EDE7DA;line-height:1.45}
.tbl td.f{color:#221D17;font-weight:600;font-size:16.5px}
.tbl .risk{color:#A6553C}
.tbl tr:nth-child(even) td{background:#FBF8F2}
.concl{height:50px;display:flex;align-items:center;font-size:19px;color:#8A5E0A;font-weight:700;
 border-top:1px dashed rgba(166,118,27,.40);border-bottom:1px dashed rgba(166,118,27,.40)}
.warn{height:86px;background:#EEF3F5;border-left:3px solid #5E7C8C;
 padding:13px 18px;font-size:16px;line-height:1.58;color:#3F5560}
.warn b{color:#2F5A6B}
.warn .lab{color:#5E7C8C;font-weight:700;margin-right:8px}

/* D precedent */
.pre{top:1476px;height:152px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:8px;padding:14px 18px;font-size:15px;line-height:1.55;color:#4A4239}
.pre .k{color:#8A5E0A;font-weight:700}
.pre b{color:#221D17}

/* E two cols */
.duo{top:1684px;display:flex;gap:22px}
.dcol{width:473px;height:160px;background:#FFFFFF;border:1px solid #E2D9C8;
 border-radius:8px;padding:13px 16px}
.dcol h3{font-size:18px;color:#221D17;font-weight:700;margin-bottom:8px}
.dcol h3 .t{color:#A6761B}
.dcol li{font-size:14px;line-height:1.42;color:#4A4239;list-style:none;padding-left:12px;position:relative}
.dcol li:before{content:"";position:absolute;left:0;top:8px;width:5px;height:5px;background:#A6761B;transform:rotate(45deg)}
.dcol p{font-size:14px;line-height:1.45;color:#4A4239}
.dcol .q{color:#8A5E0A;font-weight:600}
.dcol .muted{color:#9A8F7F}

/* footer */
.fin{top:1852px;border-top:2px solid #C9A45C;padding-top:14px;display:flex;gap:26px;align-items:flex-start}
.fin .c1{flex:1}
.fin .ct{font-size:19px;color:#221D17;font-weight:700;line-height:1.55}
.fin .ct b{color:#A6761B}
.fin .qs{font-size:16px;color:#8A7F6F;margin-top:8px;letter-spacing:.2px}
.fin .qs u{text-decoration:none;color:#8A5E0A;font-weight:700}
.foot{top:1960px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px}
.srcline{font-size:12.5px;color:#9A8F7F;letter-spacing:.2px;line-height:1.45;flex:1}
.sign{font-family:"Segoe UI","Helvetica Neue",Arial,sans-serif;font-size:15px;letter-spacing:2.6px;
 color:#8A5E0A;font-weight:600;white-space:nowrap;padding-bottom:1px}
.sign .amp{color:#B58A1E;padding:0 4px}
</style></head><body>
<div class="canvas">

  <div class="pad kicker" style="top:46px"><span class="dot"></span><span class="t">产业结构判断 · FDE 物种归属 · 2026</span></div>
  <div class="pad h1 cjk" style="top:82px">FDE 这个物种<br>该<span class="hl">长在哪</span></div>
  <div class="pad lede cjk" style="top:226px">公共知识数据正在见顶，价值往垂类私域迁移。那么「驻场交付」这个角色，是继续住在 AI 公司里，还是外溢到行业里去？</div>
  <div class="pad rule" style="top:300px"></div>

  <div class="pad bt cjk" style="top:322px"><span class="num">01</span>约束<span class="sub">公共知识在见顶——不是预测，是已经发生的事</span></div>
  <div class="pad pill" style="top:368px">
    <div class="pc"><div class="n mono">2028<small>年</small></div><div class="b cjk">Epoch AI 外推：算力与电力约束下，人类文本语料约在 2028 年耗尽</div></div>
    <div class="pc"><div class="n mono">31 亿<small>美元</small></div><div class="b cjk">施耐德收购 Cognite：买的是工业数据底座，不是通用 AI</div></div>
    <div class="pc"><div class="n mono">读不懂</div><div class="b cjk">阿里云判断：企业护城河是「AI 读不懂的私有数据」</div></div>
  </div>
  <div class="pad strip cjk" style="top:520px">公共知识趋同 → 差异化只剩 AI <b>读不懂</b>的东西 → 而那些东西长在行业里，不在语料里</div>

  <div class="pad bt cjk" style="top:586px"><span class="num">02</span>从数据墙到物种归属<span class="sub">四步</span></div>
  <div class="pad chain" style="top:632px">
    <div class="step"><span class="n mono">1</span><span class="tx cjk">公共知识见顶</span><span class="ar">→</span><span class="tx cjk">模型能力趋同</span><span class="ar">→</span><span class="tx cjk">差异化来自垂类私域</span><span class="ar">→</span><span class="tx cjk">交付发生在行业现场</span></div>
  </div>
  <div class="pad concl cjk" style="top:684px">所以 FDE 的供给必然外溢：能同时进行业现场、又懂 AI 的人，不在 AI 公司的招聘池里</div>
  <div class="pad warn cjk" style="top:744px"><span class="lab">但——</span>接口不能没有甲方。AI 公司仍掌握<b>模型接口、评测标准与部署方法论</b>，行业侧 FDE 无处对接。所以准确说法不是「FDE 不该在 AI 公司」，而是<b>「FDE 不该只住在 AI 公司」</b>。</div>

  <div class="pad bt cjk" style="top:840px"><span class="num">03</span>发展曲线<span class="sub">价值在 2028 年前后完成换轨</span></div>
  <div class="pad chart" style="top:886px"><svg viewBox="0 0 964 222" width="964" height="222" xmlns="http://www.w3.org/2000/svg">
<rect x="0" y="0" width="964" height="222" fill="#FFFFFF"/>
<path d="M518.0,66.0 L518.0,66.0 L623.5,64.0 L729.0,64.0 L834.5,64.0 L940.0,64.0 L940.0,12.0 L834.5,16.0 L729.0,26.0 L623.5,40.0 L518.0,66.0 Z" fill="#DCE7EE" fill-opacity="0.85"/>
<line x1="76" y1="16" x2="76" y2="176" stroke="#D8CFBB" stroke-width="1.2"/>
<line x1="76" y1="176" x2="948" y2="176" stroke="#D8CFBB" stroke-width="1.2"/>
<line x1="518" y1="16" x2="518" y2="176" stroke="#C9A45C" stroke-width="1.2" stroke-dasharray="5 4"/>
<path d="M96.0,110.0 L201.5,92.0 C113.6,107.0 166.3,97.3 201.5,92.0 C236.7,86.7 271.8,81.7 307.0,78.0 C342.2,74.3 377.3,72.0 412.5,70.0 C447.7,68.0 482.8,67.0 518.0,66.0 C553.2,65.0 588.3,64.3 623.5,64.0 C658.7,63.7 693.8,64.0 729.0,64.0 C764.2,64.0 799.3,64.0 834.5,64.0 C869.7,64.0 922.4,64.0 940.0,64.0" fill="none" stroke="#A6761B" stroke-width="3" stroke-linecap="round"/>
<path d="M96.0,176.0 L201.5,170.0 C113.6,175.0 166.3,174.0 201.5,170.0 C236.7,166.0 271.8,161.0 307.0,152.0 C342.2,143.0 377.3,130.3 412.5,116.0 C447.7,101.7 482.8,78.7 518.0,66.0 C553.2,53.3 588.3,46.7 623.5,40.0 C658.7,33.3 693.8,30.0 729.0,26.0 C764.2,22.0 799.3,18.3 834.5,16.0 C869.7,13.7 922.4,12.7 940.0,12.0" fill="none" stroke="#3F6272" stroke-width="3" stroke-linecap="round"/>
<circle cx="518" cy="66" r="6" fill="#FFFFFF" stroke="#A6761B" stroke-width="3"/>
<text x="340" y="52" font-size="14.5" fill="#8A5E0A" font-weight="700" font-family="Microsoft YaHei,sans-serif">公共知识价值 · 趋平</text>
<text x="640" y="150" font-size="14.5" fill="#3F6272" font-weight="700" font-family="Microsoft YaHei,sans-serif">垂类私域价值 · 加速</text>
<text x="534" y="30" font-size="13" fill="#A6761B" font-weight="700" font-family="Microsoft YaHei,sans-serif">2028 交叉</text>
<text x="96" y="196" font-size="13" fill="#8A7F6F" text-anchor="middle" font-family="Segoe UI,Arial">2024</text>
<text x="307" y="196" font-size="13" fill="#8A7F6F" text-anchor="middle" font-family="Segoe UI,Arial">2026</text>
<text x="518" y="196" font-size="13" fill="#8A5E6F" font-weight="700" text-anchor="middle" font-family="Segoe UI,Arial">2028</text>
<text x="729" y="196" font-size="13" fill="#8A7F6F" text-anchor="middle" font-family="Segoe UI,Arial">2030</text>
<text x="940" y="196" font-size="13" fill="#8A7F6F" text-anchor="end" font-family="Segoe UI,Arial">2032</text>
<text x="76" y="214" font-size="12.5" fill="#9A8F7F" font-family="Microsoft YaHei,sans-serif">示意图（趋势推演，非实测数据）：纵轴为相对价值量级</text>
</svg></div>
  <div class="pad caption cjk" style="top:1120px">两条曲线的<b>交叉点就是物种迁移的时点</b>：公共知识供给趋平后，垂类私域价值加速累积——FDE 恰在这个窗口从「AI 公司的岗位」变成「行业的常设职能」。</div>

  <div class="pad bt cjk" style="top:1178px"><span class="num">04</span>三种形态<span class="sub">谁在场 · 谁定价 · 风险在哪</span></div>
  <table class="pad tbl cjk" style="top:1224px">
    <tr><th style="width:190px">形态</th><th style="width:160px">谁定义交付</th><th style="width:250px">定价权</th><th>主要风险</th></tr>
    <tr><td class="f">AI 公司内部 FDE</td><td>平台侧</td><td>原型期溢价 · 技术迭代红利</td><td class="risk">供给侧招不到复合体</td></tr>
    <tr><td class="f">行业公司常设 FDE 岗</td><td>行业侧</td><td>行业认可 · 结算以年计</td><td class="risk">退化为「会用 AI 的运营」</td></tr>
    <tr><td class="f">独立 FDE / 工作室</td><td>第三方</td><td>署名归己 · 结算以天计</td><td class="risk">行业纵深需重建</td></tr>
  </table>

  <div class="pad bt cjk" style="top:1404px"><span class="num">05</span>前例：数据科学家<span class="sub">扩散 ≠ 升级</span></div>
  <div class="pad pre cjk" style="top:1450px">2014-2020 的数据科学家是「瑞士军刀」：清洗、建模、可视化、汇报一个人全包；后来分化成懂业务的 DS / 会工程的 ML / 负责交付的 SD。2019 年媒体已在喊「2029 年岗位消失」，25 年行业元老斥为无稽之谈——现在看，<b>元老赢了：岗位确实扩散下沉，而当初那批「全能数据科学家」里，技能贬值的那批确实贬值了。</b><span class="k">判据：能不能守住「可验证的交付」，决定这个物种的定价权。</span></div>

  <div class="pad bt cjk" style="top:1602px"><span class="num">06</span>两处最容易跳过的判断</div>
  <div class="pad duo" style="top:1648px">
    <div class="dcol">
      <h3 class="cjk">稀缺的是<span class="t">复合体</span>，不是复合岗位</h3>
      <ul>
        <li class="cjk">行业语感：知道哪个指标动了就是变了，哪个只是噪声</li>
        <li class="cjk">AI 工程直觉：知道模型在哪类问题上必崩</li>
        <li class="cjk">在场推进力：需求不明时能自己往前推</li>
      </ul>
      <p class="cjk" style="margin-top:7px">纯行业人不会用 AI → 不可替代；纯 AI 人不懂业务 → 不可交付</p>
    </div>
    <div class="dcol">
      <h3 class="cjk">结算层：<span class="t">署名归谁</span></h3>
      <p class="cjk">行业侧交付，成果署名归业主方——<b class="cjk">拿到纵深，也交出署名权</b>。</p>
      <p class="cjk" style="margin-top:7px"><span class="q">你的成果，名字挂在谁后面？</span><br><span class="q">结算周期以天计，还是以年计？</span></p>
      <p class="cjk muted" style="margin-top:7px">FDE 的定价权锚在「在场即价值」，与「可交接的系统」在结构上互斥</p>
    </div>
  </div>

  <div class="pad fin" style="top:1822px">
    <div class="c1">
      <div class="ct cjk">结论：FDE 不该<b>只</b>住在 AI 公司；它会下沉到行业成为常设职能。<br>但下沉不等于升级——守住「可验证的交付」，才是这个物种的定价权。</div>
      <div class="qs cjk">选形态三问：<u>① 成果署名归谁</u>　<u>② 结算周期多长</u>　<u>③ 离开这个平台，你的东西还成立吗</u></div>
    </div>
  </div>
  <div class="pad foot" style="top:1936px">
    <span class="srcline">资料来源：Epoch AI《Will We Run Out of Data?》· Nature · 施耐德与 Cognite 交易公告 · 阿里云 2026 数博会公开演讲 · Palantir FDE 公开资料（2026-11 整理）</span>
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
    return (TPL.replace("@@PW@@", str(W)).replace("@@PH@@", str(H))
            .replace("@@SCALE@@", str(P["scale"])).replace("@@OX@@", str(P["ox"])).replace("@@OY@@", str(P["oy"])))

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
        stem = "FDE物种归属_信息图_%s_%s_v1.0_2026-11-29" % (key, wh)
        hp = os.path.join(OUT, stem + ".html")
        pp = os.path.join(OUT, stem + ".png")
        with open(hp, "w", encoding="utf-8", newline="\n") as f:
            f.write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(pp)))
        print()
    print("汇总:", json.dumps(res, ensure_ascii=False))
