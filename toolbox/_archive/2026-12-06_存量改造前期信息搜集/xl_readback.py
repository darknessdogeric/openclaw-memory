import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], data_only=True)
ws = wb["产业发展部"]
def g(c):
    v = ws[c].value
    return v
print("=== 产业发展部 主表（重算后）===")
rows = [(5,"商品销售收入"),(6,"商品销售成本"),(7,"商品销售利润"),
        (8,"租赁收入"),(9,"租赁成本"),(10,"租赁利润"),
        (11,"列车项目收入"),(12,"列车项目成本"),(13,"列车项目利润"),
        (14,"其他业务收入"),(15,"其他业务成本"),(16,"其他业务利润"),
        (17,"业务收入合计"),(18,"业务成本合计"),(19,"业务利润合计"),
        (21,"人工成本"),(23,"业务宣传费"),(26,"差旅费"),(33,"中介机构费"),
        (39,"书报费"),(44,"信息化支出"),(46,"服务费"),(51,"管理费用合计")]
print("%-16s %14s %14s %14s %14s | %8s %8s" % ("项目","B2025","C2026小计","D1-10月","E11-12月","F2027","G同比"))
for r, name in rows:
    vals = [g(chr(66+i)+str(r)) for i in range(5)]
    def fmt(v):
        if v is None: return "-"
        if isinstance(v,(int,float)): return "%,.2f".replace("%,","{:,.2f}").format(v) if False else format(v, ",.2f")
        return str(v)
    print("%-16s %14s %14s %14s %14s | %8s %8s" % (name, fmt(vals[0]), fmt(vals[1]), fmt(vals[2]), fmt(vals[3]), fmt(vals[4]), fmt(g("G"+str(r)))))
print()
ws2 = wb["若有营业收入成本按月分解"]
print("=== 按月分解 ===")
for r in [6,7,8,9,10,11,12,13,14,15]:
    lab = ws2.cell(row=r, column=2).value
    vals = [ws2.cell(row=r, column=3+m).value for m in range(1,13)]
    def f2(v):
        if v is None: return "-"
        if isinstance(v,(int,float)): return format(v, ",.0f")
        return str(v)
    print("R%02d %-14s C=%s | %s" % (r, lab, f2(ws2.cell(row=r,column=3).value), " ".join("%9s"%f2(v) for v in vals)))
ws3 = wb["低值易耗品明细表"]
print()
print("低值易耗合计 J26 =", ws3["J26"].value)
ws7 = wb["表8-研发费用明细表"]
print("研发费用合计 C12 =", ws7["C12"].value)
ws8 = wb["表6-销售费用明细表"]
print("销售费用合计 C32 =", ws8["C32"].value)