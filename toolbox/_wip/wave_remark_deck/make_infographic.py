# -*- coding: utf-8 -*-
"""信息图渲染 + 版式体检（Playwright/Chromium）
用法: python make_infographic.py <html> [out.png] [--w 1080] [--h 1920] [--scale 2]
体检项: ① 页面是否超出画布 ② 文字是否被容器裁切 ③ 文本块是否互相重叠 ④ SVG 文字是否越界
"""
import sys, os, json, argparse
sys.stdout.reconfigure(encoding="utf-8")
from playwright.sync_api import sync_playwright

CHECK_JS = r"""
() => {
  const out = {overflowY: document.documentElement.scrollHeight, overflowX: document.documentElement.scrollWidth,
               clipped: [], overlaps: [], svgOut: [], empty: [], orphan: [], gaps: [], sections: []};
  const vw = document.documentElement.clientWidth, vh = document.documentElement.clientHeight;
  // ① 越界元素
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) return;
    if (r.right > vw + 1 || r.bottom > vh + 1 || r.left < -1 || r.top < -1) {
      out.clipped.push({t: el.tagName + '.' + (el.className || ''), b: Math.round(r.bottom), r: Math.round(r.right)});
    }
  });
  // ② 文字被容器裁切（自身滚动高度大于可见高度）
  document.querySelectorAll('body *').forEach(el => {
    if (el.children.length > 0) return;
    if (el.scrollHeight > el.clientHeight + 2 && el.clientHeight > 0) {
      out.clipped.push({t: 'clip ' + el.tagName + '.' + (el.className || ''), need: el.scrollHeight, has: el.clientHeight,
                        txt: (el.textContent||'').slice(0,26)});
    }
  });
  // ③ 文本块重叠（仅取叶子文本元素，排除祖先/后代与包含关系，只报真重叠）
  const blocks = [];
  document.querySelectorAll('body *').forEach(el => {
    const own = Array.from(el.childNodes).filter(n => n.nodeType === 3 && n.textContent.trim().length > 1);
    if (!own.length) return;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return;
    blocks.push({el: el, r: r, t: (el.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 26)});
  });
  for (let i = 0; i < blocks.length; i++) for (let j = i + 1; j < blocks.length; j++) {
    const A = blocks[i], B = blocks[j];
    if (A.el.contains(B.el) || B.el.contains(A.el)) continue;
    if (A.t && B.t && (A.t.indexOf(B.t) >= 0 || B.t.indexOf(A.t) >= 0)) continue;
    const a = A.r, b = B.r;
    const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left);
    const oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
    if (ox > 3 && oy > 3) {
      out.overlaps.push({a: A.t, b: B.t, ox: Math.round(ox), oy: Math.round(oy),
                        pa: A.el.className || A.el.tagName, pb: B.el.className || B.el.tagName});
    }
  }
  // ④ SVG 文字越界
  document.querySelectorAll('svg').forEach(svg => {
    const vb = svg.viewBox.baseVal;
    svg.querySelectorAll('text, rect').forEach(t => {
      const b = t.getBBox();
      if (b.x < -2 || b.y < -2 || b.x + b.width > vb.width + 2 || b.y + b.height > vb.height + 2) {
        out.svgOut.push({txt: (t.textContent || '').slice(0, 22), x: Math.round(b.x), y: Math.round(b.y),
                         w: Math.round(b.width), h: Math.round(b.height), vw: vb.width, vh: vb.height});
      }
    });
  });
  // ⑤b 逐行检测：末行是否只剩一个字符宽（吊尾/孤字）
  document.querySelectorAll('body *').forEach(el => {
    if (el.children.length > 0) return;
    const tn = Array.from(el.childNodes).filter(n => n.nodeType === 3 && n.textContent.trim().length);
    if (!tn.length) return;
    const range = document.createRange();
    const rects = [];
    for (const n of tn) {
      range.selectNodeContents(n);
      for (const rc of range.getClientRects()) {
        if (rc.width > 0.5 && rc.height > 0.5) rects.push(rc);
      }
    }
    if (rects.length < 2) return;
    const lines = [];
    rects.forEach(rc => {
      const last = lines[lines.length - 1];
      if (last && Math.abs(rc.top - last.top) < 4) { last.w += rc.width; }
      else lines.push({top: rc.top, w: rc.width, h: rc.height});
    });
    const last = lines[lines.length - 1];
    const fs = parseFloat(getComputedStyle(el).fontSize) || 12;
    if (last.w < fs * 1.35) {
      out.orphan.push({txt: (el.textContent || '').trim().slice(-24), w: Math.round(last.w), fs: fs, n: lines.length});
    }
  });
  // ⑥ 板块高度分布（页面均匀度）
  out.sections = Array.from(document.querySelectorAll('section')).map(s => {
    const r = s.getBoundingClientRect();
    return {top: Math.round(r.top), h: Math.round(r.height), t: (s.querySelector('h2') || {}).textContent || ''};
  });
  out.gaps = [];
  for (let i = 1; i < out.sections.length; i++) {
    const prevBottom = out.sections[i-1].top + out.sections[i-1].h;
    out.gaps.push(Math.round(out.sections[i].top - prevBottom));
  }
  // ⑤ 空的图块
  document.querySelectorAll('svg rect').forEach(r => {
    if (r.getBBox().width < 1) out.empty.push('svg rect empty');
  });
  return out;
}
"""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--w", type=int, default=1080)
    ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--scale", type=int, default=2)
    a = ap.parse_args()
    out_png = a.out or os.path.splitext(a.html)[0] + ".png"
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": a.w, "height": a.h}, device_scale_factor=a.scale)
        pg = ctx.new_page()
        pg.goto("file:///" + os.path.abspath(a.html).replace("\\", "/"), wait_until="networkidle")
        pg.wait_for_timeout(1200)
        res = pg.evaluate(CHECK_JS)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": a.w, "height": a.h})
        b.close()
    rep = os.path.join(os.path.dirname(os.path.abspath(a.html)), "infographic_check.json")
    with open(rep, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("PNG:", out_png, round(os.path.getsize(out_png)/1024), "KB")
    print("page scroll:", res["overflowY"], "x", res["overflowX"], "(canvas %dx%d)" % (a.w, a.h))
    print("clipped/out-of-canvas:", len(res["clipped"]))
    print("overlaps:", len(res["overlaps"]))
    print("svg out-of-viewbox:", len(res["svgOut"]))
    for k in ("clipped", "overlaps", "svgOut"):
        for it in res[k][:12]:
            print("  ", k, it)

if __name__ == "__main__":
    main()
