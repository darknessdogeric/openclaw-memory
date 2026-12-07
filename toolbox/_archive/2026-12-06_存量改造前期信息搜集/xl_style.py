import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1])
ws = wb["产业发展部"]
for coord in ["B5","C5","D5","D11","D26","F26","B26","I5","B51","D51"]:
    c = ws[coord]
    print(coord, "fmt=", repr(c.number_format), "font_b=", c.font.bold, "border=", bool(c.border.left.style), "fill=", c.fill.fgColor.rgb if c.fill and c.fill.fgColor else None)