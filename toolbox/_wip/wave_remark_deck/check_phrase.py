# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
md = glob.glob(os.path.join(D, "05_*.md"))[0]
dx = glob.glob(os.path.join(D, "05_*.docx"))[0]
t = io.open(md, encoding="utf-8").read()
print("md has old:", "主账号注册方案、数据不跨境方案" in t)
print("md has new:", "主账号注册在项目公司；数据不跨境" in t)
import docx
d = docx.Document(dx)
txt = "\n".join([p.text for p in d.paragraphs] + [c.text for tb in d.tables for r in tb.rows for c in r.cells])
print("docx has old:", "主账号注册方案" in txt)
print("docx has new:", "主账号注册在项目公司；数据不跨境" in txt)
