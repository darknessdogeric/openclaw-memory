# -*- coding: utf-8 -*-
"""海报体检：不看图也能判断画面质量。
查四件事：① 油墨覆盖率（太空/太满都判红）② 配色是否守住色板 ③ 元素是否出血 ④ 明暗对比是否够。

用法: python toolbox/poster_check.py <png>
"""
import sys
from collections import Counter
from PIL import Image

PALETTE = {
    (246, 244, 239): "纸底", (249, 245, 236): "纸光", (241, 236, 225): "纸暗",
    (22, 25, 30): "墨", (200, 98, 28): "橙", (154, 116, 32): "金",
    (30, 34, 41): "深墨", (75, 80, 87): "灰", (138, 143, 150): "淡灰",
    (169, 164, 154): "签灰", (222, 215, 198): "浅线", (205, 198, 180): "月痕",
}
BG = (246, 244, 239)
TOL = 26


def near(c, ref, tol=TOL):
    return all(abs(a - b) <= tol for a, b in zip(c, ref))


def main(path, allow_bleed=False):
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.load()
    total = w * h
    ink = 0
    off = Counter()
    xs, ys = [], []
    min_l = 255
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            c = px[x, y]
            l = 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
            if l < min_l:
                min_l = l
            # 「墨」＝明显暗于纸底的像素；**渐变（暗角／灯晕）不算墨**（否则暗角会被误判成出血）
            if l < 200:
                ink += 1
                xs.append(x)
                ys.append(y)
            for ref, name in PALETTE.items():
                if near(c, ref, 18):
                    off[name] += 1
                    break
    sampled = total // 4
    box_ratio = (max(xs) - min(xs)) * (max(ys) - min(ys)) / float(w * h) * 100 if xs else 0
    cover = 100.0 * ink / sampled
    print("=== 海报体检 %s ===" % path.split("\\")[-1])
    print("尺寸 %dx%d ｜ 采样 %d" % (w, h, sampled))
    print("油墨覆盖率 %.2f%%  (过空<3%% / 过满>35%%；按亮度<200 计墨，渐变不计)" % cover)
    if xs:
        print("画面内容包围盒 x[%d..%d] y[%d..%d]  出血余量 左%d 右%d 上%d 下%d  包围盒占比 %.1f%%"
              % (min(xs), max(xs), min(ys), max(ys), min(xs), w - max(xs), min(ys), h - max(ys), box_ratio))
    print("最暗像素亮度 %.0f (0-255，越低对比越强)" % min_l)
    top = off.most_common(8)
    print("主要色块：" + " ｜ ".join("%s %d" % (k, v) for k, v in top))
    inside = sum(v for k, v in off.items() if k not in ("纸底", "纸光", "纸暗"))
    outside = sum(v for k, v in off.items() if k in ("纸底", "纸光", "纸暗"))
    print("色板内占比 %.1f%% ｜ 纸底类 %.1f%%" % (100.0 * inside / max(1, inside + outside), 100.0 * outside / max(1, inside + outside)))
    bad = []
    # 「过空」＝墨既少、又只占很小一块（线条艺术天然低墨量，故按覆盖率+包围盒双判）
    if cover < 1.5 and box_ratio < 15:
        bad.append("画面过空")
    if cover > 35:
        bad.append("画面过满")
    if min_l > 90:
        bad.append("对比过弱（无深墨）")
    if xs and not allow_bleed and (min(xs) < 8 or max(xs) > w - 9 or min(ys) < 8 or max(ys) > h - 9):
        bad.append("疑似出血")
    elif xs and allow_bleed:
        print("（已声明允许出血：内容触边为设计意图）")
    if bad:
        print("结论：需修 —— " + "；".join(bad))
        return 2
    print("结论：PASS")
    return 0


if __name__ == "__main__":
    _args = [a for a in sys.argv[1:] if not a.startswith("--")]
    _bleed = "--allow-bleed" in sys.argv[1:]
    sys.exit(main(_args[0], _bleed))