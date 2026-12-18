# -*- coding: utf-8 -*-
"""make_capability_topology.py —— 我的能力拓扑（信息图 · 9:16 · 带拓扑关系）

2026-12-19 · Eric「自己给自己总结一下，用信息图。带拓扑关系的。9:16」

复用：skills/source-matrix-infographic 的 MSM.PROBE（硬质检：溢出/越界/裁切/横溢/文本重叠）
纪律：CSS 数值走 CSS 变量 + 字符串拼接，**禁用 % 格式化**（CSS 含 50% 会炸）；卡片序号类用 ::after 渲染
"""
import io
import os
import sys
import json
import shutil
import importlib.util

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = r"D:\B166ER-openclaw\workspace"
SK = os.path.join(ROOT, "skills", "source-matrix-infographic", "scripts")
sys.path.insert(0, SK)
import make_source_matrix as MSM  # noqa: E402

OUT = os.path.join(ROOT, "output", "capability_topology")
os.makedirs(OUT, exist_ok=True)
DST = r"D:\产业发展部\数智化\能力拓扑信息图"
os.makedirs(DST, exist_ok=True)

W = 1080
H = 1920

# ── 内容 ───────────────────────────────────────────────────────────────
LAYERS = [
    {
        "kicker": "L1 · 知识底座层",
        "title": "我有什么",
        "desc": "酒店为主战场，资本与财务为新增层；一个载体一个角色，不重叠不互抄",
        "tone": "cyan",
        "nodes": [
            "酒店·地图坐标系：48 件",
            "酒店·案例方法论：57 件",
            "酒店·口径与数据：安逸口径",
            "酒店·外部原文：53 件（只读）",
            "资本·资产·金融·财务：13 册 / 377 KB",
            "全域商业市场认知：14 子域（情报·方法论·调研·战略·政策·合规）",
            "记忆主题库：1,818 件（审美·博弈·收益管理·量化·跨境·TMC…）",
            "第三方研判原文：108 件｜巴蜀文化 18｜SOP 骨架 26",
            "知识图谱：24,760 节点 · 15 载体全覆盖",
        ],
    },
    {
        "kicker": "L2 · 作业层",
        "title": "我怎么做",
        "desc": "把知识变成动作的流程与判据",
        "tone": "violet",
        "nodes": ["投资：八阶段五决策门", "资产：三本账 ＋ 一物一码", "偏差：业务/执行/编错 三分类"],
    },
    {
        "kicker": "L3 · 质量门",
        "title": "我怎么保证不出错",
        "desc": "五个维度同时看守，坏了就在多处露头",
        "tone": "mint",
        "nodes": ["C91 新鲜度 · 2 小时内入库", "C100 规模 · 不得缩水 >12%",
                  "C97 卫生 · payload 必须存在", "C98 探活 · 不得破坏性", "C99 阻塞 · 重活走后台"],
    },
    {
        "kicker": "L4 · 账与归因",
        "title": "我怎么改得掉",
        "desc": "不靠我记得，靠机器替我记得",
        "tone": "amber",
        "nodes": ["交付台账：成本/返工/可用/验收", "错误六类：A供应商 B超时 C工具 D存储 E自检 F中止",
                  "C-自证：改了但没验证（单列）"],
    },
]

