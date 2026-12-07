import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1])
fill_cnt = 0; att_cnt = 0; rows_tot = 0
detail = []
for ws in wb.worksheets:
    if ws.title.startswith("00") or ws.title.startswith("01"):
        continue
    colC = ws["C3"].value
    kind = "填报" if "填报内容" in str(colC) else "附件"
    n = 0
    r = 4
    while ws.cell(row=r, column=1).value is not None:
        n += 1; r += 1
    # 去掉尾部空行
    real = 0
    for rr in range(4, r):
        if ws.cell(row=rr, column=2).value not in (None, ""):
            real += 1
    rows_tot += real
    if kind == "填报": fill_cnt += 1
    else: att_cnt += 1
    detail.append((ws.title, kind, real))
    print("%-22s %-4s 行数=%d" % (ws.title, kind, real))
print("信息组合计 =", fill_cnt+att_cnt, " 表内填报类 =", fill_cnt, " 附件提供类 =", att_cnt)
print("信息项总数 =", rows_tot)