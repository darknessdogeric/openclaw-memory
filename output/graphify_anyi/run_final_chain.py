# -*- coding: utf-8 -*-
"""run_final_chain.py - 等 Office 补建完成 → 跑 v2.1 管线 → 出报告 → 打包 → 提交"""
import io, os, sys, json, glob, time, subprocess, shutil
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\B166ER-openclaw\workspace"
WORK = os.path.join(ROOT, "output", "graphify_anyi")
PY = sys.executable
def sh(a, t=3600, cwd=ROOT, env=None):
    r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t, env=env)
    return (r.stdout + r.stderr).decode("utf-8","replace"), r.returncode
ENV = dict(os.environ); ENV["PYTHONIOENCODING"] = "utf-8"

# 1) 等补建
rp = os.path.join(WORK, "office_retry2.json")
DEADLINE = time.time() + 3000
print("[等待] Office 补建收口…", flush=True)
while time.time() < DEADLINE:
    n = 0
    if os.path.exists(rp):
        r = json.load(open(rp, encoding="utf-8"))
        n = sum(1 for x in r if x["status"].startswith("ok"))
    print("[%s] office 成 %d/16 ｜ 分图 %d" % (time.strftime("%H:%M:%S"), n,
          len(glob.glob(os.path.join(WORK, "graphs_office", "*", "graph.json")))), flush=True)
    if n >= 16:
        break
    time.sleep(45)

# 2) 跑管线
print("\n[管线] v2.1 收口…", flush=True)
o, rc = sh([PY, os.path.join(WORK, "finalize_v21.py")], t=9000)
for l in o.strip().split("\n")[-22:]:
    print("   " + l[:170], flush=True)
print("   pipeline rc=%d" % rc, flush=True)

# 3) 出报告
print("\n[报告] 生成 v2.1…", flush=True)
o, rc = sh([PY, os.path.join(WORK, "write_report_v21.py")], t=900)
print("   " + (o or "失败").strip()[-300:], flush=True)

# 4) 更新索引
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
IDX = os.path.join(PKG, "00_安逸知识图谱_文件索引.md")
i = open(IDX, encoding="utf-8").read()
if "v2.1" not in i:
    i = i.replace("> **v2.0 已补齐 Office（docx/xlsx/pptx）口径**",
                  "> **v2.1 已补齐 Office 口径 ＋ 实体归一 ＋ 图片/CAD 资产清单**")
    i = i.replace("| 安逸知识图谱_全局关联分析_v2.0.md | **结论型报告（先读这份）** | v2.0，含对 v1.0 结论的更正 |",
                  "| 安逸知识图谱_全局关联分析_v2.1.md | **结论型报告（先读这份）** | v2.1，三口径对照 ＋ 实体归一 |")
    if "v2.1" not in i:
        i = i.replace("| 安逸知识图谱_全局关联分析_v2.0.md | **结论型报告（先读这份）** | v2.0，含对 v1.0 结论的更正 |",
                      "| 安逸知识图谱_全局关联分析_v2.1.md | **结论型报告（先读这份）** | v2.1，三口径对照 ＋ 实体归一 |")
    i = i.replace("| 安逸知识图谱_全局关联分析_v2.0.md |",
                  "| 安逸知识图谱_全局关联分析_v2.1.md | **结论型报告（先读这份）** | 三口径对照 ＋ 实体归一 |\n| 安逸知识图谱_全局关联分析_v2.0.md |")
    i += ("\n## 五、v2.1 新增交付件（2026-12-09 下午）\n\n"
          "| 文件 | 说明 |\n|---|---|\n"
          "| 安逸知识图谱_全局关联分析_v2.1.md | 三口径（md/txt/pdf ／ 含 Office ／ 实体归一）连接度对照 |\n"
          "| 安逸知识图谱_交互视图_v2.1.html | 归一后交互视图 |\n"
          "| 安逸知识图谱_graph_v2.1.json | 归一后图数据（可 query/path/explain） |\n"
          "| 安逸知识图谱_自动产物_全量抽取_v2.1.md | 工具自动抽取产物（机器产物，非正式件） |\n")
    open(IDX, "w", encoding="utf-8", newline="\n").write(i)
    print("   索引已更新", flush=True)

# 5) 自检
o, rc = sh([PY, os.path.join(ROOT, "toolbox", "selfcheck.py"), "--json"], t=1700)
try:
    d = json.loads(o[o.find("["):])
    bad = [x for x in d if not x["ok"]]
    print("\n[自检] %d ｜ 通过 %d ｜ 失败 %d" % (len(d), len(d)-len(bad), len(bad)), flush=True)
    for x in bad:
        print("   FAIL", x["id"], str(x["msg"])[:150], flush=True)
except Exception as e:
    print("自检解析失败:", e, flush=True)

# 6) 提交
G = ["git", "-c", "core.quotePath=false"]
sh(G + ["add", "--", "memory/2026-12-09.md", "output/graphify_anyi/"], t=900)
o, rc = sh(G + ["commit", "-m", "docs(graphify): v2.1 收口 —— 实体归一（含 repos）＋ 资产清单入图 ＋ 三口径对照"], t=900)
print("commit rc=%d: %s" % (rc, (o or "无变更").strip()[:110]), flush=True)
o, rc = sh(G + ["push", "origin", "master"], t=900)
print("push rc=%d" % rc, flush=True)
o, rc = sh(G + ["rev-parse", "HEAD"]); loc = o
o, rc = sh(G + ["ls-remote", "--heads", "origin", "master"]); rem = o.split("\t")[0]
print("本地 %s ｜ 远端 %s ｜ 一致 %s" % (loc[:8], rem[:8], loc == rem), flush=True)
print("\n交付包:", flush=True)
for f in sorted(os.listdir(PKG)):
    print("   %-46s %8.1f KB" % (f, os.path.getsize(os.path.join(PKG, f))/1024), flush=True)
