# -*- coding: utf-8 -*-
"""生成标准化搜集/填报表单（可下发酒店）。用法: gen_standard_survey_form.py <out.xlsx>"""
import sys
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(sys.argv[1])

NAVY = "0A2540"; NAVY2 = "16496F"; ORANGE = "C26A22"; LGREY = "F2F5F8"; WHITE="FFFFFF"
MING = "方正小标宋简体"; HEI = "黑体"; FANG = "仿宋_GB2312"

thin = Side(style="thin", color="B8C4D0")
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)

wb = openpyxl.Workbook()
wb.remove(wb.active)

def setfont(cell, name, size, bold=False, color="000000"):
    cell.font = Font(name=name, size=size, bold=bold, color=color)

def sheet_title(ws, code, name, owner, scope, how, colC):
    ws.merge_cells("A1:G1")
    c = ws["A1"]; c.value = f"{code}  {name}"
    c.alignment = Alignment(horizontal="left", vertical="center")
    setfont(c, HEI, 14, True, NAVY)
    ws.row_dimensions[1].height = 26
    ws.merge_cells("A2:G2")
    c = ws["A2"]
    c.value = f"归口：{owner}　｜　适用：{scope}　｜　填写方式：{how}"
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=False)
    setfont(c, FANG, 9, False, "5A6B7B")
    ws.row_dimensions[2].height = 16
    hdr = ["序号", "信息项", colC, "单位／格式要求", "适用性", "归口部门", "备注（数据来源、时点、无法提供原因）"]
    for i, h in enumerate(hdr, start=1):
        c = ws.cell(row=3, column=i); c.value = h
        c.fill = PatternFill("solid", fgColor=NAVY)
        setfont(c, HEI, 9.5, True, WHITE)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORD
    ws.row_dimensions[3].height = 30
    widths = [6, 30, 42, 20, 12, 15, 34]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C4"

def fill_rows(ws, rows, start=4):
    r = start
    for idx, (item, hint, unit, scope, owner, note) in enumerate(rows, start=1):
        vals = [idx, item, "", unit, scope, owner, note]
        if hint:
            vals[2] = None
        for ci, v in enumerate(vals, start=1):
            c = ws.cell(row=r, column=ci); c.value = v
            c.border = BORD
            c.alignment = Alignment(vertical="center", wrap_text=(ci in (2,4,7)))
            if ci == 1:
                c.alignment = Alignment(horizontal="center", vertical="center")
                setfont(c, FANG, 9.5)
            elif ci == 5:
                c.alignment = Alignment(horizontal="center", vertical="center")
                setfont(c, FANG, 9)
            elif ci == 2:
                setfont(c, FANG, 9.5)
            elif ci == 3:
                setfont(c, FANG, 9.5)
            else:
                setfont(c, FANG, 9)
        if r % 2 == 0:
            for ci in range(1, 8):
                ws.cell(row=r, column=ci).fill = PatternFill("solid", fgColor=LGREY)
        ws.row_dimensions[r].height = 30
        r += 1
    return r

def add_dv(ws, formula, col_letter, first, last):
    dv = DataValidation(type="list", formula1=formula, allow_blank=True, showDropDown=False)
    ws.add_data_validation(dv)
    dv.add(f"{col_letter}{first}:{col_letter}{last}")

GEN = "通用"; FS = "全服填"; LS = "有限服填"; OPT = "选填"

# ============ 00 填报说明 ============
ws = wb.create_sheet("00 填报说明")
ws.column_dimensions["A"].width = 4
ws.column_dimensions["B"].width = 26
ws.column_dimensions["C"].width = 104
ws.merge_cells("A1:C1")
c = ws["A1"]; c.value = "酒店存量改造前期信息搜集表 · 填报说明"
c.alignment = Alignment(horizontal="center", vertical="center")
setfont(c, MING, 16, True, NAVY)
ws.row_dimensions[1].height = 36

