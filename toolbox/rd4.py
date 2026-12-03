import openpyxl
for p,tag in [(r"D:\产业发展部\重要文件\一店一策_产业发展部归口填报_v1.1_20261118.xlsx","一店一策"),(r"D:\产业发展部\十五五规划\十五五规划指标测算分解表.xlsx","十五五指标")]:
    print("="*70); print("FILE:", tag, p)
    wb=openpyxl.load_workbook(p,data_only=True)
    print("SHEETS:", wb.sheetnames)
    for ws in wb.worksheets:
        print("--SHEET:", ws.title, ws.max_row, ws.max_column)
        for i,row in enumerate(ws.iter_rows(values_only=True),1):
            cells=["" if c is None else str(c).replace("\n"," / ") for c in row]
            line=" | ".join(cells).strip(" |")
            if line and i<=26: print("  R%d %s"%(i,line[:260]))
