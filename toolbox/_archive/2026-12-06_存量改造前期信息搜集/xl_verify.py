import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1])
print("SHEETS:", len(wb.sheetnames))
prob = 0
for ws in wb.worksheets:
    dv = len(ws.data_validations.dataValidation)
    fp = ws.freeze_panes
    # 统计信息项数
    items = 0
    r = 4
    if ws.title[:2] in ("00",):
        continue
    while ws.cell(row=r, column=2).value not in (None, ""):
        items += 1; r += 1
    flag = ""
    if ws.title[:2] != "00" and dv == 0 and ws.title != "01 基础信息与回执" and ws.title != "18 附件清单与提交回执":
        flag = "  <== 无下拉"; prob += 1
    print("%-24s dv=%d freeze=%-6s items=%2d %s" % (ws.title, dv, str(fp), items, flag))
print()
# 检查 00 说明里声明的数字与实际一致
w = wb["00 填报说明"]
txt = "".join(str(w.cell(row=r,column=3).value or "") for r in range(1, w.max_row+1))
for key in ["17个信息组", "152个信息项", "表内填报类7组", "附件提供类10组"]:
    print(("OK  " if key in txt else "!!  ") + key)
    if key not in txt: prob += 1
print("问题数:", prob)