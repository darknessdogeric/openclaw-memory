# -*- coding: utf-8 -*-
import sys, os, json
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
HTML = os.path.join(D, "03_文化内容输出平台_信息图_9x16.html")
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--disable-gpu"])
    pg = b.new_context(viewport={"width":1080,"height":1920}).new_page()
    pg.goto("file:///" + HTML.replace("\\","/"), wait_until="networkidle")
    pg.wait_for_timeout(800)
    res = pg.evaluate(open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\make_infographic.py", encoding="utf-8").read().split('CHECK_JS = r"""')[1].split('"""')[0])
    b.close()
lines = []
lines.append("scroll %s clipped %d svgOut %d orphan %d overlaps %d" % (res["overflowY"], len(res["clipped"]), len(res["svgOut"]), len(res.get("orphan",[])), len(res["overlaps"])))
for o in res["overlaps"]:
    lines.append("OVERLAP [%s] x[%s] | %s  <>  %s" % (o["ox"], o["oy"], o["a"], o["b"]))
for c in res["clipped"][:20]:
    lines.append("CLIP %s" % c)
open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\overlap_report.txt","w",encoding="utf-8").write("\n".join(lines))
print("\n".join(lines))
