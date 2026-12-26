# -*- coding: utf-8 -*-
"""make_hoxha_ledger_map.py — 霍查四次横跳 · 盟友信用账本 · 信息图生成器（9:16 / 3:4）

版式：9:16 (1080x1920) / 3:4 (1080x1440)，2x 高清。
模板：toolbox/make_hoxha_ledger_map_tpl.html（@@TOKEN@@ + .replace()）。
质检三层：L1 盒模型 + 版块内容溢出 → L2 视口贴合与填充度 → L3 视觉核验。
"""
import io, sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "toolbox", "make_hoxha_ledger_map_tpl.html")
OUT = os.path.join("D:" + chr(92), "产业发展部", "行业观点", "霍查_盟友信用账本")
os.makedirs(OUT, exist_ok=True)

SRC = ("数据来源（as-of 2026-12）：苏阿决裂条目（1959 赫鲁晓夫访阿与发罗拉港换 12 艘 613 型潜艇与浮动船坞、1960-03 华约会索要发罗拉港、1961 苏撤专家断交、1968 退出华约）· "
       "阿尔巴尼亚社会主义人民共和国条目（1947 南共清洗阿党反南派含霍查、1948 斯大林做工作使阿独立自主）· "
       "《中共党史研究》2006 年第 4 期 范承祚口述（1949-11-23 建交、1969 柯西金过境北京、1972 中美缓和、1976 阿七大起公开攻击中国、1978-07-07 照会停援、1978-09 废除轮船公司协定、\"断！撤！停！\"、\"阿当然不会还，就只能记在账上了\"）· "
       "中国—阿尔巴尼亚关系条目（1971 联大 2758 号决议、6000 余名专家、140 余项目、1977 铁托访华、1996 总统访华、2023 互免签证、2025 贸易与奥委会合作）· "
       "1978 年中国政府照会口径（援助逾 100 亿元人民币、142 个成套项目、91 个建成投产）· "
       "《中阿援助往事》系列（1978-05 拒收近 1 亿元项目发票、法乌戴耶水电站称\"毛泽东水电站\"、2016 年前后公开出售中国供应的退役战机）")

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
  const els = [...document.querySelectorAll(".sec,.leg,.n3,.tip,.concl,.legs,.num3,.ledger,.lrow,.tips,.track,.fill")];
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
    for (const k of s.querySelectorAll(".legs,.num3,.ledger,.tips")){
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
  for (const row of document.querySelectorAll(".legs,.num3,.tips")){
    const items=[...row.children].filter(e=>e.className&&/leg|n3|tip/.test(e.className));
    for(let i=1;i<items.length;i++){
      const a=items[i-1].getBoundingClientRect(), b=items[i].getBoundingClientRect();
      const ox=Math.min(a.right,b.right)-Math.max(a.left,b.left);
      const oy=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(ox>1&&oy>1) R.blk.push("同行元素重叠 "+(items[i-1].className||"")+" / "+(items[i].className||""));
    }
  }
  for (const box of document.querySelectorAll(".leg,.n3,.tip")){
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
  R.nLeg=document.querySelectorAll(".leg").length;
  R.nN3=document.querySelectorAll(".n3").length;
  R.nRow=document.querySelectorAll(".lrow").length;
  R.nTip=document.querySelectorAll(".tip").length;
  R.secH=[...document.querySelectorAll(".sec")].map(s=>({n:(s.querySelector(".no")||{}).textContent||"?", h:Math.round(s.getBoundingClientRect().height/sc)}));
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
    print("  画布 scroll=%s ｜ 版块 %d ｜ 横跳段 %d ｜ 数字卡 %d ｜ 账本行 %d ｜ 条目 %d"
          % (pr["canvas"], pr["nSec"], pr["nLeg"], pr["nN3"], pr["nRow"], pr["nTip"]))
    print("  溢出自身: %d" % len(pr["ov"]))
    for o in pr["ov"]: print("     ", o)
    print("  越出画布: %d" % len(pr["out"]))
    for o in pr["out"]: print("     ", o)
    print("  重叠/版式: %d" % len(pr["blk"]))
    for o in pr["blk"]: print("     ", o)
    print("  版块高度: " + " ".join("%s=%d" % (x["n"], x["h"]) for x in pr["secH"]))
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
        stem = "霍查_盟友信用账本_四次横跳_信息图_%s_%s_v1.0_2026-12-26" % (key, P["wh"])
        hp = os.path.join(OUT, stem + ".html")
        pp = os.path.join(OUT, stem + ".png")
        with open(hp, "w", encoding="utf-8", newline=chr(10)) as f:
            f.write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(pp)))
        print()
    print("汇总:", json.dumps(res, ensure_ascii=False))
