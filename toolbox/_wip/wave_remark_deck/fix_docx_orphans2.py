# -*- coding: utf-8 -*-
"""Word 孤字尾行修复 v2：支持段落中间的单字行（不只段尾），多轮迭代到收敛"""
import sys, os, subprocess, shutil, tempfile
sys.stdout.reconfigure(encoding="utf-8")
import pypdf, docx
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"

def to_pdf(path, outdir, prof):
    p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                          "--convert-to", "pdf", "--outdir", outdir, path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=300)
    except subprocess.TimeoutExpired:
        p.kill(); return None
    c = os.path.join(outdir, os.path.splitext(os.path.basename(path))[0] + ".pdf")
    return c if os.path.exists(c) else None

def scan(pdf):
    r = pypdf.PdfReader(pdf); hits = []
    for page in r.pages:
        lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
        for i, ln in enumerate(lines):
            if len(ln) == 1 and i > 0 and lines[i-1]:
                hits.append((ln, lines[i-1][-14:]))
    return hits

def all_paras(d):
    ps = list(d.paragraphs)
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                ps.extend(c.paragraphs)
    return ps

def insert_nbsp(par, idx):
    """在段落字符索引 idx 之前插入 NBSP"""
    acc = 0
    for r in par.runs:
        L = len(r.text)
        if idx <= acc + L - 1 or (idx == acc + L and L == 0):
            pos = idx - acc
            if pos < 0 or pos > len(r.text):
                return False
            if pos > 0 and r.text[pos-1] == NB:
                return False
            r.text = r.text[:pos] + NB + r.text[pos:]
            return True
        acc += L
    # 落在末尾：插到最后一个 run 末尾
    if par.runs:
        last = par.runs[-1]
        if not last.text.endswith(NB):
            last.text = last.text + NB
            return True
    return False

def patch(path, hits):
    d = docx.Document(path)
    paras = all_paras(d)
    n = 0
    for ch, tail in hits:
        target = tail[-1:] + ch
        for p in paras:
            full = "".join(r.text for r in p.runs)
            if not full or target not in full:
                continue
            if len(tail) > 2 and tail[:-1] not in full:
                continue
            idx = full.find(target)
            if idx < 0:
                continue
            if insert_nbsp(p, idx):
                n += 1
            break
    if n:
        d.save(path)
    return n

def patch_md(path, hits):
    if not os.path.exists(path):
        return 0
    lines = open(path, encoding="utf-8").read().split("\n")
    n = 0
    for ch, tail in hits:
        target = tail[-1:] + ch
        for i, ln in enumerate(lines):
            if target in ln and (len(tail) <= 2 or tail[:-1] in ln):
                lines[i] = ln.replace(target, tail[-1:] + NB + ch, 1)
                n += 1
                break
    if n:
        open(path, "w", encoding="utf-8").write("\n".join(lines))
    return n

def main():
    for f in sys.argv[1:]:
        src = os.path.join(D, f); md = src[:-5] + ".md"
        if not os.path.exists(src):
            print("MISSING", f); continue
        tmp = tempfile.mkdtemp(prefix="fix2_"); prof = tempfile.mkdtemp(prefix="lo_").replace("\\", "/")
        for it in range(4):
            pdf = to_pdf(src, tmp, prof)
            if not pdf:
                print("NOPDF", f); break
            hits = scan(pdf)
            print("%-56s pass%d hits=%d" % (f[:56], it + 1, len(hits)), flush=True)
            if not hits:
                break
            a = patch(src, hits); b = patch_md(md, hits)
            print("    patched docx=%d md=%d" % (a, b), flush=True)
        shutil.rmtree(tmp, ignore_errors=True)

if __name__ == "__main__":
    main()
