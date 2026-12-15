# -*- coding: utf-8 -*-
import sys, os, glob, io
sys.stdout.reconfigure(encoding='utf-8')
import docx
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
f = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.docx'))[0]
d = docx.Document(f)
t = '\n'.join([p.text for p in d.paragraphs] + [c.text for tb in d.tables for r in tb.rows for c in r.cells])
for w in ['广\u00a0告', '动\u00a0销', '新\u00a0规', '资\u00a0格', '授\u00a0权', '联\u00a0名', '产\u00a0能']:
    print(w.replace('\u00a0','<NB>'), '->', t.count(w))
print('docx NBSP total:', t.count('\u00a0'))
