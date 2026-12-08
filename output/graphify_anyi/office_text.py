# -*- coding: utf-8 -*-
"""office_text.py - 高速 Office 文档取文（zip 直读，不依赖 LibreOffice）
支持 docx / xlsx / pptx；xls 回退到 LibreOffice
输出：与原目录同构的纯文本目录，每个文件一行「原文件：<绝对路径>」头
"""
import io, os, sys, re, zipfile, shutil, subprocess, html
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

def _t(el):
    out = []
    for node in el.iter():
        if node.tag == W + "t" and node.text:
            out.append(node.text)
        elif node.tag == W + "tab":
            out.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out)

def docx_text(path):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    txt = re.sub(r"<[^>]+>", "", xml)
    txt = html.unescape(txt)
    txt = re.sub(r"[ \t]+\n", "\n", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt)
    return txt.strip()

def pptx_text(path):
    lines = []
    with zipfile.ZipFile(path) as z:
        slides = sorted([n for n in z.namelist() if re.match(r"ppt/slides/slide\d+\.xml$", n)],
                        key=lambda n: int(re.findall(r"\d+", n)[-1]))
        for s in slides:
            xml = z.read(s).decode("utf-8", "replace")
            txt = html.unescape(re.sub(r"<[^>]+>", "", xml)).strip()
            if txt:
                lines.append("## 幻灯 " + s.split("/")[-1].replace(".xml", "") + "\n" + txt)
    return "\n\n".join(lines)

def xlsx_text(path):
    rows_out = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        shared = []
        if "xl/sharedStrings.xml" in names:
            sx = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
            for si in re.findall(r"<si>(.*?)</si>", sx, re.S):
                shared.append(html.unescape(re.sub(r"<[^>]+>", "", si)))
        sheets = sorted([n for n in names if re.match(r"xl/worksheets/sheet\d+\.xml$", n)])
        for sh in sheets:
            rows_out.append("## 工作表 " + sh.split("/")[-1].replace(".xml", ""))
            xml = z.read(sh).decode("utf-8", "replace")
            for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
                cells = []
                for c in re.findall(r"<c([^>]*)>(.*?)</c>", row, re.S):
                    attrs, body = c
                    v = re.search(r"<v>(.*?)</v>", body, re.S)
                    t = re.search(r"<is>.*?<t[^>]*>(.*?)</t>", body, re.S)
                    val = ""
                    if t:
                        val = html.unescape(re.sub(r"<[^>]+>", "", t.group(1)))
                    elif v:
                        val = v.group(1)
                        if 't="s"' in attrs:
                            try:
                                val = shared[int(val)]
                            except Exception:
                                pass
                    cells.append(val)
                line = " | ".join(cells).strip()
                if line.strip(" |"):
                    rows_out.append(line)
    return "\n".join(rows_out).strip()

def xls_text(path):
    soffice = r"C:\Program Files\LibreOffice\program\soffice.com"
    tmp = path + ".lo_tmp"
    os.makedirs(tmp, exist_ok=True)
    try:
        subprocess.run([soffice, "--headless", "--convert-to", "csv", "--outdir", tmp, path],
                       capture_output=True, timeout=180)
        cands = [os.path.join(tmp, f) for f in os.listdir(tmp) if f.endswith(".csv")]
        if not cands:
            return ""
        return open(cands[0], encoding="utf-8", errors="replace").read()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

EXTRACTORS = {".docx": docx_text, ".pptx": pptx_text, ".xlsx": xlsx_text, ".xls": xls_text}

def convert_tree(src_root, dst_root, exts=(".docx", ".pptx", ".xlsx", ".xls")):
    n = 0; empty = 0; err = 0
    for b, ds, fs in os.walk(src_root):
        for f in fs:
            e = os.path.splitext(f)[1].lower()
            if e not in exts:
                continue
            p = os.path.join(b, f)
            rel = os.path.relpath(p, src_root)
            outp = os.path.join(dst_root, rel.rsplit(".", 1)[0] + "__extracted.txt")
            os.makedirs(os.path.dirname(outp), exist_ok=True)
            try:
                txt = EXTRACTORS[e](p)
            except Exception as ex:
                err += 1
                continue
            if not txt.strip():
                empty += 1
                continue
            with open(outp, "w", encoding="utf-8", newline="\n") as w:
                w.write("原文件：" + p + "\n\n" + txt + "\n")
            n += 1
    return n, empty, err

if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    n, empty, err = convert_tree(src, dst)
    print("%s → %s ｜ 提取 %d ｜ 空 %d ｜ 失败 %d" % (src, dst, n, empty, err))
