import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
ws = wb["产业发展部"]
print("=== G/H 列同比实际值（检查分母口径）===")
for r in [5,8,11,14,17,19,21,23,26,33,44,51]:
    lab = ws.cell(row=r, column=1).value
    print("R%02d %-14s B=%s C=%s D=%s E=%s F=%s G=%s H=%s" % (
        r, str(lab)[:14], ws.cell(r,2).value, ws.cell(r,3).value, ws.cell(r,4).value,
        ws.cell(r,5).value, ws.cell(r,6).value, ws.cell(r,7).value, ws.cell(r,8).value))