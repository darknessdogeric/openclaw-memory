# -*- coding: utf-8 -*-
import sys, openpyxl
OUT = sys.argv[1]
wb = openpyxl.load_workbook(OUT)
ws = wb["00 填报说明"]
reps = [
 ("表内共18个信息组", "表内共17个信息组"),
 ("全表共18个信息组，其中表内填报类7组、附件提供类11组。",
  "全表共17个信息组、152个信息项，其中表内填报类7组、附件提供类10组。"),
 ("即本表18个信息组。", "即本表17个信息组。"),
 ("「19 附件清单与提交回执」表", "「18 附件清单与提交回执」表"),
]
tot = 0
for r in range(1, ws.max_row+1):
    for col in (2,3):
        v = ws.cell(row=r, column=col).value
        if isinstance(v, str):
            nv = v
            for a,b in reps:
                if a in nv:
                    nv = nv.replace(a,b); tot += 1
            if nv != v:
                ws.cell(row=r, column=col).value = nv
wb.save(OUT)
print("本次替换:", tot)
wb2 = openpyxl.load_workbook(OUT)
w = wb2["00 填报说明"]
bad = 0
for r in range(1, w.max_row+1):
    for col in (2,3):
        v = w.cell(row=r, column=col).value
        if isinstance(v,str):
            if "18个信息组" in v or "11组" in v or "19 附件" in v:
                print("!! 残留 R%d: %s" % (r, v[:150])); bad += 1
print("残留检查:", "PASS" if bad==0 else "FAIL")
for r in range(1, w.max_row+1):
    v = w.cell(row=r, column=3).value
    if isinstance(v,str) and ("17个信息组" in v or "152个" in v):
        print("OK R%d: %s" % (r, v[:110]))