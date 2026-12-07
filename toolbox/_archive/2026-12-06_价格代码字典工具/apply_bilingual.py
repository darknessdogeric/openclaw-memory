# -*- coding: utf-8 -*-
"""Write bilingual names back into the price-code dictionary workbook (adds columns; does not touch existing cells)."""
import sys, json, shutil, re
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

src = Path(sys.argv[1]); out = Path(sys.argv[2])
rows = json.load(open(sys.argv[3], encoding='utf-8'))
res  = json.load(open(sys.argv[4], encoding='utf-8'))
terms= json.load(open(sys.argv[5], encoding='utf-8'))

shutil.copyfile(src, out)
wb = openpyxl.load_workbook(out, data_only=False)

NAVY='0A2540'; LGREY='F2F5F8'; WHITE='FFFFFF'
HEI='黑体'; FANG='仿宋_GB2312'
thin = Side(style='thin', color='B8C4D0')
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)

def head(cell, size=9.5, bold=True, color=WHITE):
    cell.fill = PatternFill('solid', fgColor=NAVY)
    cell.font = Font(name=HEI, size=size, bold=bold, color=color)
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = BORD

def body(cell, size=9, bold=False, wrap=True, center=False):
    cell.font = Font(name=FANG, size=size, bold=bold)
    cell.alignment = Alignment(vertical='center', wrap_text=wrap,
                                horizontal='center' if center else None)
    cell.border = BORD

# ---- 建立 sheet -> [(code, desc, brief, row)] 索引 ----
idx = {}
for s, code, desc, brief, r in rows:
    idx.setdefault(s, []).append((code, desc, brief, r))

# ---- 1) 每个 sheet 追加两列 ----
report = []
for ws in wb.worksheets:
    if ws.title == '市场代码':
        continue
    if ws.title not in idx:
        continue
    # 定位表头末列（1-3 行有值的最大列）
    last = 0
    for rr in range(1, min(ws.max_row,3)+1):
        for cc in range(1, ws.max_column+1):
            if ws.cell(rr,cc).value is not None:
                last = max(last, cc)
    c_cn = last + 1
    c_en = last + 2
    # 表头行：1 或 2（依表结构）
    hr = 1 if ws.cell(1,1).value and '价格代码' not in str(ws.cell(1,1).value) else 2
    # 判断真实表头行：含『价格代码』的行
    for rr in (1,2):
        if ws.cell(rr,1).value and '价格代码' in str(ws.cell(rr,1).value):
            hr = rr; break
    hc = ws.cell(hr, c_cn); hc.value = '代码中文名称'
    head(hc)
    he = ws.cell(hr, c_en); he.value = '代码英文名称'
    head(he)
    ws.column_dimensions[get_column_letter(c_cn)].width = 34
    ws.column_dimensions[get_column_letter(c_en)].width = 46
    n = 0
    for code, desc, brief, r in idx[ws.title]:
        cn, en = res.get(code, (None, None))
        if cn is None:
            continue
        cc = ws.cell(r, c_cn); cc.value = cn
        body(cc, wrap=True)
        ce = ws.cell(r, c_en); ce.value = en
        body(ce, wrap=True)
        n += 1
    report.append((ws.title, hr, c_cn, c_en, n))

print('=== 追加列结果 ===')
for t, hr, a, b, n in report:
    print('  %-22s 表头行%d  中文列%d 英文列%d  写入%d行' % (t, hr, a, b, n))

wb.save(out)
print('SAVED', out, out.stat().st_size)