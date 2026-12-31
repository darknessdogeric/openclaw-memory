# -*- coding: utf-8 -*-
"""排版体检：量字号、字重、行高、灰度、孤儿行、正文密度。

用法：
  python toolbox/typography_audit.py <html> [--json out.json] [--min-body 15]

判定口径（可调）：
  --min-body   正文字号下限（px），低于此值的非注释类文本记为「字号过小」
  --min-weight  正文字重下限
  --min-lh      正文行高下限
  --max-gray    正文最浅颜色阈值（0-255，越大越严格）
"""
import sys, json, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
from playwright.sync_api import sync_playwright

argv = sys.argv[1:]
if not argv:
    print("usage: typography_audit.py <html> [--json out.json] [--min-body 15] [--min-weight 600] [--min-lh 1.3] [--max-gray 130]")
    sys.exit(1)
src = Path(argv[0])
opt = {}
for i in range(1, len(argv) - 1):
    if argv[i].startswith("--"):
        opt[argv[i][2:]] = argv[i + 1]
MIN_BODY = float(opt.get("min-body", 15))
MIN_W = int(opt.get("min-weight", 600))
MIN_LH = float(opt.get("min-lh", 1.3))
MAX_GRAY = int(opt.get("max-gray", 130))
JSON_OUT = opt.get("json")

JS = r"""
() => {
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const seen = new Set();
  while (walker.nextNode()) {
    const t = walker.currentNode;
    const txt = (t.nodeValue || "").trim();
    if (!txt) continue;
    const el = t.parentElement;
    if (!el || seen.has(el)) continue;
    seen.add(el);
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    // 估算行数：高度 / 行高
    const lh = parseFloat(cs.lineHeight) || parseFloat(cs.fontSize) * 1.2;
    const lines = Math.max(1, Math.round(r.height / lh));
    const lastLineChars = 0; // 浏览器不直接给，交给后处理
    const inFoot = !!el.closest('.foot');
    const disp = cs.display;
    out.push({
      tag: el.tagName, cls: (el.className || "").toString().slice(0, 40), inFoot: inFoot, disp: disp,
      text: txt.slice(0, 40), len: txt.length,
      fs: Math.round(parseFloat(cs.fontSize) * 10) / 10,
      fw: parseInt(cs.fontWeight, 10) || 400,
      lh: Math.round((lh / parseFloat(cs.fontSize)) * 100) / 100,
      color: cs.color,
      lines: lines,
      h: Math.round(r.height), w: Math.round(r.width),
      maxline: Math.max.apply(null, (r.innerText || '').split(String.fromCharCode(10)).map(s => s.length))
    });
  }
  return out;
}
"""

with sync_playwright() as p:
    br = p.chromium.launch()
    pg = br.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(src.resolve().as_uri())
    pg.wait_for_timeout(400)
    items = pg.evaluate(JS)
    slack = pg.evaluate("""() => {
      const foot = document.querySelector('.foot');
      if (!foot) return null;
      const ft = foot.getBoundingClientRect().top;
      let mb = 0;
      document.querySelectorAll('body > *').forEach(e => {
        if (e === foot) return;
        const r = e.getBoundingClientRect();
        if (r.bottom > mb) mb = r.bottom;
      });
      return Math.round(ft - mb);
    }""")
    br.close()


def rgb(c):
    import re
    m = re.findall(r"[\d.]+", c or "")
    if len(m) >= 3:
        return tuple(int(float(x)) for x in m[:3])
    return (0, 0, 0)


def lum(c):
    r, g, b = rgb(c)
    return round(0.299 * r + 0.587 * g + 0.114 * b)


body = [i for i in items if not i.get("inFoot") and i["cls"].find("note") < 0 and i["cls"].find("tag") < 0]
BLOCK = [i for i in body if i.get("disp", "block").startswith("block")]
print("块级文本元素：%d" % len(BLOCK))
sizes = sorted([i["fs"] for i in body])
print("=== 排版体检 %s ===" % src.name)
if slack is not None:
    print("底部余量：%d px（可放大的空间）" % slack)
print("文本元素：%d（正文计 %d）" % (len(items), len(body)))
if sizes:
    print("正文字号：min %.1f / 中位 %.1f / max %.1f" % (sizes[0], sizes[len(sizes) // 2], sizes[-1]))

issues = []
for i in body:
    if i["fs"] < MIN_BODY:
        issues.append(("字号过小", i))
    if i["fw"] < MIN_W and i["len"] > 6:
        issues.append(("字重偏轻", i))
    # 行高只对真正的长段落判（块级 + 文本够长），行内元素不判
    if i in BLOCK and i["lh"] < MIN_LH and i["len"] >= 20:
        issues.append(("行高偏紧", i))
    if lum(i["color"]) > MAX_GRAY and i["len"] > 8:
        issues.append(("文字过浅", i))
    # 孤儿行：只对「被折行的段落」判 —— 若块内最长行本身就短，那是元信息块（署名/日期/标签），短是惯例，不判
    if i.get("disp", "").startswith("block") and i["lines"] > 1 and i["len"] < 16 and i["len"] >= 8 and i.get("maxline", 0) >= 16:
        issues.append(("短行/孤儿行", i))

if not issues:
    print("PASS：无排版问题")
else:
    print("WARN：%d 项" % len(issues))
    for kind, i in issues:
        print("  [%s] %s.%s  %.1fpx / w%s / lh%.2f / rgb%s  [%s]"
              % (kind, i["tag"], i["cls"], i["fs"], i["fw"], i["lh"], rgb(i["color"]), i["text"]))

print("\n=== 字号分布 ===")
from collections import Counter
for fs, n in sorted(Counter(sizes).items(), reverse=True):
    print("  %.1fpx × %d" % (fs, n))

if JSON_OUT:
    Path(JSON_OUT).write_text(json.dumps({"items": items, "issues": [[k, i] for k, i in issues]}, ensure_ascii=False, indent=1), encoding="utf-8")
    print("JSON ->", JSON_OUT)