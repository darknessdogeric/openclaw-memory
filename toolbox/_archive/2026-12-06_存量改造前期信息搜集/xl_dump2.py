import sys
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=False)
targets = ["低值易耗品明细表","若有营业收入成本按月分解","无形资产投资","表8-研发费用明细表"]
for name in targets:
    ws = wb[name]
    print("======== SHEET:", name, "max_row", ws.max_row)
    for r in range(1, min(ws.max_row, 40)+1):
        vals = []
        for c in range(1, min(ws.max_column, 16)+1):
            v = ws.cell(row=r, column=c).value
            if v is not None:
                vals.append(ws.cell(row=r,column=c).coordinate + "=" + str(v).replace("\n","\\n")[:90])
        if vals:
            print(" R%02d | %s" % (r, " | ".join(vals)))