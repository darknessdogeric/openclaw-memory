# -*- coding: utf-8 -*-
"""make_hoxha_map.py — 霍查 · 阿尔巴尼亚全景 · 信息图生成器（9:16）

版式：9:16 (1080x1920)，2x 高清。
模板：toolbox/make_hoxha_map_tpl.html（@@TOKEN@@ + .replace()）。
质检三层：L1 盒模型 + 版块内容溢出 → L2 视口贴合与填充度 → L3 视觉核验。
"""
import io, sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "toolbox", "make_hoxha_map_tpl.html")
OUT = os.path.join("D:" + chr(92), "产业发展部", "行业观点", "霍查与阿尔巴尼亚")
os.makedirs(OUT, exist_ok=True)

SRC = ("数据来源（as-of 2026-12）：中国—阿尔巴尼亚关系与1978年停援照会（1978-07-07 照会、07-29 公开信；驻阿尔巴尼亚大使署名文章口径）· "
       "《中共党史研究》2006年第4期 范承祚口述（1969 柯西金过境北京、1972 中美关系、1975 巴卢库访华、1978 断!撤!停!）· "
       "《上海法制报》/央视网历史《霍查家庭从辉煌走向沉沦》（1981 谢胡事件、1982 部委精简400人）· "
       "阿尔巴尼亚冷战碉堡实测统计（173,000 座、5.7 个/km²、日均 23.7 座）· "
       "中文百科：恩维尔·霍查 / 阿尔巴尼亚社会主义人民共和国 / 中国—阿尔巴尼亚关系 / 苏阿决裂 / 涅奇米叶·霍查")

VARIANTS = {
    "3x4":  dict(h=1440, page=(1080, 1440), wh="2160x2880"),
    "9x16": dict(h=1920, page=(1080, 1920), wh="2160x3840"),
}

PROBE = """
() => {
  const R = {ov:[],out:[],blk:[]};
  const cv = document.querySelector(".canvas");
  const cb = cv.getBoundingClientRect();
  const sc = cb.width/1080;
  const els = [...document.querySelectorAll(".sec,.tl .st,.n3,.gate,.cmprow,.brow,.e3,.rung,.tip,.concl,.num3,.cards,.duo,.tl,.bars,.lad,.ev,.tips,.track,.fill")];
  for (const e of els){
    const b = e.getBoundingClientRect();
    if (b.height===0 && b.width===0) continue;
    if (e.scrollHeight - e.clientHeight > 2 && e.clientHeight>0) R.ov.push((e.className||"")+" 纵向溢出 "+(e.scrollHeight-e.clientHeight)+"px");
    if (e.scrollWidth - e.clientWidth > 2 && e.clientWidth>0) R.ov.push((e.className||"")+" 横向溢出 "+(e.scrollWidth-e.clientWidth)+"px");
    const L=(b.left-cb.left)/sc, T=(b.top-cb.top)/sc, Rr=(b.right-cb.left)/sc, B=(b.bottom-cb.top)/sc;
    if (L<-1||T<-1||Rr>1081||B>1981) R.out.push((e.className||"")+" 越出 "+Math.round(L)+","+Math.round(T)+"->"+Math.round(Rr)+","+Math.round(B));
  }
  for (const s of document.querySelectorAll(".sec")){
    const sb = s.getBoundingClientRect();
    let mb = -1e9;
    for (const k of s.querySelectorAll(".num3,.tl,.bars,.duo,.lad,.ev,.tips")){
      const kb = k.getBoundingClientRect();
      if (kb.height>0 && kb.bottom>mb) mb = kb.bottom;
    }
    if (mb > sb.bottom + 2) R.blk.push("版块内容溢出 "+(s.className||"")+" " + Math.round(mb - sb.bottom) + "px");
  }
  const secs=[...document.querySelectorAll(".sec,.concl,.foot")].map(e=>({c:e.className,b:e.getBoundingClientRect()}));
  for(let i=1;i<secs.length;i++){
    const a=secs[i-1].b,b=secs[i].b;
    const ov=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
    const oh=Math.min(a.right,b.right)-Math.max(a.left,b.left);
    if(ov>1&&oh>1) R.blk.push((secs[i-1].c||"")+" x "+(secs[i].c||"")+" 重叠 "+Math.round(ov)+"px");
  }
  for (const row of document.querySelectorAll(".tl,.num3,.bars,.duo,.lad,.ev,.tips")){
    const items=[...row.children].filter(e=>e.className&&/st|n3|brow|col|rung|e3|tip/.test(e.className));
    for(let i=1;i<items.length;i++){
      const a=items[i-1].getBoundingClientRect(), b=items[i].getBoundingClientRect();
      const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left);
      const oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(ox>1&&oy>1) R.blk.push("同行元素重叠 "+(items[i-1].className||"")+" / "+(items[i].className||""));
    }
  }
  for (const box of document.querySelectorAll(".n3,.e3,.rung,.tip,.st")){
    const bb=box.getBoundingClientRect();
    for (const c of box.children){
      const cb2=c.getBoundingClientRect();
      if (cb2.height>0 && cb2.bottom>bb.bottom+1) R.blk.push("子元素超出容器 "+(box.className||"")+" > "+(c.className||""));
    }
  }
  const vw=window.innerWidth, vh=window.innerHeight;
  const vb=document.body.getBoundingClientRect();
  const cc=cv.getBoundingClientRect();
  R.fitOK = (cc.left-vb.left >= -1) && (cc.top-vb.top >= -1) && (cc.right-vb.left <= vw+1) && (cc.bottom-vb.top <= vh+1);
  if(!R.fitOK) R.out.push("画布超出视口");
  R.canvas=[cv.scrollWidth,cv.scrollHeight];
  R.nSec=document.querySelectorAll(".sec").length;
  R.nSt=document.querySelectorAll(".st").length;
  R.nN3=document.querySelectorAll(".n3").length;
  R.nRow=document.querySelectorAll(".brow").length;
  R.nRung=document.querySelectorAll(".rung").length;
  R.nEv=document.querySelectorAll(".e3").length;
  R.nTip=document.querySelectorAll(".tip").length;
  R.contentBottom = Math.round((document.querySelector(".concl").getBoundingClientRect().bottom - cb.top)/sc);
  R.footTop = Math.round((document.querySelector(".foot").getBoundingClientRect().top - cb.top)/sc);
  R.gapToFoot = R.footTop - R.contentBottom;
  if (R.gapToFoot < 10) R.blk.push("结论块与页脚间距仅 "+R.gapToFoot+"px（拥挤）");
  if (R.gapToFoot > 190) R.blk.push("结论块与页脚空隙 "+R.gapToFoot+"px（版式未填满）");
  return R;
}
"""

