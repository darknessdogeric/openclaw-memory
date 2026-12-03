# -*- coding: utf-8 -*-
"""probe_h3.py —— H3 底图版海报的构图探针（人物必须落在光柱正中）

与 probe_compose.py 的分工：probe_compose 量的是 CSS 合成版的光柱/人物矩形；
本脚本量的是「AI 底图」里真实的光柱与人形剪影 —— 用亮度剖面找光柱中心，
再在光柱内找最暗列（人形剪影），两者偏差即「人是否站在光里」。
"""
import io, os, sys
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

DX_LIMIT_PX = 30      # 2160 画幅下 1.4% 以内视为居中
TEXT_MEAN_MAX = 55    # 文字区背景平均亮度上限（越低越压得住亮字）


def probe(png, w_sample=180):
    from PIL import Image
    im = Image.open(png).convert("L")
    W, H = im.size
    sm = im.resize((w_sample, int(w_sample * H / W)))
    w, h = sm.size
    px = sm.load()
    out = {"size": (W, H), "beam_c": None, "fig_x": None, "dx_px": None,
           "text_mean": None, "fig_bottom": None, "ok": False, "notes": []}

    top = range(int(h * 0.03), int(h * 0.30))
    cols = [sum(1 for y in top if px[x, y] >= 150) for x in range(w)]
    mx = max(cols)
    xs = [x for x, c in enumerate(cols) if c >= max(2, int(mx * 0.5))]
    if not xs:
        out["notes"].append("未检出光柱")
        return out
    bl, br = min(xs), max(xs)
    bc = (bl + br) / 2.0
    out["beam_c"] = bc / w

    lo = max(0, int(bc - (br - bl) * 0.20))
    hi = min(w, int(bc + (br - bl) * 0.20))
    prof = []
    for x in range(lo, hi):
        s = sum(px[x, y] for y in range(int(h * 0.10), int(h * 0.46)))
        n = max(1, int(h * 0.46) - int(h * 0.10))
        prof.append((x, s / n))
    if prof:
        dx_ = min(prof, key=lambda t: t[1])
        avg = sum(v for _, v in prof) / len(prof)
        out["fig_x"] = dx_[0] / w
        out["dx_px"] = (dx_[0] - bc) / w * W
        out["contrast"] = round(avg - dx_[1], 1)

    vals = [px[x, y] for x in range(w) for y in range(int(h * 0.72), h, 6)]
    out["text_mean"] = round(sum(vals) / max(1, len(vals)), 1)

    foot = None
    for y in range(int(h * 0.30), int(h * 0.70)):
        seg = [px[x, y] for x in range(max(0, int(bc - 14)), min(w, int(bc + 14)))]
        if sum(seg) / max(1, len(seg)) < 26:
            foot = y
            break
    out["fig_bottom"] = (foot / h) if foot is not None else None

    if out["dx_px"] is None or abs(out["dx_px"]) > DX_LIMIT_PX:
        out["notes"].append("人物偏离光柱中心 %.0f px" % (out["dx_px"] or -1))
    if out["text_mean"] is None or out["text_mean"] > TEXT_MEAN_MAX:
        out["notes"].append("文字区背景偏亮 %.1f" % (out["text_mean"] or -1))
    out["ok"] = not out["notes"]
    return out


if __name__ == "__main__":
    for a in sys.argv[1:]:
        r = probe(a)
        print("%s -> %s" % (os.path.basename(a), "通过" if r["ok"] else "未过 " + "；".join(r["notes"])))
        print("   尺寸 %s ｜ 光柱中心 %.3f ｜ 人形 %.3f ｜ 偏差 %.0f px ｜ 文字区均值 %s ｜ 人形底部 %s"
              % (r["size"], r["beam_c"] or -1, r["fig_x"] or -1, r["dx_px"] or -1,
                 r["text_mean"], ("%.1f%%" % (r["fig_bottom"] * 100)) if r["fig_bottom"] else "未检出"))
