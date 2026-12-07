import sys, openpyxl, re
def dump_xl(path, maxsheet=4, maxrow=60, maxcol=13, label=""):
    print("########", label, path.split("\\")[-1])
    try:
        wb = openpyxl.load_workbook(path, data_only=True)
    except Exception as e:
        print("ERR", e); return
    print("SHEETS:", wb.sheetnames)
    for ws in wb.worksheets[:maxsheet]:
        print("---- SHEET:", ws.title, ws.dimensions)
        for r in range(1, min(ws.max_row, maxrow)+1):
            vals = []
            for c in range(1, min(ws.max_column, maxcol)+1):
                v = ws.cell(row=r, column=c).value
                if v is not None:
                    s = str(v).replace("\n"," ")[:42]
                    vals.append(ws.cell(row=r,column=c).coordinate+"="+s)
            if vals:
                print("  R%02d | %s" % (r, " | ".join(vals)))

dump_xl(sys.argv[1], maxsheet=6, maxrow=45, label="管道测算")
dump_xl(sys.argv[2], maxsheet=6, maxrow=45, label="工作周报")