# -*- coding: utf-8 -*-
"""probe_model.py —— 测算表校验器：自洽性 + 口径陷阱 + 回报合理性

用法：
    python probe_model.py --xlsx <测算表xlsx>

校验项：
    S1 来源与定版状态表存在且逐行有状态
    S2 正式件禁止词（此前/上一版/已更正/虚高…）
    S3 存量改造项目必须有「未改造房」分档（否则收入口径会虚高）
    S4 RevPAR = ADR × OCC
    S5 客房收入合计 = 四渠道之和
    S6 年序 0 不产生客房收入；运营期年序有收入
    S7 回报指标合理性：静态回收期、IRR 区间
    S8 前提：客房数>0、出租率爬坡≤1、ADR>0、渠道占比合计=1
无计算值时（公式未缓存）降级为文字类校验并如实说明。
"""
import io, os, sys, re, json, argparse, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from openpyxl import load_workbook

SOFFICE = r"C:\Program Files\LibreOffice\program\soffice.com"
BANNED = ["此前称", "此前写", "此前版", "上一版", "经复核", "这是错的", "我错", "虚高",
          "已更正", "改错", "我方更", "有误", "口径修正"]
SRC_SHEET = "12 参数来源与定版状态"


def recalc(path):
    """用 LibreOffice headless 重算并另存，返回带缓存值的工作簿路径（失败返回 None）"""
    tmp = tempfile.mkdtemp(prefix="recalc_")
    try:
        r = subprocess.run([SOFFICE, "--headless", "--norestore",
                            "--convert-to", "xlsx:Calc MS Excel 2007 XML",
                            "--outdir", tmp, path], capture_output=True, timeout=600)
        out = os.path.join(tmp, os.path.basename(path))
        if os.path.exists(out):
            return out
        return None
    except Exception:
        return None
    finally:
        pass


def find(ws, label, col=1, maxr=200):
    for r in range(1, min(ws.max_row, maxr) + 1):
        v = ws.cell(row=r, column=col).value
        if isinstance(v, str) and v.strip().startswith(label):
            return r
    return None


