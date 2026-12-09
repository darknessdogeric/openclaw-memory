# -*- coding: utf-8 -*-
"""run_v22.py - 终版收口：管线 → 报告 → 索引 → 自检 → 提交"""
import io, os, sys, json, subprocess, time
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = r"D:\B166ER-openclaw\workspace"
WORK = os.path.join(ROOT, "output", "graphify_anyi")
PKG = r"D:\产业发展部\项目\安逸知识图谱_2026-12-09"
VER = "v2.2"
ENV = dict(os.environ); ENV["PYTHONIOENCODING"] = "utf-8"; ENV["GF_VERSION"] = VER
def sh(a, t=3600, cwd=ROOT, env=ENV):
    r = subprocess.run(a, cwd=cwd, capture_output=True, timeout=t, env=env)
    return (r.stdout + r.stderr).decode("utf-8","replace"), r.returncode
G = ["git", "-c", "core.quotePath=false"]
print("[1/5] 管线…", flush=True)
o, rc = sh([sys.executable, os.path.join(WORK, "finalize_v21.py")], t=9000)
for l in o.strip().split("\n")[-16:]:
    print("   " + l[:160], flush=True)
print("[2/5] 报告…", flush=True)
o, rc = sh([sys.executable, os.path.join(WORK, "write_report.py"), VER], t=900)
print("   " + o.strip()[-200:], flush=True)
print("[3/5] 索引…", flush=True)
IDX = os.path.join(PKG, "00_安逸知识图谱_文件索引.md")
i = open(IDX, encoding="utf-8").read()
if VER not in i:
    i += ("\n## 六、%s 终版（2026-12-09 下午，含全部语料分图）\n\n"
          "| 文件 | 说明 |\n|---|---|\n"
          "| 安逸知识图谱_全局关联分析_%s.md | 终版报告：三口径对照 ＋ 实体归一 ＋ 资产清单 |\n"
          "| 安逸知识图谱_交互视图_%s.html | 终版交互视图 |\n"
          "| 安逸知识图谱_graph_%s.json | 终版图数据（可 query/path/explain） |\n"
          "| 安逸知识图谱_自动产物_全量抽取_%s.md | 工具自动抽取产物（机器产物，非正式件） |\n" % ((VER,) * 5))
    open(IDX, "w", encoding="utf-8", newline="\n").write(i)
print("   索引已更新", flush=True)
print("[4/5] 自检…", flush=True)
o, rc = sh([sys.executable, os.path.join(ROOT, "toolbox", "selfcheck.py"), "--json"], t=1700)
try:
    d = json.loads(o[o.find("["):])
    bad = [x for x in d if not x["ok"]]
    print("   %d ｜ 通过 %d ｜ 失败 %d" % (len(d), len(d)-len(bad), len(bad)), flush=True)
    for x in bad:
        print("   FAIL", x["id"], str(x["msg"])[:130], flush=True)
except Exception as e:
    print("   解析失败", e, flush=True)
print("[5/5] 提交…", flush=True)
sh(G + ["add", "--", "memory/2026-12-09.md", "output/graphify_anyi/"], t=900)
o, rc = sh(G + ["commit", "-m", "docs(graphify): %s 终版 —— 全部语料入图（Office 补建 16/16 ＋ 资产清单）＋ 实体归一 ＋ 三口径对照" % VER], t=900)
print("   " + (o or "无变更").strip()[:120], flush=True)
o, rc = sh(G + ["push", "origin", "master"], t=900)
print("   push rc=%d" % rc, flush=True)
loc = sh(G + ["rev-parse", "HEAD"])[0]; rem = sh(G + ["ls-remote", "--heads", "origin", "master"])[0].split()[0]
print("   本地 %s ｜ 远端 %s ｜ 一致 %s" % (loc[:8], rem[:8], loc == rem), flush=True)
st = json.load(open(os.path.join(WORK, "merged4", "v21_stats.json"), encoding="utf-8"))
print("\n★ 终版：节点 %d ｜ 边 %d ｜ 社区 %d ｜ 分图 %d ｜ 归并 %d" %
      (st["nodes"], st["links"], st["communities"], st["graphs"], st["aliased"]), flush=True)
for k, v in st["interfaces"].items():
    print("   %-14s A=%3d ｜ B=%3d ｜ C=%3d" % (k, v["A"], v["B"], v["C"]), flush=True)
print("\n交付包:", flush=True)
for f in sorted(os.listdir(PKG)):
    print("   %-48s %8.1f KB" % (f, os.path.getsize(os.path.join(PKG, f))/1024), flush=True)
