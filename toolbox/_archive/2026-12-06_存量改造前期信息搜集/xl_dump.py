import sys
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=False)
ws = wb["产业发展部"]
for r in range(1, ws.max_row+1):
    vals = []
    for c in range(1, 10):
        v = ws.cell(row=r, column=c).value
        if v is not None:
            vals.append(ws.cell(row=r,column=c).coordinate + "=" + str(v).replace("\n","\\n"))
    if vals:
        print("R%02d | %s" % (r, " | ".join(vals)))
    else:
        print("R%02d | (empty)" % r)