# -*- coding: utf-8 -*-
import sys, openpyxl
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
OUT = sys.argv[1]
wb = openpyxl.load_workbook(OUT)
ws = wb["01 基础信息与回执"]
NAVY="0A2540"; ORANGE="C26A22"
thin = Side(style="thin", color="B8C4D0")
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)
HEI="黑体"; FANG="仿宋_GB2312"
# 找到末行（签字行）
last = 4
while ws.cell(row=last, column=2).value not in (None, ""):
    last += 1
dv = DataValidation(type="list", formula1='"通用,全服填,有限服填,选填,不适用"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"E4:E{last-1}")
# 未能提供项目登记区：加下拉提示列样式与底色说明
for r in range(last+2, last+9):
    c = ws.cell(row=r, column=1)
    c.fill = PatternFill("solid", fgColor="F2F5F8")
# 加一行提示
r = last+8
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=7)
c = ws.cell(row=r, column=1)
c.value = "填写格式：信息组编号-项目名称-原因-预计可提供时间；逐项填写，一行一项"
c.font = Font(name=FANG, size=9, color="7A8896")
c.alignment = Alignment(horizontal="left", vertical="center")
wb.save(OUT)
print("OK, 末行:", last)