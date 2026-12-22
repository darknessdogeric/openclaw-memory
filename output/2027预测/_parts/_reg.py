# -*- coding: utf-8 -*-
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r"D:\B166ER-openclaw\workspace\output\2027预测\_parts"
REG  = r"D:\B166ER-openclaw\workspace\output\2027预测\_research_B_数据新鲜度登记表.md"
PARTS = [
 ("A","part_A_需求侧.md"),("B","part_B_四川省.md"),("C","part_C_成都市.md"),
 ("D","part_D_生命周期.md"),("D2","part_D2_2027赛事核验.md"),
 ("E1","part_E1_城市批次一.md"),("E2","part_E2_城市批次二.md"),
]
def read(p):
    with open(os.path.join(BASE,p),encoding="utf-8") as f: return f.read()
def classify(a):
    a=(a or "").strip()
    if not a or a in ("-","\u2014"): return "n/a"
    if "\u672a\u67e5\u5230" in a: return "n/a"
    yrs=[int(x) for x in re.findall(r"(20\d\d)", a)]
    if not yrs:
        if ("\u73b0\u884c" in a) or ("\u65bd\u884c" in a) or ("\u6709\u6548" in a): return "OK-\u73b0\u884c\u89c4\u5219"
        return "n/a"
    if 2026 in yrs: return "OK-\u5f53\u5e74"
    if min(yrs) >= 2027: return "OK-\u672a\u6765\u671f"
    if 2025 in yrs: return "OK-\u524d\u4e00\u5e74"
    if any(y<=2025 for y in yrs): return "BG-\u8fc7\u671f"
    return "n/a"

reg=[]; missed=[]
for key,fn in PARTS:
    lines=read(fn).split("\n"); i=0
    while i < len(lines):
        ln=lines[i]
        if ln.startswith("|") and i+1 < len(lines) and re.match(r"^\|[\s\-:|]+\|\s*$", lines[i+1]):
            hdr=[c.strip() for c in ln.strip().strip("|").split("|")]
            def find(*kws):
                for j,h in enumerate(hdr):
                    for kw in kws:
                        if kw in h.lower(): return j
                return -1
            ai=find("as-of"); vi=find("\u6570\u503c","\u8868\u8ff0","\u6838\u9a8c\u7ed3\u8bba")
            li=find("\u6307\u6807","\u53e3\u5f84/\u8868\u8ff0","\u4e8b\u9879")
            city = hdr[0] if (hdr and hdr[0]=="\u57ce\u5e02") else ""
            skip_tbl = any("\u65b0\u9c9c\u5ea6\u5206\u7ea7" in h for h in hdr)
            has = (ai>=0 and vi>=0 and li>=0) and not skip_tbl
            i+=2
            while i < len(lines) and lines[i].startswith("|"):
                cells=[c.strip() for c in lines[i].strip().strip("|").split("|")]
                if has and len(cells)>max(ai,vi,li):
                    label=cells[li]; val=cells[vi]; asof=cells[ai]
                    if "\u672a\u67e5\u5230" in val:
                        missed.append((key, label[:70], asof[:50]))
                    else:
                        url=""
                        for c in cells:
                            if "http" in c:
                                url=c.split(" ")[0] if " " in c else c
                                break
                        full = (city+" · "+label) if city else label
                        reg.append((key, full[:80], val[:90], asof[:70], classify(asof), url[:120]))
                i+=1
        else:
            i+=1

rows=["# \u6570\u636e\u65b0\u9c9c\u5ea6\u767b\u8bb0\u8868 \u00b7 \u300a2027\u5e74\u9152\u5e97\u884c\u4e1a\u5168\u666f\u5206\u6790\u9884\u6d4b\u300bB \u5377\uff08\u9010\u884c\uff09","",
"**\u5224\u5b9a**\uff1a\u2713 \u5f53\u5e74\uff1das-of \u542b 2026\uff1b\u2713 \u672a\u6765\u671f\uff1bas-of \u5168\u90e8\u5e74\u4efd \u22652027\uff08\u8d5b\u671f/\u76ee\u6807\u671f/\u751f\u6548\u671f\uff09\uff1b\u2713 \u73b0\u884c\u89c4\u5219\uff1das-of \u65e0\u5177\u4f53\u5e74\u4efd\u4f46\u4e3a\u73b0\u884c\u6709\u6548\u89c4\u5219\uff1b\u25b3 \u524d\u4e00\u5e74\uff1das-of \u542b 2025\uff1b\u2717 \u8fc7\u671f\uff1das-of \u542b 2024 \u53ca\u66f4\u65e9\uff08\u987b\u5df2\u6807\u6ce8\u5e74\u4efd\uff0c\u4ec5\u4f5c\u8d8b\u52bf\u80cc\u666f\uff09\uff1bn/a\uff1a\u671f\u95f4\u65e0\u6cd5\u5224\u5b9a\u3002","",
"**\u8bf4\u660e**\uff1a\u672c\u8868\u4ec5\u7edf\u8ba1\u300c\u5df2\u53d6\u5f97\u6570\u503c\u7684\u5b9e\u6d4b\u4e8b\u5b9e\u884c\u300d\uff1b\u6807\u300c\u672a\u67e5\u5230\u300d\u7684\u884c\u4e0d\u8ba1\u5165\u4e8b\u5b9e\u6761\u76ee\uff0c\u53e6\u89c1\u6587\u672b\u300a\u672a\u67e5\u5230\u9879\u6e05\u5355\u300b\u3002","",
"| \u5206\u5377 | \u6307\u6807 | \u6570\u503c | as-of(\u6570\u636e\u6240\u5c5e\u671f) | \u65b0\u9c9c\u5ea6\u5206\u7ea7 | \u6765\u6e90URL |","|---|---|---|---|---|---|"]
for r in reg:
    rows.append("| "+" | ".join([r[0],r[1],r[2],r[3],r[4],r[5] or "\u2014"])+" |")
with open(REG,"w",encoding="utf-8") as f: f.write("\n".join(rows))
print("registry rows",len(reg),"withurl",sum(1 for r in reg if r[5]),"missed",len(missed))
from collections import Counter
print(Counter(r[4] for r in reg))
for m in missed[:8]: print("MISS:",m)
