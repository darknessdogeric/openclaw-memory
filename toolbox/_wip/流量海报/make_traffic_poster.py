# -*- coding: utf-8 -*-
"""make_traffic_poster.py —— 海报《什么样的内容容易爆发流量》9:16（＋1:1 赠品）

2026-12-18 · Eric 指令（公共频道·内容方法论）
触发原话：「我需要一张海报。标题：什么样的内容容易爆发流量，内容是 1、观众想纠正你……
           2、观众想看结果。3、观众想看翻车。4、观众想辨真伪。5、观众想给你支招。
           6、观众想带入自己。7、观众想证明自己。后面的你再总结一些。按照这个范式。
           9:16。要炫酷一点儿的。」

复用（不另造轮子）：
  · skills/source-matrix-infographic/scripts/make_source_matrix.py 的 PROBE（硬质检）+ FITJS（自适应缩放）
  · skills/poster-light/scripts/make_light_poster.py 的 qa()（Playwright 截图 + 硬质检口径）

纪律：
  ★ CSS 数值走 CSS 变量 + 字符串替换，**禁用 % 格式化**（CSS 含 50% 会炸）→ CSS 用普通字符串，内容用 f-string
  ★ 卡片序号用 ::after + attr() 渲染（伪元素不产生 DOM 文本节点，不会触发 PROBE 的重叠误判）
  ★ B 标统一 `ERIC & B166ER`
  ★ 中文字体只用系统字体（微软雅黑），不引入 MiSans 子集
"""
import io
import os
import sys
import json
import importlib.util

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SK = os.path.join(ROOT, "skills", "source-matrix-infographic", "scripts")
sys.path.insert(0, SK)
import make_source_matrix as MSM  # noqa: E402

PL_PATH = os.path.join(ROOT, "skills", "poster-light", "scripts", "make_light_poster.py")
_spec = importlib.util.spec_from_file_location("pl_qa", PL_PATH)
_pl = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_pl)
qa = _pl.qa

OUT = os.path.join(ROOT, "output", "traffic_poster")
os.makedirs(OUT, exist_ok=True)

W = 1080
PAGES = {"9x16": 1920, "1x1": 1080}

# ─────────────────────────── 内容（12 条：Eric 7 条 ＋ 按同一范式补 5 条）───────────────────────────
# 每条 = (主标题, 观众心里的那句潜台词)
ITEMS = [
    ("纠正你", "你这个数据不对，我来"),
    ("看结果", "到底做成没有"),
    ("看翻车", "他也在这栽过"),
    ("辨真伪", "这是不是智商税"),
    ("给你支招", "换我早这么干了"),
    ("带入自己", "这说的不就是我"),
    ("证明自己", "我早就看出来了"),
    ("站队", "同意楼上 / 坚决反对"),
    ("看内幕", "内幕我还不知道的"),
    ("找同类", "原来不止我一个人"),
    ("被安慰", "原来不是只有我不行"),
    ("偷学", "这招我能直接用"),
]
ACCENTS = ["#35E0FF", "#A06BFF", "#FFD37A", "#FF7A9C", "#4BE3A2"]


def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