def build(key):
    P = VARIANTS[key]
    html = io.open(TPL, encoding="utf-8").read()
    html = html.replace("@@PH@@", str(P["page"][1])).replace("@@CH@@", str(P["h"]))
    html = html.replace("@@SRC@@", SRC)
    if P["h"] >= 1800:
        html = html.replace('<div class="canvas">', '<div class="canvas v9x16">')
    else:
        html = html.replace('<div class="canvas">', '<div class="canvas v3x4">')
        import re as _re
        html = _re.sub(r"<!--V9ONLY-->.*?<!--/V9ONLY-->", "", html, flags=_re.S)
    return html

def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace(chr(92), "/"), wait_until="networkidle")
        pg.wait_for_timeout(700)
        pr = pg.evaluate(PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    hard = (len(pr["ov"]) == 0 and len(pr["out"]) == 0 and len(pr["blk"]) == 0)
    print("=== QA %s ===" % tag)
    print("  画布 scroll=%s ｜ 版块 %d ｜ 时间轴 %d ｜ 数字卡 %d ｜ 对照行 %d ｜ 阶梯 %d ｜ 事件卡 %d ｜ 条目 %d"
          % (pr["canvas"], pr["nSec"], pr["nSt"], pr["nN3"], pr["nRow"], pr["nRung"], pr["nEv"], pr["nTip"]))
    print("  溢出自身: %d" % len(pr["ov"]))
    for o in pr["ov"]: print("     ", o)
    print("  越出画布: %d" % len(pr["out"]))
    for o in pr["out"]: print("     ", o)
    print("  重叠/版式: %d" % len(pr["blk"]))
    for o in pr["blk"]: print("     ", o)
    print("  结论块底 %d ｜ 页脚顶 %d ｜ 间距 %d" % (pr["contentBottom"], pr["footTop"], pr["gapToFoot"]))
    print("  -> %s" % ("硬质检通过（L3 视觉核验待人工）" if hard else "* 未通过"))
    return hard

if __name__ == "__main__":
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    res = {}
    for key in ["3x4", "9x16"]:
        if only and key != only: continue
        P = VARIANTS[key]; W, H = P["page"]
        stem = "霍查与阿尔巴尼亚_全景信息图_%s_%s_v1.0_2026-12-26" % (key, P["wh"])
        hp = os.path.join(OUT, stem + ".html")
        pp = os.path.join(OUT, stem + ".png")
        with open(hp, "w", encoding="utf-8", newline=chr(10)) as f:
            f.write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(pp)))
        print()
    print("汇总:", json.dumps(res, ensure_ascii=False))
