import openpyxl
p=r"D:\产业发展部\2026.10.25 近期重点工作任务台账（产发部专版）.xlsx"
wb=openpyxl.load_workbook(p,data_only=True)
for ws in wb.worksheets:
    for i,row in enumerate(ws.iter_rows(values_only=True),1):
        cells=["" if c is None else str(c).replace("\n"," / ") for c in row]
        line=" | ".join(cells).strip(" |")
        if line: print("R%d %s"%(i,line[:900]))
