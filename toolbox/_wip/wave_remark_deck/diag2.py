# -*- coding: utf-8 -*-
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
import pypdf
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
MARK = set('>|*#-=+~')
for pat in ['RemarkAI_波浪新文化_合资商业计划书_v2.4*.docx', '07_项目真实结构*.docx']:
    f = glob.glob(os.path.join(D, pat))[0]
    tmp = tempfile.mkdtemp(prefix='dg2_'); prof = tempfile.mkdtemp(prefix='dg2p_').replace('\\','/')
    p = subprocess.Popen([SO, '-env:UserInstallation=file:///' + prof, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', tmp, f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p.wait(timeout=120)
    pdf = os.path.join(tmp, os.path.splitext(os.path.basename(f))[0] + '.pdf')
    rd = pypdf.PdfReader(pdf)
    print('===', os.path.basename(f))
    for i, page in enumerate(rd.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or '').split(chr(10))]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1] and ln not in MARK:
                print('  p%d [%s] prev=%r next=%r' % (i, ln, lines[j-1][-36:], lines[j+1][:30] if j+1 < len(lines) else ''))
    shutil.rmtree(tmp, ignore_errors=True)
