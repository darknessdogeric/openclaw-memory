# -*- coding: utf-8 -*-
"""安逸集团 AI 能力平台内部商业计划书测算表 v1.0"""
import os, re
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

OUT = r"D:\产业发展部\项目\集团企业级AI平台\安逸集团AI能力平台_内部商业计划书测算表_v1.0_2026-12-08.xlsx"

H1 = Font(name="微软雅黑", size=12, bold=True, color="FFFFFF")
H2 = Font(name="微软雅黑", size=10, bold=True)
BOD = Font(name="微软雅黑", size=9)
NOTE = Font(name="微软雅黑", size=8, color="666666")
FILL_H = PatternFill("solid", fgColor="8C1D18")
FILL_S = PatternFill("solid", fgColor="EFE3CC")
BD = Border(*[Side(style="thin", color="C9BFA8")] * 4)
WRAP = Alignment(wrap_text=True, vertical="top")
CEN = Alignment(horizontal="center", vertical="center", wrap_text=True)

# ---------- 参数与定价模式 ----------
COST_AIP = 0.07            # 变动成本（元/AIP，估算）
PRICE_INT = 0.15           # 内部结算价
PRICE_PARTNER = 0.30       # 合作方价
PRICE_ECO = 0.25           # 生态价
COMMISSION = 0.15          # 生态抽佣
QUOTA_BASE = 150.0         # 包价含年配额（万 AIP）
BASE_FEE = 9.0             # 包价（万元/年）

# 年度流量（万 AIP）
YEARS = [2027, 2028, 2029, 2030, 2031, 2032]
INT_FREE = {2027: 400, 2028: 900, 2029: 1400, 2030: 1800, 2031: 2100, 2032: 2400}
INT_PAID = {2027: 0, 2028: 200, 2029: 600, 2030: 1100, 2031: 1600, 2032: 2100}
EXT_PAID = {2027: 0, 2028: 300, 2029: 1200, 2030: 2600, 2031: 4200, 2032: 6000}
CAPEX = {2027: 80}
OPEX = {2027: 43, 2028: 45, 2029: 47, 2030: 49, 2031: 51, 2032: 53}


def ext_rev(u):
    return BASE_FEE + max(0.0, u - QUOTA_BASE) * PRICE_PARTNER


def int_rev(u):
    return u * PRICE_INT


def row(y):
    invest = CAPEX.get(y, 0) + OPEX[y]
    ext = ext_rev(EXT_PAID[y])
    intc = int_rev(INT_PAID[y])
    return dict(invest=invest, ext=ext, intc=intc, total=ext + intc, net=ext + intc - invest)


R = {y: row(y) for y in YEARS}
wb = Workbook()


def sheet(name, title, note=None):
    ws = wb.create_sheet(name)
    ws["A1"] = title
    ws["A1"].font = H1
    ws["A1"].fill = FILL_H
    ws.merge_cells("A1:H1")
    ws.row_dimensions[1].height = 22
    r = 2
    if note:
        ws["A2"] = note
        ws["A2"].font = NOTE
        ws["A2"].alignment = WRAP
        ws.merge_cells("A2:H2")
        ws.row_dimensions[2].height = 32
        r = 3
    ws.freeze_panes = "A%d" % (r + 1)
    return ws, r


def table(ws, r, headers, rows, widths=None):
    for i, h in enumerate(headers, 1):
        c = ws.cell(row=r, column=i, value=h)
        c.font = H2
        c.fill = FILL_S
        c.border = BD
        c.alignment = CEN
    for row_ in rows:
        r += 1
        for i, v in enumerate(row_, 1):
            if isinstance(v, str) and re.fullmatch(r'-?\d+(\.\d+)?', v.strip()):
                v = float(v.strip())
            c = ws.cell(row=r, column=i, value=v)
            c.font = BOD
            c.border = BD
            c.alignment = WRAP
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w
    return r + 2


def note(ws, r, txt):
    ws["A%d" % r] = txt
    ws["A%d" % r].font = NOTE
    ws["A%d" % r].alignment = WRAP
    ws.merge_cells("A%d:H%d" % (r, r))
    return r + 2

# __P2__