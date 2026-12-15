# -*- coding: utf-8 -*-
import sys, os, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
import pypdf
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
MARK = set('>|*#-=+~v')
pats = ['RemarkAI_波浪新文化_合资商业计划书_v2.4*.docx', '07_项目真实结构*.docx', '01_技术资产三类清单*.docx', '01_供给侧接入规则与标准合同条款框架_v1.0*.docx']
out = []
for pat in pats:
    f = glob.glob(os.path.join(D, pat))[0]
    tmp = tempfile.mkdtemp(prefix='rv_'); prof = tempfile.mkdtemp(prefix='rvp_').replace('\\','/')
    shutil.copy(f, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, os.path.join(T, 'fix_cn_typography.py'), os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    p = subprocess.Popen([SO, '-env:UserInstallation=file:///' + prof, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', tmp, os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    p.wait(timeout=120)
    rd = pypdf.PdfReader(os.path.join(tmp, 'd.pdf'))
    singles = []
    for i, page in enumerate(rd.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or '').split(chr(10))]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1] and ln not in MARK:
                singles.append((i, ln, lines[j-1][-18:]))
    line = '%s -> pages=%d 真孤字行=%d %s' % (os.path.basename(f), len(rd.pages), len(singles), [(s[1], s[2]) for s in singles[:6]])
    out.append(line); print(line, flush=True)
    io.open(os.path.join(T, 'qa_final4.txt'), 'w', encoding='utf-8').write(chr(10).join(out))
    shutil.rmtree(tmp, ignore_errors=True)
