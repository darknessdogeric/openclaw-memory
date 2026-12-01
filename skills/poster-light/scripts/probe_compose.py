# -*- coding: utf-8 -*-
"""probe_compose.py —— 海报构图探针：量出「人物剪影是否落在光柱与地面光斑正中」
硬质检查（重叠/越界/裁切）证明不了这一点，所以把它变成可断言的量。
"""
import os

JS = """() => {
  const st=document.querySelector('.stage');
  const fig=document.querySelector('.figure');
  const beam=document.querySelector('.beam');
  const pool=document.querySelector('.pool');
  const sr=st.getBoundingClientRect();
  const fr=fig.getBoundingClientRect();
  const br=beam.getBoundingClientRect();
  const pr=pool.getBoundingClientRect();
  const cx=(fr.left+fr.right)/2;
  const bcx=(br.left+br.right)/2;
  const pcx=(pr.left+pr.right)/2;
  return {dxBeam:Math.round(cx-bcx), dxPool:Math.round(cx-pcx),
          pct:Math.round((fr.bottom-fr.top)/sr.height*100)};
}"""


def probe(html_path, height=1440, width=1080):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace(os.sep, "/"))
        pg.wait_for_timeout(400)
        d = pg.evaluate(JS)
        b.close()
    return d


if __name__ == "__main__":
    import sys
    OUT = r"D:\B166ER-openclaw\workspace\output\poster_light"
    for k, h in (("3x4", 1440), ("9x16", 1920)):
        p = os.path.join(OUT, "light_%s.html" % k)
        if os.path.exists(p):
            print(k, probe(p, h))
