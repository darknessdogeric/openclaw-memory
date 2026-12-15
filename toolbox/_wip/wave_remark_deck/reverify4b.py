# -*- coding: utf-8 -*-
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
MD2 = r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py'
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
NB = chr(160)
import pypdf
MARK = set('>|*#-=+~v')

JOBS = [
 ('RemarkAI_波浪新文化_合资商业计划书_v2.4*.md', ['身份', '广告', '书面', '相关', '关闭', '有关']),
]
for pat, words in JOBS:
    f = glob.glob(os.path.join(D, pat))[0]
    t = io.open(f, encoding='utf-8').read()
    for w in words:
        t = t.replace(w[0] + NB + w[1], w)
        t = t.replace(w, w[0] + NB + w[1])
    io.open(f, 'w', encoding='utf-8').write(t)
    dx = f[:-3] + '.docx'
    subprocess.run([PY, MD2, f, dx], stdout=subprocess.DEVNULL)
    print('bound+regen', os.path.basename(f), os.path.getsize(dx))

pats = ['RemarkAI_波浪新文化_合资商业计划书_v2.4*.docx', '07_项目真实结构*.docx', '01_技术资产三类清单*.docx', '01_供给侧接入规则与标准合同条款框架_v1.0*.docx']
out = []
for pat in pats:
    f = glob.glob(os.path.join(D, pat))[0]
    tmp = tempfile.mkdtemp(prefix='rv2_'); prof = tempfile.mkdtemp(prefix='rv2p_').replace('\\','/')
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
                singles.append((i, ln))
    out.append('%s -> pages=%d 真孤字行=%d %s' % (os.path.basename(f), len(rd.pages), len(singles), singles[:5]))
    print(out[-1], flush=True)
    io.open(os.path.join(T, 'qa_final4.txt'), 'w', encoding='utf-8').write(chr(10).join(out))
    shutil.rmtree(tmp, ignore_errors=True)
