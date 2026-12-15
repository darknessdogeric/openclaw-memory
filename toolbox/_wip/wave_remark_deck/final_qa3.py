# -*- coding: utf-8 -*-
"""补验：计划书 v2.3、速览 v2.3、知识库一页纸（修正检测器）"""
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
MARKERS = set('>|*#-=+~')

def scan_doc(docx_path):
    tmp = tempfile.mkdtemp(prefix='s3_')
    prof = tempfile.mkdtemp(prefix='s3p_').replace('\\', '/')
    p = subprocess.Popen([SO, '-env:UserInstallation=file:///' + prof, '--headless', '--norestore',
                          '--convert-to', 'pdf', '--outdir', tmp, docx_path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=240)
    except subprocess.TimeoutExpired:
        p.kill(); shutil.rmtree(tmp, True); return None
    pdf = os.path.join(tmp, os.path.splitext(os.path.basename(docx_path))[0] + '.pdf')
    if not os.path.exists(pdf):
        shutil.rmtree(tmp, True); return None
    r = pypdf.PdfReader(pdf)
    singles = []
    for i, page in enumerate(r.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or '').split('\n')]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1] and ln not in MARKERS:
                singles.append((i, ln, lines[j-1][-24:]))
    shutil.rmtree(tmp, ignore_errors=True)
    return len(r.pages), singles

out = []
for pat in ['RemarkAI_波浪新文化_合资商业计划书_v2.3*.docx', '00_合作速览*v2.3*.docx', '04_知识库总览一页纸*.docx']:
    for f in glob.glob(os.path.join(D, pat)):
        tmp = tempfile.mkdtemp(prefix='q3_')
        shutil.copy(f, os.path.join(tmp, 'd.docx'))
        subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
        res = scan_doc(os.path.join(tmp, 'd.docx'))
        shutil.rmtree(tmp, ignore_errors=True)
        line = ('%s -> pages=%d 真孤字行=%d %s' % (os.path.basename(f), res[0], len(res[1]), [s[1] for s in res[1][:5]])) if res else (os.path.basename(f) + ' -> RENDER FAIL')
        out.append(line)
        print(line, flush=True)
open(r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\final_qa.txt', 'w', encoding='utf-8').write('\n'.join(out))
