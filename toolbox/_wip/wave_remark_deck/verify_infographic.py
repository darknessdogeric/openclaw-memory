# -*- coding: utf-8 -*-
import sys, os, struct
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
PNG = os.path.join(D, "03_文化内容输出平台_信息图_9x16.png")
b = open(PNG, "rb").read(33); print("PNG", struct.unpack(">II", b[16:24]), round(os.path.getsize(PNG)/1024), "KB")
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    br = pw.chromium.launch(args=["--disable-gpu"])
    pg = br.new_context(viewport={"width": 1080, "height": 1920}).new_page()
    pg.goto("file:///" + os.path.join(D, "03_文化内容输出平台_信息图_9x16.html").replace("\\", "/"), wait_until="networkidle")
    txt = pg.inner_text("body")
    # 统计图形元素数量
    n_svg = pg.evaluate("document.querySelectorAll('svg').length")
    n_rect = pg.evaluate("document.querySelectorAll('svg rect, svg circle, svg polyline, svg path').length")
    br.close()
print("body text chars:", len(txt), "| svg blocks:", n_svg, "| svg shapes:", n_rect)
