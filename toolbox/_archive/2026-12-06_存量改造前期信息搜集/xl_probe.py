import sys
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=False)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("=== SHEET:", ws.title, "dims:", ws.dimensions, "max_row:", ws.max_row, "max_col:", ws.max_column)