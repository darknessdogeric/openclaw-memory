# -*- coding: utf-8 -*-
"""Word 件单字尾行（吊尾）自动修复：渲染 -> 定位 -> 在末字前插入不换行空格 -> 重渲染复检
原理：中文无词边界，Word 会在任意字符间断行；把段落最后一个字与前字用 NBSP 绑住，
      末行就不会只剩一个字。同步回写 Markdown 源，保证 md 与 docx 一致。
"""
import sys, os, re, glob, subprocess, shutil, tempfile
sys.stdout.reconfigure(encoding="utf-8")
import pypdf, docx

SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"

def to_pdf(docx_path, outdir, prof):
    p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                          "--convert-to", "pdf", "--outdir", outdir, docx_path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=300)
    except subprocess.TimeoutExpired:
        p.kill(); return None
    cand = os.path.join(outdir, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")
    return cand if os.path.exists(cand) else None

def scan(pdf):
    """返回 [(单字符, 前一行尾部12字)]"""
    r = pypdf.PdfReader(pdf)
    hits = []
    for page in r.pages:
        lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
        for i, ln in enumerate(lines):
            if len(ln) == 1 and i > 0 and lines[i-1]:
                hits.append((ln, lines[i-1][-12:]))
    return hits

def patch_docx(path, hits):
    d = docx.Document(path)
    paras = []
    for p in d.paragraphs:
        paras.append(p)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    paras.append(p)
    n = 0
    used = set()
    for ch, tail in hits:
        if ch in ("\u2022", "\u2013", "\u2014", "\uff5c", "\uff5e", ":", "|", "."):
            continue
        target = tail[-1:] + ch
        for i, p in enumerate(paras):
            if i in used:
                continue
            runs = p.runs
            if not runs:
                continue
            full = "".join(r.text for r in runs)
            if not full.endswith(target):
                continue
            if tail[:-1] and tail[:-1] not in full:
                continue
            last = runs[-1]
            if not last.text.endswith(ch):
                continue
            last.text = last.text[:-1] + NB + ch
            used.add(i); n += 1
            break
    if n:
        d.save(path)
    return n

def patch_md(path, hits):
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    n = 0
    for ch, tail in hits:
        target = tail[-1:] + ch
        for i, ln in enumerate(lines):
            if target in ln and (not tail[:-1] or tail[:-1] in ln):
                lines[i] = ln.replace(target, tail[-1:] + NB + ch, 1)
                n += 1
                break
    if n:
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    return n

def main():
    files = sys.argv[1:]
    tmp = tempfile.mkdtemp(prefix="orphanfix_")
    prof = tempfile.mkdtemp(prefix="lo_").replace("\\", "/")
    for f in files:
        src = os.path.join(D, f)
        md = src[:-5] + ".md"
        if not os.path.exists(src):
            print("MISSING", f); continue
        pdf = to_pdf(src, tmp, prof)
        if not pdf:
            print("NOPDF", f); continue
        hits = scan(pdf)
        print("%-58s pages-scan hits=%d" % (f[:58], len(hits)))
        if not hits:
            continue
        a = patch_docx(src, hits)
        b = patch_md(md, hits)
        print("   patched docx paragraphs=%d  md lines=%d" % (a, b))
        pdf2 = to_pdf(src, tmp, prof)
        if pdf2:
            hits2 = scan(pdf2)
            print("   after fix hits=%d" % len(hits2))
            for x in hits2[:6]:
                print("      remain:", x)
    shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
