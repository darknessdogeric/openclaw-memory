import sys, zipfile, openpyxl
for label, path in [("原始", sys.argv[1]), ("填充后", sys.argv[2])]:
    z = zipfile.ZipFile(path)
    names = z.namelist()
    sheets = [n for n in names if "worksheets/sheet" in n]
    print("%-6s zip=%d  worksheets=%d  size=%d" % (label, len(names), len(sheets), __import__("os").path.getsize(path)))
    wb = openpyxl.load_workbook(path)
    print("   sheets:", wb.sheetnames)
    ws = wb["产业发展部"]
    print("   合并单元格数:", len(ws.merged_cells.ranges), "| 冻结:", ws.freeze_panes, "| 列宽A:", ws.column_dimensions["A"].width)
    print("   D11 fmt:", ws["D11"].number_format[:30], "| F51 bold:", ws["F51"].font.bold)