# -*- coding: utf-8 -*-
"""build_model.py —— 由 spec 驱动标准模版生成测算表（只填参数，不改模版结构）

用法：
    python build_model.py --spec spec.json --outdir "D:\\产业发展部\\项目\\<项目名>\\测算"

spec.json 结构：
{
  "name": "项目名",
  "template": "有限服务" | "全服务",
  "out_name": "xxx_测算_v1.0.xlsx",
  "params": { "客房数": 168, "年租金": 320, ... },
  "sources": { "客房数": {"source": "物业图纸", "as_of": "2026-12-01", "status": "未定版（讨论）", "confidence": "中"} },
  "notes": "表头说明"
}
"""
import io, os, sys, json, shutil, argparse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
from openpyxl import load_workbook

TPL_DIR = r"D:\产业发展部\改造测算\标准模版"
SRC_SHEET = "12 参数来源与定版状态"
BANNED = ["此前", "上一版", "已更正", "这是错的", "我错", "虚高", "口径修正"]


def tpl_path(template):
    n = "有限服务" if "有限" in template else "全服务"
    return os.path.join(TPL_DIR, "酒店投资经营测算模板_%s_v1.1.xlsx" % n)


def param_rows(ws):
    out = {}
    for r in range(6, 103):
        nm = ws.cell(row=r, column=2).value
        if nm:
            out[str(nm).strip()] = r
    return out


def build(spec, outdir):
    src = tpl_path(spec.get("template", "有限服务"))
    if not os.path.exists(src):
        raise SystemExit("找不到模版: " + src)
    os.makedirs(outdir, exist_ok=True)
    name = spec.get("out_name") or ((spec.get("name") or "项目") + "_测算_v1.0.xlsx")
    dst = os.path.join(outdir, name)
    shutil.copy2(src, dst)
    wb = load_workbook(dst, data_only=False)
    ws = wb["01 参数假设"]
    rows = param_rows(ws)
    params = spec.get("params", {})
    written, skipped = [], []
    for k, v in params.items():
        if k in rows:
            ws.cell(row=rows[k], column=4).value = v
            written.append(k)
        else:
            skipped.append(k)
    if spec.get("brand"):
        ws.cell(row=6, column=4).value = spec["brand"]
        written.append("品牌选择（安逸集团）")
    # 来源与定版状态表
    if SRC_SHEET in wb.sheetnames:
        del wb[SRC_SHEET]
    ss = wb.create_sheet(SRC_SHEET)
    ss.append(["参数名称", "取值", "单位", "来源", "数据时点(as-of)", "定版状态", "置信度"])
    srcs = spec.get("sources", {})
    for k in sorted(set(list(params.keys()) + list(srcs.keys()))):
        r = rows.get(k)
        unit = ""
        if r:
            unit = str(ws.cell(row=r, column=3).value or "")
        val = params.get(k, ws.cell(row=r, column=4).value if r else "")
        if isinstance(val, str) and val.startswith("="):
            val = "(预设带出)"
        s = srcs.get(k, {})
        ss.append([k, val, unit, s.get("source", "未标注"), s.get("as_of", "未标注"),
                   s.get("status", "未定版"), s.get("confidence", "待定")])
    if spec.get("notes"):
        ss.append([])
        ss.append(["说明", spec["notes"]])
    # 禁止词自检（写入前拦一次）
    hits = []
    for sh in wb.worksheets:
        for row in sh.iter_rows():
            for c in row:
                if isinstance(c.value, str):
                    for b in BANNED:
                        if b in c.value:
                            hits.append("%s!%s ← %s" % (sh.title, c.coordinate, b))
    if hits:
        raise SystemExit("禁止词命中（正式件不得叙述改了什么），已中止：\n" + "\n".join(hits[:12]))
    wb.save(dst)
    print("已生成: %s" % dst)
    print("写入参数 %d 项；未匹配参数名 %d 个: %s" % (len(written), len(skipped), skipped[:8]))
    print("来源表: %s（%d 行）" % (SRC_SHEET, ws.max_row))
    return dst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--outdir", required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding="utf-8"))
    build(spec, a.outdir)


if __name__ == "__main__":
    main()
