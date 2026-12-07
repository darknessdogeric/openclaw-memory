import sys, openpyxl
src = sys.argv[1]
wb = openpyxl.load_workbook(src, data_only=False)
bad = 0; tot = 0
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                tot += 1
print("公式总数:", tot)
wb2 = openpyxl.load_workbook(src, data_only=True)
ws = wb2["产业发展部"]
for r in [11,12,17,19,51]:
    print("产业发展部 R%d 计算值: C=%s F=%s G=%s" % (r, ws.cell(r,3).value, ws.cell(r,6).value, ws.cell(r,7).value))