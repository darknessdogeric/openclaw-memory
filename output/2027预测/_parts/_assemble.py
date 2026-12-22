# -*- coding: utf-8 -*-
import os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = r"D:\B166ER-openclaw\workspace\output\2027预测\_parts"
OUT  = r"D:\B166ER-openclaw\workspace\output\2027预测\_research_B_需求区域政策生命周期.md"
REG  = r"D:\B166ER-openclaw\workspace\output\2027预测\_research_B_数据新鲜度登记表.md"
PARTS = [
 ("A","part_A_需求侧.md","A. 需求侧（全国）2026/2027","国内旅游人次与花费、入境与免签、会展、演出、赛事与展会日历、居民消费与储蓄、企业差旅预算"),
 ("B","part_B_四川省.md","B. 四川省 2026","GDP/人口与城镇化/社零/旅游/演出/铁路与高速里程及客运量/「十五五」文旅康养任务表述原文"),
 ("C","part_C_成都市.md","C. 成都市 2026","GDP与社零/接待游客与花费/入境/机场吞吐量/会展与演出/酒店管线/2027赛事与展会日历"),
 ("D","part_D_生命周期.md","D. 酒店生命周期与阶段划分","爬坡期/改造周期与停业影响/退出转让关店/品牌授权期限与到期处理/资产证券化适用条件"),
 ("D2","part_D2_2027赛事核验.md","D2. 2027 成都·四川赛事与展会 事实核验","对「2027成都世界运动会」「2027世界羽毛球锦标赛」两处前提的独立核验"),
 ("E1","part_E1_城市批次一.md","E1. 区域需求数据（第一批）","南充/巴中(含南江)/内江(含威远)/达州(含开江、大竹)/资阳(含安岳、雁江、临空)/广安(武胜)/广元(青川)"),
 ("E2","part_E2_城市批次二.md","E2. 区域需求数据（第二批）","乐山(含峨边)/宜宾(含南溪、叙州)/雅安(名山)/阿坝(理县、古尔沟)/凉山(西昌)/攀枝花(仁和)/深圳(福田·华强北)"),
]
def read(p):
    with open(os.path.join(BASE,p),encoding="utf-8") as f: return f.read()
def demote(t):
    out=[]
    for ln in t.split("\n"):
        m=re.match(r"^(#{1,5})\s+(.*)$", ln)
        if m: out.append("#"*(len(m.group(1))+1)+" "+m.group(2))
        else: out.append(ln)
    return "\n".join(out)

def classify(a):
    a=(a or "").strip()
    if not a or a in ("-","—"): return "n/a"
    if "未查到" in a: return "n/a"
    yrs=[int(x) for x in re.findall(r"(20\d\d)", a)]
    if not yrs:
        if ("现行" in a) or ("施行" in a) or ("有效" in a): return "OK-现行规则"
        return "n/a"
    if 2026 in yrs: return "OK-当年"
    if min(yrs) >= 2027: return "OK-未来期"
    if 2025 in yrs: return "OK-前一年"
    if any(y<=2025 for y in yrs): return "BG-过期"
    return "n/a"

reg=[]; missed=[]
def harvest(key, text):
    lines=text.split("\n"); i=0
    while i < len(lines):
        ln=lines[i]
        if ln.startswith("|") and i+1 < len(lines) and re.match(r"^\|[\s\-:|]+\|\s*$", lines[i+1]):
            hdr=[c.strip() for c in ln.strip().strip("|").split("|")]
            has_asof = any("as-of" in h.lower() for h in hdr)
            ai=3
            skip_table = any("\u65b0\u9c9c\u5ea6\u5206\u7ea7" in h for h in hdr)
            for j,h in enumerate(hdr):
                if "as-of" in h.lower(): ai=j; break
            i+=2
            while i < len(lines) and lines[i].startswith("|"):
                cells=[c.strip() for c in lines[i].strip().strip("|").split("|")]
                if has_asof and not skip_table and len(cells)>ai:
                    val = cells[1] if ai!=1 else ""
                    asof=cells[ai]
                    if "未查到" in val or "未查到" in asof:
                        missed.append((key, cells[0][:70], asof[:50]))
                    else:
                        url=""
                        for c in cells:
                            if "http" in c:
                                url=c.split(" ")[0] if " " in c else c
                                break
                        reg.append((key, cells[0][:70], (cells[1][:80] if len(cells)>1 else ""), asof[:70], classify(asof), url[:120]))
                i+=1
        else:
            i+=1

for k,f,_,_ in PARTS: harvest(k, read(f))
n26=sum(1 for r in reg if r[4]=="OK-当年")
n27=sum(1 for r in reg if r[4]=="OK-未来期")
n25=sum(1 for r in reg if r[4]=="OK-前一年")
nru=sum(1 for r in reg if r[4]=="OK-现行规则")
nbg=sum(1 for r in reg if r[4]=="BG-过期")
nna=sum(1 for r in reg if r[4]=="n/a")
tot=len(reg); wu=sum(1 for r in reg if r[5])
def pc(n): return ("%.1f%%"%(100.0*n/tot)) if tot else "0%"

hdr=read("_header.md"); ftr=read("_footer.md")
hdr=(hdr.replace("@@OK26@@",str(n26)).replace("@@PCT26@@",pc(n26))
      .replace("@@OK27@@",str(n27)).replace("@@PCT27@@",pc(n27))
      .replace("@@OK25@@",str(n25)).replace("@@PCT25@@",pc(n25))
      .replace("@@BG@@",str(nbg)).replace("@@PCTBG@@",pc(nbg))
      .replace("@@NA@@",str(nna)).replace("@@PCTNA@@",pc(nna))
      .replace("@@RU@@",str(nru)).replace("@@PCTRU@@",pc(nru)))
ftr=ftr.replace("@@TOTAL@@",str(tot)).replace("@@WITHURL@@",str(wu)).replace("@@MISSED@@",str(len(missed)))

body=[]
for k,f,title,desc in PARTS:
    t=read(f)
    t="\n".join(ln for ln in t.split("\n") if not ln.startswith("# "))
    body.append("## "+title+"\n\n> **本节覆盖**： "+desc+"\n\n"+demote(t).strip()+"\n")
doc=hdr+"\n".join(body)+"\n"+ftr
with open(OUT,"w",encoding="utf-8") as f: f.write(doc)

rows=["# 数据新鲜度登记表 · 《2027年酒店行业全景分析预测》B 卷（逐行）","",
"**判定**：✓ 当年＝as-of 含 2026；✓ 未来期＝as-of 全部年份 ≥2027（赛期/目标期/生效期）；✓ 现行规则＝as-of 无具体年份但为现行有效规则；△ 前一年＝as-of 含 2025；✗ 过期＝as-of 含 2024 及更早（须已标注年份，仅作趋势背景）；n/a＝期间无法判定。","",
"**说明**：本表仅统计「已取得数值的实测事实行」；标「未查到」的行不计入事实条目，另见文末《未查到项清单》。","",
"| 分卷 | 指标 | 数值 | as-of(数据所属期) | 新鲜度分级 | 来源URL |","|---|---|---|---|---|---|"]
for r in reg:
    rows.append("| "+" | ".join([r[0],r[1],r[2],r[3],r[4],r[5] or "—"])+" |")
pass  # registry written by _reg.py (header-aware column mapping)
print("WROTE",OUT,len(doc))
print("registry",len(reg),"withurl",wu,"missed(未查到行)",len(missed))
print("n26",n26,"n27",n27,"n25",n25,"rule",nru,"bg",nbg,"na",nna,"tot",tot)
