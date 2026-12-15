# -*- coding: utf-8 -*-
"""中文排版属性修正：段落启用 kinsoku（行首禁则）/ overflowPunct（标点溢出边界）/ widowControl（禁止孤行）
   —— 解决"标点或单字单独掉到下一行"的问题，而不是逐词打补丁
"""
import sys, os
sys.stdout.reconfigure(encoding="utf-8")
import docx
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

def set_flag(pPr, tag, val="1"):
    el = pPr.find(qn(tag))
    if el is None:
        el = OxmlElement(tag)
        pPr.append(el)
    el.set(qn("w:val"), val)

def fix(path):
    d = docx.Document(path)
    n = 0
    def do(par):
        nonlocal n
        pPr = par._p.get_or_add_pPr()
        set_flag(pPr, "w:kinsoku")
        set_flag(pPr, "w:overflowPunct")
        set_flag(pPr, "w:widowControl")
        set_flag(pPr, "w:autoSpaceDE")
        set_flag(pPr, "w:autoSpaceDN")
        n += 1
    for p in d.paragraphs:
        do(p)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    do(p)
    d.save(path)
    return n

D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
for f in sys.argv[1:]:
    p = os.path.join(D, f)
    if not os.path.exists(p):
        print("MISSING", f); continue
    print("%-60s paragraphs=%d" % (f[:60], fix(p)))