CSS = """
:root{
  --bg0:#04060C; --bg1:#0A1018; --bg2:#05080F;
  --ink:#F2F6FB; --dim:rgba(198,210,228,.60); --dim2:rgba(198,210,228,.34);
  --line:rgba(255,255,255,.10);
  --cyan:#35E0FF; --violet:#A98BFF; --mint:#4BE3A2; --amber:#FFC978;
  --pad:52px; --trunk:44px;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%}
body{background:var(--bg0);color:var(--ink);
  font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;
  -webkit-font-smoothing:antialiased;}
.fit{width:1080px;height:1920px;position:relative;overflow:hidden;background:var(--bg0)}
.page{width:1080px;height:1920px;position:relative;padding:var(--pad);
  background:
    radial-gradient(820px 560px at 88% -4%, rgba(75,227,162,.20), transparent 62%),
    radial-gradient(760px 520px at 2% 16%, rgba(53,224,255,.18), transparent 60%),
    radial-gradient(900px 760px at 50% 110%, rgba(169,139,255,.14), transparent 62%),
    linear-gradient(178deg,var(--bg1) 0%, var(--bg0) 44%, var(--bg2) 100%);}
.page::before{content:"";position:absolute;inset:0;pointer-events:none;
  background-image:linear-gradient(rgba(255,255,255,.026) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(255,255,255,.026) 1px,transparent 1px);
  background-size:60px 60px;}
.page > *{position:relative;z-index:2}

/* ── 头部 ── */
.eyebrow{display:flex;align-items:center;gap:12px}
.eyebrow .dot{width:9px;height:9px;border-radius:50%;background:var(--mint);
  box-shadow:0 0 16px var(--mint)}
.eyebrow .tx{font-size:21px;letter-spacing:.32em;color:var(--dim);font-weight:700}
.eyebrow .ln{flex:1;height:1px;background:linear-gradient(90deg,rgba(75,227,162,.5),transparent)}
h1{margin-top:16px;font-size:68px;line-height:1.25;font-weight:900;letter-spacing:-.5px}
/* ★ 中文字体 em 盒约 1.32em —— 76px 字的字形盒比 line-height 行盒高，
   两行间距必须 ≥0.4em，否则 PROBE 会判「真实重叠」（2026-12-19 实测） */
.g{margin-top:24px;font-size:68px;line-height:1.2;font-weight:900;letter-spacing:-.5px;
  background:linear-gradient(96deg,var(--cyan) 2%,var(--mint) 44%,var(--violet) 92%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 6px 24px rgba(75,227,162,.28));}
.deck{margin-top:14px;font-size:23px;line-height:1.55;color:var(--dim);max-width:940px}
.deck b{color:var(--ink);font-weight:800}

/* ── 拓扑主体 ── */
.topo{position:relative;margin-top:20px;padding-left:0}
.topo .trunk{position:absolute;left:20px;top:16px;bottom:16px;width:2px;
  background:linear-gradient(180deg,rgba(53,224,255,.55),rgba(75,227,162,.45) 40%,rgba(255,201,120,.45));
  border-radius:2px}
.layer{position:relative;padding-left:64px;margin-bottom:13px}
.layer .node{position:absolute;left:11px;top:22px;width:20px;height:20px;border-radius:50%;
  background:var(--bg0);border:3px solid var(--ac);box-shadow:0 0 18px var(--ac)}
.layer .branch{position:absolute;left:31px;top:31px;width:30px;height:2px;background:var(--ac);opacity:.7}
.layer .card{position:relative;border-radius:16px;padding:13px 20px 12px;
  background:linear-gradient(150deg,rgba(255,255,255,.050),rgba(255,255,255,.015));
  border:1px solid var(--line);
  box-shadow:0 10px 26px rgba(0,0,0,.30), inset 0 1px 0 rgba(255,255,255,.06);}
.layer .card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;
  background:linear-gradient(180deg,var(--ac),rgba(255,255,255,0));border-radius:16px 0 0 16px}
.layer .kicker{font-size:18px;letter-spacing:.20em;color:var(--ac);font-weight:800}
.layer .t{margin-top:4px;font-size:33px;font-weight:900;line-height:1.2}
.layer .d{margin-top:4px;font-size:19px;color:var(--dim)}
.chips{margin-top:10px;display:flex;flex-wrap:wrap;gap:7px}
.chip{font-size:17px;line-height:1.32;padding:6px 10px;border-radius:9px;color:var(--dim);
  background:rgba(255,255,255,.045);border:1px solid rgba(255,255,255,.10)}
.chip i{font-style:normal;color:var(--ink);font-weight:700}

/* ── 缺陷分布 ── */
.dist{margin-top:4px;border-radius:16px;padding:15px 20px 13px;
  background:linear-gradient(140deg,rgba(255,201,120,.10),rgba(255,255,255,.015));
  border:1px solid var(--line)}
.dist .h{font-size:19px;letter-spacing:.22em;color:var(--amber);font-weight:800}
.dist .bar{margin-top:14px;height:26px;border-radius:13px;overflow:hidden;display:flex;
  background:rgba(255,255,255,.05)}
.dist .bar span{display:block;height:26px}
.dist .lg{margin-top:10px;display:flex;flex-wrap:wrap;gap:14px;font-size:17px;color:var(--dim)}
.dist .lg b{color:var(--ink);font-weight:800}
.dist .note{margin-top:10px;font-size:18px;color:var(--dim2);line-height:1.5}

/* ── 底部结论 ── */
.out{margin-top:14px;border-radius:16px;padding:16px 20px;
  background:linear-gradient(140deg,rgba(53,224,255,.13),rgba(75,227,162,.07));
  border:1px solid rgba(255,255,255,.13)}
.out .big{font-size:28px;font-weight:900;line-height:1.34}
.out .big em{font-style:normal;color:var(--mint)}
.out .sm{margin-top:8px;font-size:18px;color:var(--dim);line-height:1.48}
.stats{margin-top:12px;display:flex;gap:8px}
.stat{flex:1;text-align:center;padding:9px 4px;border-radius:11px;
  background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.10)}
.stat .v{font-size:27px;font-weight:900;color:var(--cyan);line-height:1.1}
.stat .k{font-size:15px;color:var(--dim2);margin-top:4px}
.sig{display:flex;justify-content:space-between;align-items:flex-end;margin-top:12px;
  font-size:18px;color:var(--dim2)}
.sig .b{font-weight:800;letter-spacing:.14em;color:var(--dim)}
"""


