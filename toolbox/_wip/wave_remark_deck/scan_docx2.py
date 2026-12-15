# -*- coding: utf-8 -*-
import sys, os, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
f = sys.argv[1]
tmp = tempfile.mkdtemp(prefix="scan2_"); prof = tempfile.mkdtemp(prefix="lo_").replace("\\", "/")
p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                      "--convert-to", "pdf", "--outdir", tmp, os.path.join(D, f)],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
p.wait(timeout=280)
pdf = os.path.join(tmp, os.path.splitext(f)[0] + ".pdf")
r = pypdf.PdfReader(pdf)
out = []
for i, page in enumerate(r.pages, 1):
    lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
    for j, ln in enumerate(lines):
        if len(ln) == 1 and j > 0 and lines[j-1]:
            out.append("p%-3d | 单字=%s | 前行尾=%s" % (i, ln, lines[j-1][-40:]))
out.append("TOTAL %d / pages %d" % (len(out), len(r.pages)))
open(r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_result.txt", "w", encoding="utf-8").write("\n".join(out))
shutil.rmtree(tmp, ignore_errors=True)
print("written")
