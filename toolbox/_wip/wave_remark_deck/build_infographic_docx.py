# -*- coding: utf-8 -*-
import sys, os, struct, json
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
PNG = os.path.join(D, "03_文化内容输出平台_信息图_9x16.png")
d = open(PNG, "rb").read(33); w, h = struct.unpack(">II", d[16:24])
print("PNG", w, "x", h, round(os.path.getsize(PNG)/1024), "KB")
rep = json.load(open(os.path.join(D, "infographic_check.json"), encoding="utf-8"))
print("scroll", rep["overflowY"], "clipped", len(rep["clipped"]), "svgOut", len(rep["svgOut"]))
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
doc = docx.Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.2)
sec.top_margin = sec.bottom_margin = Cm(1.2)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run(); r.text = "文化内容输出平台：模式跑通，所有文化内容团队可接入"
r.font.size = Pt(16); r.font.bold = True
p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = p2.add_run(); r2.text = "Remark AI（李源）｜ 波浪新文化 Wave New Culture ｜ ERIC & B166ER　·　2026-12-13　·　v2.2 讨论稿（未定版）"
r2.font.size = Pt(9)
doc.add_picture(PNG, width=Cm(18.6))
doc.add_paragraph("说明：本图板块索引与数字出处见同目录 03_文化内容输出平台_信息图_说明.md；财务数字均为测算假设，非任何一方承诺。").runs[0].font.size = Pt(9)
out = os.path.join(D, "03_文化内容输出平台_信息图_嵌图版.docx")
doc.save(out)
print("DOCX", round(os.path.getsize(out)/1024), "KB")