CSS = """
:root{
  --bg0:#04060C; --bg1:#0A0F1E; --bg2:#05070E;
  --ink:#F3F6FC; --dim:rgba(196,208,228,.62); --dim2:rgba(196,208,228,.38);
  --glass:rgba(255,255,255,.045); --glass2:rgba(255,255,255,.02);
  --line:rgba(255,255,255,.10);
  --cyan:#35E0FF; --violet:#A06BFF; --gold:#FFD37A;
  --pad:56px; --gap:14px; --cardh:196px;
}
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:100%}
body{background:var(--bg0);color:var(--ink);
  font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC",sans-serif;
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;}
.fit{width:1080px;position:relative;overflow:hidden;background:var(--bg0)}
.page{width:1080px;min-height:1920px;position:absolute;left:0;top:0;transform-origin:top left;
  padding:var(--pad) var(--pad) 34px;
  background:
    radial-gradient(900px 620px at 84% -6%, rgba(160,107,255,.26), transparent 62%),
    radial-gradient(760px 520px at 6% 12%, rgba(53,224,255,.20), transparent 60%),
    radial-gradient(820px 700px at 50% 108%, rgba(255,211,122,.13), transparent 62%),
    linear-gradient(178deg,var(--bg1) 0%, var(--bg0) 42%, var(--bg2) 100%);
}
.page::before{content:"";position:absolute;inset:0;pointer-events:none;
  background-image:linear-gradient(rgba(255,255,255,.028) 1px,transparent 1px),
                   linear-gradient(90deg,rgba(255,255,255,.028) 1px,transparent 1px);
  background-size:60px 60px;}
.page > *{position:relative;z-index:2}

/* ── 头部 ── */
.eyebrow{display:flex;align-items:center;gap:12px;margin-bottom:26px}
.eyebrow .dot{width:9px;height:9px;border-radius:2px;background:var(--cyan);
  box-shadow:0 0 14px var(--cyan);transform:rotate(45deg)}
.eyebrow .tx{font-size:22px;letter-spacing:.34em;color:var(--dim);font-weight:700}
.eyebrow .ln{flex:1;height:1px;background:linear-gradient(90deg,rgba(53,224,255,.55),rgba(160,107,255,.18),transparent)}
h1{font-size:82px;line-height:1.14;font-weight:900;letter-spacing:-.5px}
.l2{margin-top:12px;font-size:82px;line-height:1.16;font-weight:900;letter-spacing:-.5px;
  background:linear-gradient(96deg,var(--cyan) 4%,var(--violet) 46%,var(--gold) 96%);
  -webkit-background-clip:text;background-clip:text;color:transparent;
  filter:drop-shadow(0 6px 26px rgba(160,107,255,.34));}
.deck{margin-top:22px;font-size:27px;line-height:1.62;color:var(--dim);max-width:880px;
  text-wrap:pretty}
.deck b{color:var(--ink);font-weight:800}

/* ── 卡片区 ── */
.grid{display:grid;grid-template-columns:1fr 1fr;gap:var(--gap);margin-top:34px}
.card{height:var(--cardh);position:relative;overflow:hidden;
  padding:20px 22px 18px;border-radius:16px;
  background:linear-gradient(150deg,var(--glass),var(--glass2));
  border:1px solid var(--line);
  box-shadow:0 10px 30px rgba(0,0,0,.34), inset 0 1px 0 rgba(255,255,255,.07);}
.card::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;
  background:linear-gradient(180deg,var(--ac),rgba(255,255,255,0));}
.card::after{content:attr(data-num);position:absolute;right:14px;top:2px;
  font-size:72px;font-weight:900;line-height:1;color:rgba(255,255,255,.055);
  letter-spacing:-3px;}
.card .k{font-size:20px;color:var(--dim2);letter-spacing:.16em;font-weight:700}
.card .t{margin-top:6px;font-size:41px;font-weight:900;line-height:1.16;
  color:var(--ac);text-shadow:0 3px 16px rgba(0,0,0,.45)}
.card .q{margin-top:11px;font-size:21px;line-height:1.42;color:var(--dim);
  padding-top:10px;border-top:1px dashed rgba(255,255,255,.13)}
.card .q i{font-style:normal;color:var(--ink);opacity:.9}

/* ── 底部 ── */
.foot{margin-top:32px;border-radius:18px;padding:26px 28px 24px;overflow:hidden;
  background:linear-gradient(140deg,rgba(160,107,255,.16),rgba(53,224,255,.07));
  border:1px solid rgba(255,255,255,.13);}
.foot .kicker{font-size:19px;letter-spacing:.3em;color:var(--dim2);font-weight:700}
.foot .big{margin-top:9px;font-size:38px;font-weight:900;line-height:1.32}
.foot .big em{font-style:normal;color:var(--gold)}
.foot .sm{margin-top:12px;font-size:21px;color:var(--dim);line-height:1.5}
.sig{display:flex;justify-content:space-between;align-items:flex-end;margin-top:26px;
  font-size:20px;color:var(--dim2)}
.sig .b{font-weight:800;letter-spacing:.14em;color:var(--dim)}
"""


def build(key):
    h = []
    h.append("<!doctype html><html><head><meta charset='utf-8'><style>")
    h.append(CSS)
    h.append("</style></head><body>")
    h.append("<div class='fit' data-h='%d'><div class='page'>" % PAGES[key])

    # 头部
    h.append("<div class='eyebrow'><span class='dot'></span>"
             "<span class='tx'>内容流量密码</span><span class='ln'></span></div>")
    h.append("<h1>什么样的内容</h1><div class='l2'>容易爆发流量</div>")
    h.append("<div class='deck'>爆款从来不是内容有多好，而是<b>观众心里有一句话没说完</b> —— "
             "你只要给他一个开口的位置。</div>")

    # 卡片
    h.append("<div class='grid'>")
    for i, (t, q) in enumerate(ITEMS, 1):
        ac = ACCENTS[(i - 1) % len(ACCENTS)]
        h.append(
            "<div class='card' data-num='%02d' style='--ac:%s'>"
            "<div class='k'>观众想</div>"
            "<div class='t'>%s</div>"
            "<div class='q'><i>“%s”</i></div>"
            "</div>" % (i, ac, esc(t), esc(q))
        )
    h.append("</div>")

    # 底部
    h.append("<div class='foot'>")
    h.append("<div class='kicker'>一句话底层逻辑</div>")
    h.append("<div class='big'>爆款的开关不在内容，<br>在观众那句<em>没说完的话</em>。</div>")
    h.append("<div class='sm'>以上 12 种，本质是同一件事：<b>让观众有事可说、有话要讲、有理要辩</b>。"
             "内容只是那把钥匙 —— 他要的是那句话，不是你那段内容。</div>")
    h.append("</div>")

    h.append("<div class='sig'><span class='b'>ERIC &amp; B166ER</span><span>2026.12</span></div>")
    h.append("</div></div>")
    h.append(MSM.FITJS)
    h.append("</body></html>")
    return "\n".join(h)


if __name__ == "__main__":
    ok = {}
    for key in ["9x16", "1x1"]:
        hp = os.path.join(OUT, "traffic_poster_%s.html" % key)
        open(hp, "w", encoding="utf-8").write(build(key))
        png = os.path.join(OUT, "traffic_poster_%s.png" % key)
        print("=== QA %s ===" % key, flush=True)
        ok[key] = qa(hp, W, PAGES[key], png, key)
        print("  HTML %d B | PNG %d B" % (os.path.getsize(hp), os.path.getsize(png)), flush=True)
    print("汇总: " + json.dumps(ok, ensure_ascii=False))
