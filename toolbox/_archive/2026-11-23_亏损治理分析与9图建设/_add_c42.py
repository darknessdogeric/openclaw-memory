# -*- coding: utf-8 -*-
"""1) 清理命中 C40 词表的措辞  2) 追加 C42 断言  3) 跑自检"""
import io, os, re, sys, shutil, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
SK = os.path.join(WS, 'skills', 'loss-governance-analysis')
KBF = os.path.join(WS, 'anyi-ops-kb', '04_方法论', '企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md')

# ---------- 1) 清理 C40 命中词 ----------
C40 = ["更正", "此前称", "此前写", "此前版", "上一版", "经复核", "这是错的", "我错",
       "虚高", "已更正", "改错", "我方更", "有误", "口径修正"]
FIX = [
 ("出正式件只讲内容本身，不写更正叙述；过程与勘误留在 KB 过程稿区。",
  "出正式件只讲内容本身，不叙述版本差异；过程与勘误留在 KB 过程稿区。"),
 ("口径差异写正向表述，不改写成\"此前如此、现已修正\"。",
  "口径差异写正向表述（如\"未改造房按现状单间收入 3.078 万元计\"），不写版本差异说明。"),
]
for p in (os.path.join(SK, 'SKILL.md'), os.path.join(SK, 'references', '分析模版.md'), KBF):
    t = open(p, encoding='utf-8').read()
    o = t
    for a, b in FIX:
        t = t.replace(a, b)
    if t != o:
        open(p, 'w', encoding='utf-8').write(t)
        print('  措辞清理:', os.path.basename(p))
    hits = [w for w in C40 if w in t]
    print('  C40 词表命中', os.path.basename(p), '->', hits if hits else '无')

# ---------- 2) 追加 C42 断言 ----------
SC = os.path.join(WS, 'toolbox', 'selfcheck.py')
t = open(SC, encoding='utf-8').read()
if '@check("C42"' in t:
    print('C42 已存在，跳过')
else:
    BLOCK = '''
  # ---------------- C42 亏损治理与经营综合分析能力（2026-11-23 新增） ----------------
  @check("C42", "企业亏损治理与经营综合分析能力须真实存在且结构完整",
         "2026-11-23 新增能力：技能三件（SKILL.md ＋ 分析模版 ＋ 红线校验）＋ KB 正本 ＋ 注册表登记；缺任一件即 FAIL")
  def c42():
      import os as _os, json as _json
      base = _os.path.join(ROOT, "skills", "loss-governance-analysis")
      need = [
          (_os.path.join(base, "SKILL.md"), "SKILL.md"),
          (_os.path.join(base, "references", "分析模版.md"), "分析模版"),
          (_os.path.join(base, "references", "红线与校验.md"), "红线与校验"),
          (_os.path.join(ROOT, "anyi-ops-kb", "04_方法论", "企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md"), "KB正本"),
      ]
      miss = []
      for p, label in need:
          if not _os.path.exists(p) or _os.path.getsize(p) < 800:
              miss.append(label)
      det = []
      if miss:
          return False, "缺失或过小: " + ", ".join(miss), miss
      tpl = open(_os.path.join(base, "references", "分析模版.md"), encoding="utf-8").read()
      must = ["一页纸结论", "经营结构分解", "亏损归因三层", "处置决策", "落地三要素", "数据清单",
              "S01", "L0", "TRevPAR"]
      bad = [m for m in must if m not in tpl]
      if bad:
          det.append("模版缺结构: " + ", ".join(bad))
      sk = open(_os.path.join(base, "SKILL.md"), encoding="utf-8").read()
      if "name:" not in sk.split("---")[1] or "description:" not in sk.split("---")[1]:
          det.append("SKILL.md frontmatter 缺 name 或 description")
      trig = ["亏损治理", "经营综合分析", "亏损归因"]
      if not any(x in sk for x in trig):
          det.append("SKILL.md description 缺触发词")
      reg = _os.path.join(ROOT, "output", "audit_skills", "SKILL_REGISTRY.json")
      if not _os.path.exists(reg):
          det.append("注册表缺失")
      else:
          try:
              rows = _json.load(open(reg, encoding="utf-8"))
              if not any(r.get("name") == "loss-governance-analysis" for r in rows):
                  det.append("注册表未登记 loss-governance-analysis")
          except Exception as e:
              det.append("注册表读取异常 %s" % str(e)[:40])
      if det:
          return False, "能力不完整: " + det[0][:80], det
      return True, "亏损治理与经营综合分析能力完整（技能三件 ＋ KB 正本 ＋ 注册表 ＋ 六段结构）", []
'''
    L = t.split('\n')
    # 插入点：C40/C41 等 check 定义之后、结果汇总循环之前
    anchor = None
    for i in range(len(L) - 1, -1, -1):
        if L[i].startswith('        res.append(') or L[i].startswith('        if ok:'):
            anchor = i
    if anchor is None:
        print('!! 找不到插入锚点')
    else:
        while anchor > 0 and not (L[anchor].startswith('    ') and not L[anchor].startswith('        ')):
            anchor -= 1
        ins = '\n'.join(L[:anchor]) + BLOCK + '\n' + '\n'.join(L[anchor:])
        open(SC, 'w', encoding='utf-8').write(ins)
        print('C42 断言已插入，行号', anchor)

# ---------- 3) 跑自检 ----------
r = subprocess.run([sys.executable, os.path.join(WS, 'toolbox', 'selfcheck.py')],
                   capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
out = r.stdout or ''
print('')
print('\n'.join(out.split('\n')[-8:]))
if r.stderr:
    print('STDERR:', r.stderr[-600:])
