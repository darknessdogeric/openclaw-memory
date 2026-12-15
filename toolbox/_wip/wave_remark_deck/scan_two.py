# -*- coding: utf-8 -*-
"""一次性体检两个文档（渲染→扫单字行），输出 UTF-8 报告"""
import sys, os, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
rep = []
for base in sys.argv[1:]:
    tmp = tempfile.mkdtemp(prefix="s1_"); prof = tempfile.mkdtemp(prefix="lp_").replace("\\", "/")
    src = os.path.join(D, base + ".docx")
    p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                          "--convert-to", "pdf", "--outdir", tmp, src],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=200)
    except subprocess.TimeoutExpired:
        p.kill(); rep.append("%s: TIMEOUT" % base); continue
    pdf = os.path.join(tmp, base + ".pdf")
    if not os.path.exists(pdf):
        rep.append("%s: NOPDF" % base); continue
    r = pypdf.PdfReader(pdf)
    n = 0
    for i, page in enumerate(r.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1]:
                n += 1
                rep.append("%s p%-3d | %s | 前行尾=%s" % (base, i, ln, lines[j-1][-26:]))
    rep.append("%s => 单字行 %d / 页数 %d" % (base, n, len(r.pages)))
    shutil.rmtree(tmp, ignore_errors=True)
open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan2_docs.txt", "w", encoding="utf-8").write("\n".join(rep))
print("written")