def build():
    H_ = []
    A = H_.append
    A("<!doctype html><html><head><meta charset='utf-8'><style>")
    A(CSS)
    A("</style></head><body>")
    A("<div class='fit'><div class='page'>")

    A("<div class='eyebrow'><span class='dot'></span><span class='tx'>SELF-CHECK · 能力拓扑</span>"
      "<span class='ln'></span></div>")
    A("<h1>我的能力拓扑</h1><div class='g'>从「会做事」到「不出错」</div>")
    A("<div class='deck'>不是<b>模型更大</b>，是<b>结构更硬</b> —— 知识供给 → 作业约束 → 质量门 → 归因改进，"
      "每一层都有机器替我盯着。</div>")

    A("<div class='topo'><div class='trunk'></div>")
    for L in LAYERS:
        tone = L["tone"]
        A("<div class='layer' style='--ac:var(--%s)'>" % tone)
        A("<span class='node'></span><span class='branch'></span>")
        A("<div class='card'>")
        A("<div class='kicker'>" + L["kicker"] + "</div>")
        A("<div class='t'>" + L["title"] + "</div>")
        A("<div class='d'>" + L["desc"] + "</div>")
        A("<div class='chips'>")
        for n in L["nodes"]:
            head, _, rest = n.partition("：")
            if rest:
                A("<span class='chip'><i>" + head + "</i>：" + rest + "</span>")
            else:
                A("<span class='chip'>" + n + "</span>")
        A("</div></div></div>")
    A("</div>")

    # 缺陷分布
    A("<div class='dist'>")
    A("<div class='h'>今晚 10 个机制性缺陷 · 归因</div>")
    A("<div class='bar'>")
    A("<span style='width:50%;background:linear-gradient(90deg,#FFC978,#FF7A9C)'></span>")
    A("<span style='width:20%;background:linear-gradient(90deg,#35E0FF,#A98BFF)'></span>")
    A("<span style='width:10%;background:#4BE3A2'></span>")
    A("<span style='width:10%;background:#6C7A8C'></span>")
    A("<span style='width:10%;background:#3A4453'></span>")
    A("</div>")
    A("<div class='lg'>")
    A("<span><b>5</b> 个是我自己当天引入的（C-自证：改了但没验证）</span>")
    A("<span><b>5</b> 个是旧代码的机制缺陷</span>")
    A("<span><b>10</b> 个全部被断言抓住并留痕</span>")
    A("</div>")
    A("</div>")

    # 结论
    A("<div class='out'>")
    A("<div class='big'>不再靠我记得，<br>靠<em>机器替我记得</em>。</div>")
    A("<div class='sm'>关键不是「不犯错」，而是<b>错了会在几分钟内被抓住 → 被归类 → 变成一条以后会红的断言</b>；知识在，流程在，判据在，红线在 —— 状态会随会话变，机制不会。</div>")
    A("</div>")

    A("<div class='stats'>")
    for v, k in (("99", "条断言"), ("17×", "自检提速"), ("5", "维守卫"),
                 ("13", "册财务KB"), ("24.8k", "图谱节点")):
        A("<div class='stat'><div class='v'>" + v + "</div><div class='k'>" + k + "</div></div>")
    A("</div>")

    A("<div class='sig'><span class='b'>ERIC &amp; B166ER</span><span>2026.12</span></div>")
    A("</div></div>")
    A("</body></html>")
    return "\n".join(H_)


def qa(html_path, W_, H_, out_png):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": W_, "height": H_}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"))
        pg.wait_for_timeout(700)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W_, "height": H_})
        b.close()
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0)
    print("  L1 溢出 h=%d v=%d | 越界 %d | 裁切 %d | 横溢 %d" % (pr["ovH"], pr["ovV"], pr["wideN"], pr["clipN"], pr["owN"]))
    print("  L2 元素级: 文本 %d | 重叠 %d | 越出 %d" % (pr["nText"], pr["ovN"], pr["outN"]))
    for o in pr["ov"][:5]:
        print("    重叠: " + o)
    for o in pr["out"][:5]:
        print("    越出: " + o)
    print("  -> " + ("✅ 硬质检通过（L3 视觉核验待人工）" if hard else "❌ 硬质检未过"))
    return hard, pr


if __name__ == "__main__":
    hp = os.path.join(OUT, "capability_topology_9x16.html")
    open(hp, "w", encoding="utf-8").write(build())
    png = os.path.join(OUT, "capability_topology_9x16.png")
    print("=== QA 9x16 ===")
    hard, pr = qa(hp, W, H, png)
    print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(png)))
    print("  缩略版：")
    from PIL import Image
    im = Image.open(png)
    print("    原图", im.size)
    t = im.resize((800, int(im.size[1] * 800 / im.size[0])), Image.LANCZOS)
    tp = os.path.join(OUT, "thumb.jpg")
    t.convert("RGB").save(tp, quality=88)
    print("    ", tp, t.size)
    print("  交付到:", DST)
    for f in os.listdir(OUT):
        if f.endswith(".png"):
            shutil.copy2(os.path.join(OUT, f), os.path.join(DST, "2026-12-19_我的能力拓扑_9x16_2160x3840.png"))
            shutil.copy2(os.path.join(OUT, f.replace(".png", ".html")),
                        os.path.join(DST, "2026-12-19_我的能力拓扑_9x16_源文件.html"))
    for f in sorted(os.listdir(DST)):
        print("    %-52s %8.1f KB" % (f[:50], os.path.getsize(os.path.join(DST, f)) / 1024.0))
