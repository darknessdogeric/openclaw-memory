# -*- coding: utf-8 -*-
"""make_ahl_invest.py - 第九套生成器：AHL-LLM 投资可行性分析卡
复用 source-matrix-infographic 的 PROBE / FITJS / 截图口径；不另造质检器
"""
import io, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_source_matrix as MSM
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = MSM.ROOT
OUT = os.path.join(ROOT, "output", "info_ahl_invest")
os.makedirs(OUT, exist_ok=True)
PAGES = {"9x16": (1080, 1920), "3x4": (1080, 1440)}
RED, GOLD, BLUE, GREEN, MUT = "#A82A26", "#B08A46", "#3A6B8A", "#2E7D5B", "#6E6555"

GOOD = [
    ("痛点是真的", "OTA 佣金 15–25%、单房净利不足 30 元、复购仅 15–20%、人房比 0.24→0.14 —— 不依赖 AHL 成功"),
    ("收费与痛点对位", "直连 2% 技术服务费 对 15% 佣金；单店月费仅 ¥960，酒店决策门槛低"),
    ("里程碑已挂钩", "6 月 MVP＋10 家；12 月 100 家商户；18 月 Pre-A —— 不是纯故事"),
]
BAD = [
    ("① 单店年收入算不平", "初装 ¥15,600 ＋ 月费 ¥960×12 ＝ ¥27,120，BP 写 ¥21,120；且与 80 间店那行完全相同"),
    ("② 月费阶梯是空的", "初装六档 ＋ 规模系数 0.5–2.0x 都在，月费只有 ¥960 一个数；15 间按 0.8x 应为 ¥12,000 而非 ¥15,600"),
    ("③ Y2／Y3 像一次性乘法", "500×21,120≈¥1,056万（BP 1,100万）、2,000×21,120≈¥4,224万（BP 4,400万）—— 存量续费复利未体现"),
]
QS = [
    "完整初装＋月费阶梯表？为何 15 间精品民宿与 80 间商务酒店月费同价",
    "10 家试点逐单账：初装／月费／交付人力／模型调用成本 → 真实单店毛利与 CAC",
    "Y2／Y3 收入拆分：一次性初装 vs 经常性月费各多少？12 个月留存率？CAC 回收周期？",
    "SOM「10 亿首年 GMV」与 Y1 收入 ¥210 万 如何对应？2% 费率的 GMV 口径是什么",
    "RevPAR＋15–30%、人房比 −30%、95% 准确率的实测出处：哪几家、哪段时间、对照组",
    "62 个 SKILL 的可用度与 MVP 范围；PMS 对接与数据授权；是否涉代订与支付",
]
GATES = [
    ("6 个月", "MVP 完成 ＋ 首批 10 家接入", "交付能力成立吗？单店真实成本多少？"),
    ("12 个月", "模式验证 ＋ 100 家商户", "留存率、单店毛利、CAC 三张表拿出来"),
    ("18 个月", "Pre-A 轮", "ARR 占比与可复制性，估值才有锚"),
]
COND = [
    ("结构", "分两期：首期 100–150 万（6–8 个月），过闸门再打 350–650 万"),
    ("对赌", "12 个月：100 家商户｜月费留存 ≥80%｜单店毛利 ≥60%｜CAC 回收 ≤6 个月"),
    ("估值锚", "不接受 SaaS 倍数 —— 锚定 Y3 经常性收入（ARR），不锚总收入"),
    ("用途约束", "研发 40% 上限不变；市场拓展 ≤30%；设「每店实施人力」预算上限"),
    ("信息权", "每周经营数据：新增／流失／续费／单店毛利／CAC；月度财报"),
    ("红线", "首期到期仍拿不出 10 家试点逐单账 → 停止后续出资"),
]
RISK = "OTA 反制（平台自建 AI 管家）｜ 护城河薄（80 个 SKILL 是提示词级，复制成本低）｜ 毛利未披露（模型调用＋驻场交付＋支持，占比未知）"

