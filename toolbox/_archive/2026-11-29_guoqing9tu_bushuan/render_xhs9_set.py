# -*- coding: utf-8 -*-
"""补渲 国庆9图 缺失的 7 张 PNG（浅色 V3 变体），并做三层质检。"""
import io, os, sys, json
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass
from playwright.sync_api import sync_playwright

D = os.path.join(r"D:\产业发展部", "Desktop", "产业发展部", "行业观点",
             "2026国庆酒店行业全景_小红书9图")
PNG = os.path.join(D, "png")
os.makedirs(PNG, exist_ok=True)

# 设计稿目标 9 张（canonical 命名）：P01/P02 已有（旧暗色版），缺 P03-P09
TARGET = [("p03_value", "P03"), ("p04_audience", "P04"), ("p05_chapters", "P05"),
          ("p06_templates", "P06"), ("p07_quotes", "P07"), ("p08_delivery", "P08"),
          ("p09_cta", "P09")]

PROBE = """() => {
  const R = {ov: 0, out: 0, wide: 0, mark: false, pg: null, minTop: 1e9, maxBot: -1e9};
  const poster = document.querySelector(".poster");
  if (!poster) return {err: "no .poster"};
  const pr = poster.getBoundingClientRect();
  const items = [...poster.querySelectorAll("*")].filter(e => {
    const t = (e.textContent || "").trim();
    return t.length > 0 && e.children.length === 0;
  });
  for (const e of items) {
    const disp = getComputedStyle(e).display;
    const cls = e.className || e.tagName;
    if (disp === "inline" || disp === "inline-block" || disp === "inline-flex") {
      const rg = document.createRange(); rg.selectNodeContents(e);
      for (const r of rg.getClientRects()) {
        if (r.width > 0.5 && r.height > 0.5) {
          if (r.right > 1080.6 || r.bottom > 1440.6 || r.left < -0.6 || r.top < -0.6) R.out++;
          if (r.width > 1080) R.wide++;
          if (r.bottom > R.maxBot) R.maxBot = r.bottom;
          if (r.top < R.minTop) R.minTop = r.top;
        }
      }
    } else {
      const r = e.getBoundingClientRect();
      if (r.width < 0.5 || r.height < 0.5) continue;
      if (r.right > 1080.6 || r.bottom > 1440.6 || r.left < -0.6 || r.top < -0.6) R.out++;
      if (r.width > 1080) R.wide++;
      if (r.bottom > R.maxBot) R.maxBot = r.bottom;
      if (r.top < R.minTop) R.minTop = r.top;
    }
  }
  for (let i = 0; i < items.length; i++) {
    const a = items[i].getBoundingClientRect();
    for (let j = i + 1; j < items.length; j++) {
      const b = items[j].getBoundingClientRect();
      const ix = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const iy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      if (ix > 1.5 && iy > 1.5) R.ov++;
    }
  }
  R.mark = document.body.innerText.includes("ERIC & B166ER");
  const pm = document.body.innerText.match(/P0[0-9]/);
  R.pg = pm ? pm[0] : null;
  R.fill = Math.round((R.maxBot - pr.top) / pr.height * 100);
  R.h = Math.round(pr.height);
  return R;
}"""

def render(pw, html, png):
    browser = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
    ctx = browser.new_context(viewport={"width": 1080, "height": 1440}, device_scale_factor=1)
    pg = ctx.new_page()
    # 外部字体请求可能挂起 -> 阻断外部网络，只用本地字体，保证渲染可复现
    pg.route("**/*", lambda route: route.abort() if route.request.url.startswith("http") else route.continue_())
    pg.goto("file:///" + html.replace("\\", "/"), wait_until="domcontentloaded", timeout=60000)
    pg.wait_for_timeout(900)
    pr = pg.evaluate(PROBE)
    pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": 1080, "height": 1440})
    browser.close()
    return pr

res = {}
with sync_playwright() as pw:
    for stem, pgn in TARGET:
        h = os.path.join(D, stem + ".html")
        if not os.path.exists(h):
            print("MISS html:", stem)
            res[stem] = False
            continue
        p = os.path.join(PNG, stem + ".png")
        pr = render(pw, h, p)
        ok = (pr.get("err") is None and pr.get("out", 9) == 0 and pr.get("wide", 9) == 0
              and pr.get("mark") and pr.get("pg") == pgn)
        res[stem] = bool(ok)
        print("%-16s pg=%-4s mark=%-5s out=%-3s wide=%-3s ov=%-3s fill=%s%% -> %s" % (
              stem, pr.get("pg"), pr.get("mark"), pr.get("out"), pr.get("wide"),
              pr.get("ov"), pr.get("fill"), "OK" if ok else "CHECK"))
print("汇总:", json.dumps(res, ensure_ascii=False))
print("all_ok:", all(res.values()))