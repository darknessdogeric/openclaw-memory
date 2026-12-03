import openpyxl, sys
p = r"C:\Users\ericz\Desktop\2026.10.25 近期重点工作任务台账（资管+投资+产发）.xlsx"
wb = openpyxl.load_workbook(p, data_only=True)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("=" * 70)
    print("SHEET:", ws.title, ws.max_row, ws.max_column)
    for i, row in enumerate(ws.iter_rows(values_only=True), 1):
        cells = ["" if c is None else str(c).replace("\n", " ") for c in row]
        line = " | ".join(cells).strip(" |")
        if not line:
            continue
        if i <= 3 or "产发" in line or "12-31" in line or "12月" in line or "产业发展" in line:
            print("R%-3d %s" % (i, line[:300]))