CSS = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#EDE9E0;font-family:"Microsoft YaHei","PingFang SC","Noto Sans CJK SC","Source Han Sans SC",sans-serif;color:#241F1A;-webkit-font-smoothing:antialiased}
.fit{width:1080px;margin:0 auto;transform-origin:50% 0;background:linear-gradient(180deg,#FBF8F2 0%,#F4EFE6 100%)}
.page{width:1080px;padding:40px 52px 32px;background:transparent;transform-origin:50% 0}
.kicker{display:flex;justify-content:space-between;font-size:20px;color:#6E6555;letter-spacing:.05em;margin-bottom:7px}
.rule{height:3px;background:#241F1A;margin:6px 0 13px}
h1{font-size:52px;line-height:1.3;font-weight:800}
h1 .dim{color:#A82A26}
.verdict{background:#241F1A;color:#FBF8F2;border-radius:4px;padding:14px 18px;margin:14px 0 15px}
.verdict .lab{font-size:15px;line-height:1.36;color:#C9BFAC;letter-spacing:.08em}
.verdict .txt{font-size:29px;line-height:1.38;font-weight:800;margin:3px 0 5px}
.verdict .sub{font-size:18px;line-height:1.46;color:#E4DDD0}
.kpi{display:flex;gap:11px;margin-bottom:14px}
.kpi div{flex:1;background:#fff;border:1px solid #D8D0C2;border-left:5px solid #A82A26;padding:9px 12px;border-radius:3px}
.kpi b{display:block;font-size:30px;line-height:1.36;font-weight:800;margin-bottom:1px}
.kpi span{font-size:15px;line-height:1.36;color:#6E6555}
.sec{margin-bottom:15px}
.sec h2{font-size:24px;line-height:1.36;font-weight:800;margin-bottom:8px;padding-bottom:5px;border-bottom:2px solid #241F1A}
.sec h2 .note{font-size:16px;font-weight:400;color:#8A8074;margin-left:9px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}
.card{background:#fff;border:1px solid #D8D0C2;border-radius:3px;padding:10px 12px}
.card .t{font-size:20px;line-height:1.36;font-weight:800;margin-bottom:4px}
.card .d{font-size:16px;line-height:1.46;color:#3B342C}
.card.good{border-top:4px solid #2E7D5B}
.card.bad{border-top:4px solid #A82A26;background:#FDF7F6}
.card.bad .t{color:#A82A26}
.card.cond{border-top:4px solid #B08A46}
.card.cond .t{font-size:18px}
.gates{display:grid;grid-template-columns:repeat(3,1fr);gap:11px}
.gates div{background:#fff;border:1px solid #D8D0C2;border-left:5px solid #2E7D5B;border-radius:3px;padding:10px 12px}
.gates .w{font-size:17px;line-height:1.36;font-weight:800;color:#2E7D5B;margin-bottom:3px}
.gates .t{font-size:19px;line-height:1.38;font-weight:800;margin-bottom:3px}
.gates .d{font-size:16px;line-height:1.44;color:#6E6555}
.qs{display:grid;grid-template-columns:1fr 1fr;gap:4px 22px}
.qs div{display:flex;gap:9px;font-size:17px;line-height:1.46;color:#3B342C;padding:4px 0;border-bottom:1px dashed #D8D0C2}
.qs .n{color:#A82A26;font-weight:800;flex:none}
.risk{background:#F1EBE0;border-radius:3px;padding:11px 14px;font-size:17px;line-height:1.5;color:#3B342C}
.risk b{color:#A82A26}
.foot{display:flex;justify-content:space-between;align-items:flex-end;border-top:2px solid #241F1A;margin-top:11px;padding-top:8px}
.foot .b{font-size:19px;line-height:1.36;font-weight:800}
.foot .it{font-size:12px;line-height:1.5;color:#8A8074;max-width:620px;text-align:right}
.p3 h1{font-size:42px}
.p3 .verdict .txt{font-size:24px}
.p3 .verdict .sub{font-size:16px}
.p3 .kpi b{font-size:25px}
.p3 .kpi span{font-size:14px}
.p3 .sec h2{font-size:22px}
.p3 .card .t{font-size:17px}
.p3 .card .d{font-size:14px}
.p3 .gates .w{font-size:16px}
.p3 .gates .t{font-size:16px}
.p3 .gates .d{font-size:13px}
.p3 .qs div{font-size:14px}
.p3 .risk{font-size:15px}
.p3 .foot .b{font-size:17px}
.p3 .foot .it{font-size:11px}
"""

def build(key):
    W, H = PAGES[key]
    p3 = key == "3x4"
    kpi = "".join([
        '<div><b>500–800万</b><span>种子轮融资额</span></div>',
        '<div><b>100 家／¥210万</b><span>首年目标</span></div>',
        '<div><b>2,000 家／¥4,400万</b><span>第三年预测</span></div>',
        '<div><b>¥960</b><span>单店月费</span></div>',
    ])
    good = "".join('<div class="card good"><div class="t">%s</div><div class="d">%s</div></div>' % x for x in GOOD)
    bad = "".join('<div class="card bad"><div class="t">%s</div><div class="d">%s</div></div>' % x for x in BAD)
    cond = "".join('<div class="card cond"><div class="t">%s</div><div class="d">%s</div></div>' % x for x in COND)
    nq = 6
    qs = "".join('<div><span class="n">Q%d</span><span>%s</span></div>' % (i+1, q) for i, q in enumerate(QS[:nq]))
    parts = []
    parts.append("<div class='page%s'>" % (" p3" if p3 else ""))
    parts.append("<div class='kicker'><span>AHL-LLM · 投资可行性分析</span><span class='r'>依据 BP v5.5（2026-03）</span></div>")
    parts.append("<div class='rule'></div>")
    parts.append("<h1>有条件可投：<br><span class='dim'>小额先行，按闸门分期</span></h1>")
    parts.append("<div class='verdict'><div class='lab'>投资结论（我的判断 · 未定版）</div>"
                 "<div class='txt'>值得小额下注，不值得一次性押注 500–800 万</div>"
                 "<div class='sub'>痛点真实、团队对位、里程碑已挂钩；但单店单位经济在 BP 内部就存在算不平的地方 —— "
                 "这正是唯一不能靠「暂按合理值」糊过去的一环。</div></div>")
    parts.append("<div class='kpi'>" + kpi + "</div>")
    parts.append("<div class='sec'><h2>" + ("一、" if not p3 else "一、") + "值得投的三条</h2><div class='grid3'>" + good + "</div></div>")
    parts.append("<div class='sec'><h2>二、三处算不平<span class='note'>材料内部矛盾，非外部质疑</span></h2>")
    parts.append("<div class='grid3'>" + bad + "</div></div>")
    parts.append("<div class='sec'><h2>三、六个必答问题<span class='note'>拿不到答案就不投</span></h2>")
    parts.append("<div class='qs'>" + qs + "</div></div>")
    if not p3:
        gates = "".join('<div><div class="w">%s</div><div class="t">%s</div><div class="d">%s</div></div>' % x for x in GATES)
        parts.append("<div class='sec'><h2>四、接下来 18 个月的闸门</h2><div class='gates'>" + gates + "</div></div>")
        parts.append("<div class='sec'><h2>五、我建议的投资条件</h2><div class='grid3'>" + cond + "</div></div>")
    else:
        c3 = "".join('<div class="card cond"><div class="t">%s</div><div class="d">%s</div></div>' % x for x in COND[:3])
        parts.append("<div class='sec'><h2>四、我建议的投资条件</h2><div class='grid3'>" + c3 + "</div></div>")
    parts.append("<div class='risk'><b>最大风险</b>：" + RISK + "</div>")
    parts.append("<div class='foot'><span class='b'>ERIC &amp; B166ER</span>")
    parts.append("<span class='it'>来源：《AHL-LLM 去中心化旅行平台商业计划书 V5.5》（内部文件，2026-03，未定版）｜"
                 "文中数字为该 BP 原文口径；结论与建议为我的判断，属未定版结论，引用前须复核</span></div>")
    parts.append("</div>")
    body = "".join(parts)
    return ("<!doctype html><html lang='zh-CN'><head><meta charset='utf-8'><style>" + CSS +
            "</style></head><body><div class='fit' data-h='" + str(H) + "'>" + body + MSM.FITJS + "</body></html>")

def qa(html_path, W, H, out_png, tag):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=["--disable-gpu", "--font-render-hinting=none"])
        ctx = b.new_context(viewport={"width": W, "height": H}, device_scale_factor=2)
        pg = ctx.new_page()
        pg.goto("file:///" + html_path.replace("\\", "/"), wait_until="networkidle")
        pg.wait_for_timeout(700)
        pr = pg.evaluate(MSM.PROBE)
        pg.screenshot(path=out_png, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    scale_ok = pr["scale"] >= 0.999
    content_ok = pr["nText"] >= 60
    size_ok = True
    try:
        from PIL import Image
        with Image.open(out_png) as im:
            size_ok = (im.width == W * 2 and im.height == H * 2)
    except Exception:
        pass
    hard = (pr["ovH"] == 0 and pr["ovV"] == 0 and pr["wideN"] == 0 and pr["clipN"] == 0
            and pr["ovN"] == 0 and pr["outN"] == 0 and pr["owN"] == 0 and scale_ok and content_ok and size_ok)
    print("=== QA %s ===" % tag)
    print("  自然高 %d / 目标 %d ｜ scale=%.3f %s" % (pr["natural"], pr["target"], pr["scale"], "" if scale_ok else "★缩放"))
    print("  溢出 h=%d v=%d ｜ 越界 %d ｜ 裁切 %d ｜ 横溢 %d" % (pr["ovH"], pr["ovV"], pr["wideN"], pr["clipN"], pr["owN"]))
    print("  文本 %d ｜ 重叠 %d ｜ 越出 %d" % (pr["nText"], pr["ovN"], pr["outN"]))
    for o in pr["ov"][:4]:
        print("     重叠:", o)
    print("  -> %s" % ("✅ 通过" if hard else "★ 未通过"))
    return hard

if __name__ == "__main__":
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    res = {}
    for key in ["9x16", "3x4"]:
        if only and key != only:
            continue
        W, H = PAGES[key]
        hp = os.path.join(OUT, "ahl_invest_%s.html" % key)
        with open(hp, "w", encoding="utf-8") as f:
            f.write(build(key))
        png = os.path.join(OUT, "ahl_invest_%s.png" % key)
        res[key] = qa(hp, W, H, png, key)
        print("  产出:", png)
    print("\n全部通过" if all(res.values()) else "\n★ 有未通过项")
