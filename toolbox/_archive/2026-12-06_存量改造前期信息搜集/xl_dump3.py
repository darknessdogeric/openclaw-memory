import sys
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=False)
for name in ["表6-销售费用明细表","固定资产投资（除办公用外的）","固定资产投资(办公用）"]:
    ws = wb[name]
    print("======== SHEET:", name)
    for r in range(1, min(ws.max_row,40)+1):
        vals = []
        for c in range(1, 14):
            v = ws.cell(row=r, column=c).value
            if v is not None:
                vals.append(ws.cell(row=r,column=c).coordinate + "=" + str(v).replace("\n","\\n")[:60])
        if vals:
            print(" R%02d | %s" % (r, " | ".join(vals)))