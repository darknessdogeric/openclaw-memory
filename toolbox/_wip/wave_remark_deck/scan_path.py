# -*- coding: utf-8 -*-
"""按完整路径扫描孤字行：python scan_path.py <docx绝对路径>"""
import sys, os, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
src = sys.argv[1]
tmp = tempfile.mkdtemp(prefix="sp_")
prof = tempfile.mkdtemp(prefix="lop_").replace("\\", "/")
p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                      "--convert-to", "pdf", "--outdir", tmp, src],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    p.wait(timeout=240)
except subprocess.TimeoutExpired:
    p.kill(); print("RENDER-TIMEOUT"); raise SystemExit
pdf = os.path.join(tmp, os.path.splitext(os.path.basename(src))[0] + ".pdf")
if not os.path.exists(pdf):
    print("NO-PDF"); raise SystemExit
r = pypdf.PdfReader(pdf)
singles = []
for i, page in enumerate(r.pages, 1):
    lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
    for j, ln in enumerate(lines):
        if len(ln) == 1 and j > 0 and lines[j-1]:
            singles.append("p%-3d | %s | 前行尾=%s" % (i, ln, lines[j-1][-28:]))
print("FILE", os.path.basename(src))
print("PAGES", len(r.pages), "SINGLE-CHAR LINES", len(singles))
for s in singles:
    print("  ", s)
shutil.rmtree(tmp, ignore_errors=True)
