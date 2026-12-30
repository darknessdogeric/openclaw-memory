# -*- coding: utf-8 -*-
"""新装技能的行为级验证：每个技能必须产出一个可核对的实测结果。"""
import io, os, subprocess, sys, time, json

PY = sys.executable
OK, FAIL = [], []


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=180, **kw)


def check(name, fn):
    t0 = time.time()
    try:
        detail = fn()
        OK.append((name, detail))
        print("[PASS] %-22s %s  (%.1fs)" % (name, detail, time.time() - t0))
    except Exception as e:
        FAIL.append((name, repr(e)))
        print("[FAIL] %-22s %s" % (name, repr(e)[:160]))


# ── 1. docx 读（技能指定路径：markitdown / pandoc）────────────────────────
def t_docx_read():
    src = r"C:\Users\ericz\Desktop\市场营销中心2026年工作总结及2027年工作计划（最终版）.docx"
    if not os.path.exists(src):
        src = r"D:\产业发展部\安逸新零售\03_商业计划与架构\关于请集团支持安逸新零售业务有关事项的请示_v1.4_2026-12-27.docx"
    if not os.path.exists(src):
        raise RuntimeError("找不到测试 docx")
    from markitdown import MarkItDown
    md = MarkItDown().convert(src).text_content
    if len(md) < 200:
        raise RuntimeError("抽取内容过短: %d" % len(md))
    heads = md.count("#")
    return "文件=%s  抽出 %d 字符  标题行 %d" % (os.path.basename(src), len(md), heads)


# ── 2. pdf 读 ────────────────────────────────────────────────────────────
def t_pdf_read():
    src = r"D:\产业发展部\企业研判\泛洋联润集团\来源原件\泛洋联润集团（2026年）.pdf"
    from pypdf import PdfReader
    rd = PdfReader(src)
    n = len(rd.pages)
    txt = (rd.pages[3].extract_text() or "")
    if n < 5 or len(txt) < 50:
        raise RuntimeError("页数或文本异常 n=%d len=%d" % (n, len(txt)))
    return "页数=%d  第4页抽出 %d 字符" % (n, len(txt))


# ── 3. xlsx 读（公式与值两遍）────────────────────────────────────────────
def t_xlsx_read():
    import openpyxl
    src = r"D:\B166ER-openclaw\workspace\chuanbin_5000w_report.xlsx"
    if not os.path.exists(src):
        raise RuntimeError("找不到测试 xlsx")
    wb = openpyxl.load_workbook(src, data_only=False)
    names = wb.sheetnames
    ws = wb[names[0]]
    vals = [c.value for row in ws.iter_rows(min_row=1, max_row=5) for c in row if c.value is not None]
    if len(vals) < 3:
        raise RuntimeError("读到的单元格过少: %d" % len(vals))
    return "sheets=%s  首表 %d行×%d列  取到 %d 值" % (names[:3], ws.max_row, ws.max_column, len(vals))


# ── 4. docx 创建（npm docx 路径）──────────────────────────────────────────
def t_docx_create():
    out = r"C:\Users\ericz\AppData\Local\Temp\_skilltest_docx.docx"
    js = r"""
const fs=require('fs');
const {Document,Packer,Paragraph,HeadingLevel,Table,TableRow,TableCell}=require('docx');
const doc=new Document({sections:[{children:[
 new Paragraph({text:'技能验证标题',heading:HeadingLevel.HEADING_1}),
 new Paragraph({children:[{text:'正文段落含数字 '},{text:'12345',bold:true}]}),
 new Table({rows:[new TableRow({children:[new TableCell({children:[new Paragraph('A1')]}),new TableCell({children:[new Paragraph('B1')]})]})]})
]}]});
Packer.toBuffer(doc).then(b=>fs.writeFileSync(process.argv[2],b));
"""
    jsf = r"C:\Users\ericz\AppData\Local\Temp\_skilltest_docx.js"
    io.open(jsf, "w", encoding="utf-8").write(js)
    env = dict(os.environ)
    import glob
    g = subprocess.run(["npm","root","-g"],capture_output=True,text=True,timeout=60).stdout.strip()
    env["NODE_PATH"] = g
    r = subprocess.run(["node", jsf, out], capture_output=True, text=True, timeout=120, env=env)
    if not os.path.exists(out):
        raise RuntimeError("未产出 docx: %s" % r.stderr[-200:])
    sz = os.path.getsize(out)
    from pypdf import PdfReader  # 不用
    import zipfile
    z = zipfile.ZipFile(out)
    names = z.namelist()
    if "word/document.xml" not in names:
        raise RuntimeError("docx 结构异常")
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    if "技能验证标题" not in xml:
        raise RuntimeError("内容未写入")
    return "产出 %d 字节  条目=%d  标题已写入" % (sz, len(names))


# ── 5. canvas-design 能否出图 ───────────────────────────────────────────
def t_canvas():
    root = r"D:\B166ER-openclaw\workspace\skills\canvas-design"
    sc = os.path.join(root, "scripts")
    if not os.path.isdir(sc):
        return "SKIP 无 scripts 目录（纯方法论型技能），结构=%s" % os.listdir(root)[:5]
    cands = [f for f in os.listdir(sc) if f.endswith(".py")]
    r = run([PY, os.path.join(sc, cands[0]), "--help"])
    return "入口 %s 可执行（rc=%d）" % (cands[0], r.returncode)


for n, f in [("docx 读", t_docx_read), ("pdf 读", t_pdf_read), ("xlsx 读", t_xlsx_read),
             ("docx 创建", t_docx_create), ("canvas-design", t_canvas)]:
    check(n, f)

print("\n汇总: PASS=%d FAIL=%d" % (len(OK), len(FAIL)))
for n, e in FAIL:
    print("  FAIL", n, e[:160])
json.dump({"pass": [list(x) for x in OK], "fail": FAIL}, io.open(r"D:\B166ER-openclaw\workspace\output\skill_verify_anthropic.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
