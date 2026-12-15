# -*- coding: utf-8 -*-
"""修掉分析报告里最后一处孤字行：改写文案 → 重新生成 docx → 写排版属性 → 渲染复检"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
PY = r"C:\Users\ericz\python-sdk\python3.13.2\python.exe"
md = glob.glob(os.path.join(D, "05_*.md"))[0]
dx = glob.glob(os.path.join(D, "05_*.docx"))[0]
t = io.open(md, encoding="utf-8").read()
old = "主账号注册方案、数据不跨境方案"
new = "主账号注册在项目公司；数据不跨境"
print("old found:", old in t)
t = t.replace(old, new)
io.open(md, "w", encoding="utf-8").write(t)
print("new present:", new in io.open(md, encoding="utf-8").read())
subprocess.run([PY, r"D:\B166ER-openclaw\workspace\toolbox\md2docx.py", md, dx], stdout=subprocess.DEVNULL)
print("docx regenerated", os.path.getsize(dx))
tmp = tempfile.mkdtemp(prefix="qa_")
shutil.copy(dx, os.path.join(tmp, "analysis.docx"))
subprocess.run([PY, r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py",
                os.path.join(tmp, "analysis.docx")], stdout=subprocess.DEVNULL)
subprocess.run([PY, r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py",
                os.path.join(tmp, "analysis.docx")])
shutil.rmtree(tmp, ignore_errors=True)