blocks = [
 ("一、适用范围",
  "本表适用于安逸酒店集团全部旗下酒店的全服务型与有限服务型物业。表内共18个信息组，按酒店业态通用项与业态专有项区分，适用性列已逐项标注："
  "「通用」为全服务、有限服务均须填报；「全服填」仅全服务型物业填报，有限服务型填「不适用」；「有限服填」仅有限服务型物业填报；「选填」视情况填报。"
  "本次搜集不以是否立项改造为前提，未列入改造计划的酒店同样填报，资料统一入库形成集团酒店资产与经营基线台账。"),
 ("二、填报与附件的界分",
  "每个信息组分两种提交方式：一是「表内填报」，在第三列直接填写；二是「附件提供」，在第三列填写「已提供／未提供」及文件名，同时把文件本体作为附件随表提交。"
  "不能以表内填报方式表达的资料（图纸、台账、合同、证书、报告），一律走附件，不要求在表内转录。"
  "全表共18个信息组，其中表内填报类7组、附件提供类11组。"),
 ("三、数值口径四要素",
  "凡填报数值，须同时具备四项要素：精确值、单位、数据时点、数据来源。缺任一项视为未提供。"
  "货币单位统一为万元并保留两位小数；面积单位统一为平方米并保留一位小数；时间统一标注至月（YYYY-MM）；"
  "近24个月经营数据以2026年1月至2026年12月为完整周期，如统计口径不同请在备注中说明起止月份。"),
 ("四、无数据与无法提供的处理",
  "不得留空。确认没有该项的填「无」；有该项但拿不到的填「未提供」，并在备注列写明原因（如资料保管在业主方、需向品牌方申请、该系统未接入、无人负责归集等），"
  "同时在「01 基础信息与填报回执」表的未能提供项目栏汇总登记。单项未提供不影响其余项的填报效力。"),
 ("五、提交要求",
  "1. 以 Excel 格式回填本表，不改动表结构、不增删行列、不调整编号；如需补充内容，请在备注列内说明。"
  "2. 每个信息组须指定一名责任人，名单填入「01 基础信息与填报回执」表。"
  "3. 附件按「19 附件清单与提交回执」表的编号命名，编号与文件名一致，便于归档。"
  "4. 图纸须提供电子版：CAD（.dwg）或高分辨率 PDF，须包含建筑平面、各层平面、客房布置与消防系统图。"),
 ("六、职责分工",
  "酒店方负责提供内部资料（资产、经营、工程、机电、消防、人员、品牌、合同等），即本表18个信息组。"
  "集团产业发展部负责本表之外的外部信息采集与整合，包括：工商与股权信息、实时房价与均价体系、多平台在线评分与评价、"
  "新媒体内容与舆情、同城分级分类竞对、市场与政策数据，以及本表全部信息的交叉校验与初步分析。"
  "酒店方无需自行完成外部检索。"),
 ("七、成果使用与保密",
  "本表所填数据用于集团存量改造策划统筹、改造标准制定、投资测算与品牌路径论证，属集团内部资料。"
  "所填数据须真实、完整、可追溯；未经同意不得对外提供。"),
]
r = 3
for title, body in blocks:
    c = ws.cell(row=r, column=2); c.value = title
    c.alignment = Alignment(vertical="top")
    setfont(c, HEI, 11, True, NAVY2)
    c = ws.cell(row=r, column=3); c.value = body
    c.alignment = Alignment(vertical="top", wrap_text=True)
    setfont(c, FANG, 10)
    ws.row_dimensions[r].height = 15 * (len(body) // 52 + 1)
    r += 1
r += 1
ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
c = ws.cell(row=r, column=2)
c.value = "编制：安逸酒店集团产业发展部　｜　版本：v1.0　｜　日期：2026年12月　｜　咨询与反馈：产业发展部"
c.alignment = Alignment(horizontal="right", vertical="center")
setfont(c, FANG, 9.5, False, "7A8896")
ws.sheet_view.showGridLines = False

wb.save(OUT)
print("SAVED", OUT, OUT.stat().st_size)