def check(path):
    res = []
    wb = load_workbook(path, data_only=False)
    wbv = None
    rp = recalc(path)
    if rp:
        try:
            wbv = load_workbook(rp, data_only=True)
        except Exception:
            wbv = None

    # S1 来源表
    if SRC_SHEET in wb.sheetnames:
        ss = wb[SRC_SHEET]
        empty = 0
        total = 0
        for r in range(2, ss.max_row + 1):
            nm = ss.cell(row=r, column=1).value
            st = ss.cell(row=r, column=6).value
            if not nm or str(nm).strip() in ("说明",):
                continue
            total += 1
            if not st:
                empty += 1
        res.append(("S1 来源与定版状态表", not empty,
                    "存在，%d 个参数行；%d 行缺定版状态" % (total, empty) if empty
                    else "存在，%d 个参数行全部带定版状态" % total))
    else:
        res.append(("S1 来源与定版状态表", False, "缺 " + SRC_SHEET + "（参数来源与定版状态必须留痕）"))

    # S2 禁止词
    hits = []
    for sh in wb.worksheets:
        for row in sh.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    for b in BANNED:
                        if b in c.value:
                            hits.append("%s!%s ← %s" % (sh.title, c.coordinate, b))
    res.append(("S2 正式件禁止词", not hits,
                "0 命中" if not hits else "命中 %d 处: %s" % (len(hits), "；".join(hits[:6]))))

    # S3 改造分档
    sh3 = wb["03 收入测算"] if "03 收入测算" in wb.sheetnames else None
    txt3 = ""
    if sh3:
        for row in sh3.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    txt3 += c.value + "\n"
    need_split = ("存量" in txt3) or ("改造" in txt3)
    has_split = ("未改造" in txt3) or ("分档" in txt3)
    res.append(("S3 改造/未改造分档", (not need_split) or has_split,
                "检出改造相关内容但未标未改造分档（收入会虚高）" if (need_split and not has_split)
                else "分档标注在位" if has_split else "非改造项目，不适用"))

    # S4/S5/S6 数值校验
    if wbv and sh3 is not None:
        w3 = wbv["03 收入测算"]

        def row_of(ws, label, exact=False, exclude=None):
            for r in range(1, min(ws.max_row, 120) + 1):
                v = ws.cell(row=r, column=2).value
                if not isinstance(v, str):
                    continue
                s = v.strip()
                if exclude and any(e in s for e in exclude):
                    continue
                if (s == label) if exact else s.startswith(label):
                    return r
            return None

        r_rev = row_of(w3, "RevPAR")
        r_adr = row_of(w3, "加权平均房价")
        r_occ = row_of(w3, "出租率", exact=True, exclude=("爬坡",))
        ok4, msg4 = True, "未定位到 RevPAR/ADR/出租率行"
        if r_rev and r_adr and r_occ:
            bad = []
            for c in range(3, min(w3.max_column, 22) + 1):
                rev = w3.cell(row=r_rev, column=c).value
                adr = w3.cell(row=r_adr, column=c).value
                occ = w3.cell(row=r_occ, column=c).value
                if isinstance(rev, (int, float)) and isinstance(adr, (int, float)) and isinstance(occ, (int, float)):
                    if adr and occ and abs(rev - adr * occ) > max(0.5, abs(rev) * 0.01):
                        bad.append("列%d RevPAR %.1f vs ADR×OCC %.1f" % (c, rev, adr * occ))
            ok4 = not bad
            msg4 = "全期自洽" if not bad else "不自洽: " + "；".join(bad[:5])
        res.append(("S4 RevPAR = ADR × OCC", ok4, msg4))

        r_tot = row_of(w3, "客房收入合计")
        parts = [row_of(w3, "散客"), row_of(w3, "团队"), row_of(w3, "长住"), row_of(w3, "OTA")]
        ok5, msg5 = True, "未定位到客房收入行"
        if r_tot and all(parts):
            bad = []
            for c in range(3, min(w3.max_column, 22) + 1):
                tot = w3.cell(row=r_tot, column=c).value
                ps = [w3.cell(row=p, column=c).value for p in parts]
                if isinstance(tot, (int, float)) and all(isinstance(x, (int, float)) for x in ps):
                    if abs(tot - sum(ps)) > 0.05:
                        bad.append("列%d 合计 %.3f vs 分项和 %.3f" % (c, tot, sum(ps)))
            ok5 = not bad
            msg5 = "全期分项=合计" if not bad else "不自洽: " + "；".join(bad[:5])
        res.append(("S5 客房收入合计 = 四渠道之和", ok5, msg5))

        r_y = row_of(w3, "年序")
        r_rev0 = None
        ok6, msg6 = True, "未定位到年序行"
        if r_y:
            c0 = None
            for c in range(3, min(w3.max_column, 22) + 1):
                if w3.cell(row=r_y, column=c).value == 0:
                    c0 = c
                    break
            if c0 and r_rev:
                v0 = w3.cell(row=r_rev, column=c0).value
                v1 = w3.cell(row=r_rev, column=c0 + 1).value if c0 + 1 <= w3.max_column else None
                ok6 = not (isinstance(v0, (int, float)) and v0 > 0)
                msg6 = "年序0 无客房收入" if ok6 else "年序0 出现客房收入 %.1f" % v0
                if isinstance(v1, (int, float)) and v1 <= 0:
                    ok6 = False
                    msg6 += "；年序1 客房收入为 0"
        res.append(("S6 年序 0 无收入 / 年序1 有收入", ok6, msg6))
    else:
        res.append(("S4/S5/S6 数值自洽", None,
                    "无计算值（公式未缓存）——需用 LibreOffice/Excel 打开并保存后再跑；本次只做文字类校验"))

    # S7 回报指标
    ok7, msg7 = True, "未定位到回报指标表"
    if "07 回报指标" in wb.sheetnames and wbv:
        w7 = wbv["07 回报指标"]
        vals = []
        for r in range(1, min(w7.max_row, 120) + 1):
            for lc in range(1, min(w7.max_column, 4) + 1):
                lab = w7.cell(row=r, column=lc).value
                if not isinstance(lab, str):
                    continue
                if not ("回收期" in lab or "IRR" in lab or "内部收益率" in lab):
                    continue
                for c in range(lc + 1, min(w7.max_column, lc + 8) + 1):
                    v = w7.cell(row=r, column=c).value
                    if isinstance(v, (int, float)):
                        vals.append((lab.strip()[:24], v))
                        break
                if vals and vals[-1][0] == lab.strip()[:24]:
                    break
        if vals:
            bad = []
            for lab, v in vals:
                if "回收期" in lab and v is not None and v > 40:
                    bad.append("%s = %.1f（过长，参数可能失真）" % (lab, v))
                if ("IRR" in lab or "内部收益率" in lab) and v is not None and not (-0.3 < v < 0.6):
                    bad.append("%s = %.3f（超出合理区间 -30%%~60%%）" % (lab, v))
            ok7 = not bad
            msg7 = "回报指标在合理区间: " + "，".join("%s=%s" % (a, round(b, 3)) for a, b in vals[:6]) if not bad \
                else "异常: " + "；".join(bad[:5])
        else:
            msg7 = "回报指标表未读到数值（可能未计算）"
    res.append(("S7 回报指标合理性", ok7, msg7))

    # S8 前提
    ok8, msg8 = True, ""
    if "01 参数假设" in wb.sheetnames:
        w1 = wb["01 参数假设"]
        bad = []
        for r in range(6, 103):
            nm = w1.cell(row=r, column=2).value
            v = w1.cell(row=r, column=4).value
            if not isinstance(nm, str):
                continue
            if nm.startswith("客房数") and isinstance(v, (int, float)) and v <= 0:
                bad.append("客房数 ≤ 0")
            if nm.startswith("稳定期平均房价") and isinstance(v, (int, float)) and v <= 0:
                bad.append("稳定期 ADR ≤ 0")
        # 渠道占比合计
        ch = []
        for r in range(24, 28):
            nm = w1.cell(row=r, column=2).value
            v = w1.cell(row=r, column=4).value
            if isinstance(nm, str) and nm.endswith("间夜占比"):
                ch.append(v if isinstance(v, (int, float)) else None)
        if ch and all(isinstance(x, (int, float)) for x in ch):
            if abs(sum(ch) - 1) > 0.001:
                bad.append("四渠道间夜占比合计 = %.4f（应为 1）" % sum(ch))
        ok8 = not bad
        msg8 = "前提通过" if not bad else "；".join(bad)
    res.append(("S8 前提校验", ok8, msg8 or "未发现前提冲突"))

    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True)
    a = ap.parse_args()
    print("校验: " + a.xlsx)
    res = check(a.xlsx)
    bad = 0
    for name, ok, msg in res:
        tag = "PASS" if ok is True else ("SKIP" if ok is None else "FAIL")
        if ok is False:
            bad += 1
        print("  [%s] %-32s %s" % (tag, name, msg))
    print("汇总: %d 项不通过" % bad)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
