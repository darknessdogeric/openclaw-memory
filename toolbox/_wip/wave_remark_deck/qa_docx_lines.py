# -*- coding: utf-8 -*-
"""Word 交付件的孤字/吊尾体检：docx -> pdf(LibreOffice) -> 逐行扫描单字符行"""
import sys, os, glob, subprocess, shutil, tempfile
sys.stdout.reconfigure(encoding="utf-8")
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
FILES = [
 "01_供给侧接入规则与标准合同条款框架_v1.0_2026-12-13.docx",
 "01b_Supply-Side_Access_Rules_English_v1.0_2026-12-13.docx",
 "00_合作速览_RemarkAI与波浪新文化_v2.2_2026-12-13.docx",
 "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.docx",
]
tmp = tempfile.mkdtemp(prefix="docxqa_")
prof = tempfile.mkdtemp(prefix="lo_").replace("\\", "/")
for f in FILES:
    src = os.path.join(D, f)
    if not os.path.exists(src):
        print("MISSING", f); continue
    p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                          "--convert-to", "pdf", "--outdir", tmp, src],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=300)
    except subprocess.TimeoutExpired:
        p.kill(); print("TIMEOUT", f); continue
    pdf = os.path.join(tmp, os.path.splitext(f)[0] + ".pdf")
    if not os.path.exists(pdf):
        print("NOPDF", f); continue
    r = pypdf.PdfReader(pdf)
    singles = []
    for pi, page in enumerate(r.pages, 1):
        txt = page.extract_text() or ""
        lines = [ln.strip() for ln in txt.split("\n")]
        for i, ln in enumerate(lines):
            if len(ln) == 1 and ln.isalnum() is False and not ln.isdigit():
                singles.append((pi, ln, (lines[i-1] if i else "")[-26:]))
            elif len(ln) == 1:
                singles.append((pi, ln, (lines[i-1] if i else "")[-26:]))
    print("%-62s pages=%3d  单字符行=%d" % (f[:62], len(r.pages), len(singles)))
    for s in singles[:10]:
        print("    p%-3d '%s'  ← 前行尾：%s" % (s[0], s[1], s[2]))
shutil.rmtree(tmp, ignore_errors=True)
