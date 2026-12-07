# -*- coding: utf-8 -*-
"""make_xinhua_mindmap.py — 新化文印现象 · 思维导图生成器

版式：3:4 (1080x1440) / 9:16 (1080x1920)，2x 高清。
结构：中心节点 → 4 条主干（事实 / 机制 / 启示 / 风险）→ 每主干 4 个叶节点。
模板：toolbox/make_xinhua_mindmap_tpl.html（零 % 格式化，@@TOKEN@@ + .replace()）。
质检：L1 盒模型（溢出/越界/重叠）→ L2 视口贴合 → L3 视觉核验（人眼看缩略图）。
"""
import io, sys, os, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = os.path.join(ROOT, "toolbox", "make_xinhua_mindmap_tpl.html")
OUT = os.path.join(r"D:\产业发展部", "行业观点", "新化文印现象")
os.makedirs(OUT, exist_ok=True)

SRC = ("数据来源：娄底市人民政府官网「新化文印」专页（2023）· 湖南日报「一纸文印 向新启程」（2026-08）"
       "　·　经济导报「文印之都」（2018）　·　新化县文印产业总结表彰会议（2023）")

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
  const els = [...document.querySelectorAll(".root,.bcard,.leaf,.concl,.q,.row,.col")];
  for (const e of els){
    const b = e.getBoundingClientRect();
    if (b.height===0 && b.width===0) continue;
    if (e.scrollHeight - e.clientHeight > 2 && e.clientHeight>0) R.ov.push((e.className||"")+" 纵向溢出 "+(e.scrollHeight-e.clientHeight)+"px");
    if (e.scrollWidth - e.clientWidth > 2 && e.clientWidth>0) R.ov.push((e.className||"")+" 横向溢出 "+(e.scrollWidth-e.clientWidth)+"px");
    const L=(b.left-cb.left)/sc, T=(b.top-cb.top)/sc, Rr=(b.right-cb.left)/sc, B=(b.bottom-cb.top)/sc;
    if (L<-1||T<-1||Rr>1081||B>1981) R.out.push((e.className||"")+" 越出 "+Math.round(L)+","+Math.round(T)+"->"+Math.round(Rr)+","+Math.round(B));
  }
  const cols = [...document.querySelectorAll(".col")];
  for (const c of cols){
    const ls = [...c.querySelectorAll(".leaf")].map(e=>e.getBoundingClientRect());
    for (let i=1;i<ls.length;i++){
      const ov = Math.min(ls[i-1].bottom,ls[i].bottom)-Math.max(ls[i-1].top,ls[i].top);
      const oh = Math.min(ls[i-1].right,ls[i].right)-Math.max(ls[i-1].left,ls[i].left);
      if (ov>1&&oh>1) R.blk.push("列内叶子重叠 "+Math.round(ov)+"px");
    }
  }
  const key=[...document.querySelectorAll(".root,.concl,.row")].map(e=>({c:e.className,b:e.getBoundingClientRect()}));
  for (let i=1;i<key.length;i++){
    const a=key[i-1].b,b=key[i].b;
    const ov=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
    const oh=Math.min(a.right,b.right)-Math.max(a.left,b.left);
    if(ov>1&&oh>1) R.blk.push((key[i-1].c||"")+" x "+(key[i].c||"")+" 重叠 "+Math.round(ov)+"px");
  }
  const vw=window.innerWidth, vh=window.innerHeight;
  const vb=document.body.getBoundingClientRect();
  const cc=cv.getBoundingClientRect();
  R.vp=[Math.round(cc.left-vb.left),Math.round(cc.top-vb.top),Math.round(cc.right-vb.left),Math.round(cc.bottom-vb.top)];
  R.fitOK = (cc.left-vb.left >= -1) && (cc.top-vb.top >= -1) && (cc.right-vb.left <= vw+1) && (cc.bottom-vb.top <= vh+1);
  if(!R.fitOK) R.out.push("画布超出视口 "+R.vp.join(",")+" 视口 "+vw+"x"+vh);
  R.canvas=[cv.scrollWidth,cv.scrollHeight];
  R.nLeaf=document.querySelectorAll(".leaf").length;
  R.nBranch=document.querySelectorAll(".bcard").length;
  R.contentBottom = Math.round((document.querySelector(".concl").getBoundingClientRect().bottom - cb.top)/sc);
  R.footTop = Math.round((document.querySelector(".foot").getBoundingClientRect().top - cb.top)/sc);
  R.gapToFoot = R.footTop - R.contentBottom;
  if (R.gapToFoot < 12) R.blk.push("结论块与页脚间距仅 "+R.gapToFoot+"px（拥挤）");
  if (R.gapToFoot > 220) R.blk.push("结论块与页脚空隙 "+R.gapToFoot+"px（版式未填满）");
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
    return html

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
    print("  画布 scroll=%s ｜ 主干 %d ｜ 叶节点 %d" % (pr["canvas"], pr["nBranch"], pr["nLeaf"]))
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
        stem = "新化文印现象_思维导图_%s_%s_v1.0_2026-12-06" % (key, P["wh"])
        hp = os.path.join(OUT, stem + ".html")
        pp = os.path.join(OUT, stem + ".png")
        with open(hp, "w", encoding="utf-8", newline=chr(10)) as f:
            f.write(build(key))
        res[key] = qa(hp, W, H, pp, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(pp)))
        print()
    print("汇总:", json.dumps(res, ensure_ascii=False))