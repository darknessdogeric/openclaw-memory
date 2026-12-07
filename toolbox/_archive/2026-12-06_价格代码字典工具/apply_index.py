# -*- coding: utf-8 -*-
"""Add bilingual reference sheet + fix broken E9 cell."""
import sys, json
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

out = Path(sys.argv[1])
rows  = json.load(open(sys.argv[2], encoding='utf-8'))
res   = json.load(open(sys.argv[3], encoding='utf-8'))
terms = json.load(open(sys.argv[4], encoding='utf-8'))

wb = openpyxl.load_workbook(out, data_only=False)
NAVY='0A2540'; LGREY='F2F5F8'; WHITE='FFFFFF'; HEI='黑体'; FANG='仿宋_GB2312'
thin = Side(style='thin', color='B8C4D0')
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)

ws = wb['市场代码']
if str(ws['E9'].value).strip() == 'CTG!A1':
    ws['E9'] = 'CTG'
    print('fixed E9 -> CTG')
else:
    print('E9 =', repr(ws['E9'].value))

NAME = '价格代码中英文对照总表'
if NAME in wb.sheetnames:
    del wb[NAME]
wsn = wb.create_sheet(NAME, 0)
wsn.merge_cells('A1:F1')
c = wsn['A1']; c.value = '安逸酒店集团价格代码中英文对照总表'
c.font = Font(name=HEI, size=14, bold=True, color=NAVY)
c.alignment = Alignment(horizontal='left', vertical='center')
wsn.row_dimensions[1].height = 26
wsn.merge_cells('A2:F2')
c = wsn['A2']
c.value = '中文名称按酒店行业术语标准命名，英文名称对应国际通行行业用语；市场代码列标注该价格代码所属销售渠道。'
c.font = Font(name=FANG, size=9, color='5A6B7B')
c.alignment = Alignment(horizontal='left', vertical='center')
wsn.row_dimensions[2].height = 16
hdr = ['序号','市场代码','市场代码中文名称','价格代码','代码中文名称','代码英文名称']
for i, h in enumerate(hdr, start=1):
    c = wsn.cell(3, i); c.value = h
    c.fill = PatternFill('solid', fgColor=NAVY)
    c.font = Font(name=HEI, size=9.5, bold=True, color=WHITE)
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    c.border = BORD
wsn.row_dimensions[3].height = 26
for i, w in enumerate([6, 12, 24, 14, 36, 48], start=1):
    wsn.column_dimensions[get_column_letter(i)].width = w
wsn.freeze_panes = 'A4'

seen = {}
for s, code, desc, brief, r in rows:
    if code not in seen:
        seen[code] = s
order = []
for s in wb.sheetnames:
    if s in ('市场代码', NAME):
        continue
    for code in seen:
        if seen[code] == s and code not in order:
            order.append(code)

r = 4; n = 0
for code in order:
    s = seen[code]
    cn, en = res.get(code, ('', ''))
    mc = terms.get(s, [s, s])
    vals = [n+1, s, mc[0], code, cn, en]
    for ci, v in enumerate(vals, start=1):
        c = wsn.cell(r, ci); c.value = v
        c.border = BORD
        c.font = Font(name=FANG, size=9)
        c.alignment = Alignment(vertical='center', wrap_text=(ci in (3,5,6)),
                               horizontal='center' if ci in (1,2,4) else None)
    if r % 2 == 0:
        for ci in range(1, 7):
            wsn.cell(r, ci).fill = PatternFill('solid', fgColor=LGREY)
    wsn.row_dimensions[r].height = 18
    r += 1; n += 1
print('index rows:', n)
wb.save(out)
print('SAVED', out, out.stat().st_size)