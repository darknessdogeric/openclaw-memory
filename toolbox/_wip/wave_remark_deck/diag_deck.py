# -*- coding: utf-8 -*-
import sys
sys.stdout.reconfigure(encoding='utf-8')
from pptx import Presentation
p = Presentation(r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\RemarkAI_波浪新文化_合资商业计划书_v2.1_演示版_2026-12-13.pptx")
mx_w = mx_h = 0; bad = []
shapes_per = []
for i, s in enumerate(p.slides, 1):
    shapes_per.append(len(s.shapes))
    for sh in s.shapes:
        w = sh.width or 0; h = sh.height or 0
        if w > 14000000 or h > 14000000 or w <= 0 or h <= 0:
            bad.append((i, sh.name, int(w), int(h)))
        mx_w = max(mx_w, w); mx_h = max(mx_h, h)
        if sh.has_text_frame:
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    if r.font.size and r.font.size.pt > 60:
                        bad.append((i, sh.name, 'font', r.font.size.pt))
print('max w', int(mx_w), 'max h', int(mx_h))
print('shapes per slide', shapes_per)
print('total shapes', sum(shapes_per))
print('bad', bad[:20], len(bad))
