# -*- coding: utf-8 -*-
"""计划书 v2.3：把 广告 / 动销 全部用不换行空格绑定（先归一化再绑定，避免重复），重新生成并复检"""
import sys, os, io, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
import pypdf, docx
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
NB = '\u00a0'
md = glob.glob(os.path.join(D, 'RemarkAI_波浪新文化_合资商业计划书_v2.3*.md'))[0]
t = io.open(md, encoding='utf-8').read()
for w in ['广告', '动销']:
    t = t.replace(w[0] + NB + w[1], w)      # 归一化
    t = t.replace(w, w[0] + NB + w[1])      # 统一绑定
io.open(md, 'w', encoding='utf-8').write(t)
print('md NBSP total', t.count(NB))
dx = md[:-3] + '.docx'
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
# 复检
tmp = tempfile.mkdtemp(prefix='fin_')
shutil.copy(dx, os.path.join(tmp, 'd.docx'))
subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
prof = tempfile.mkdtemp(prefix='finp_').replace('\\', '/')
p = subprocess.Popen([SO, '-env:UserInstallation=file:///' + prof, '--headless', '--norestore',
                      '--convert-to', 'pdf', '--outdir', tmp, os.path.join(tmp, 'd.docx')],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
p.wait(timeout=240)
pdf = os.path.join(tmp, 'd.pdf')
r = pypdf.PdfReader(pdf)
MARK = set('>|*#-=+~')
singles = []
for i, page in enumerate(r.pages, 1):
    lines = [ln.strip() for ln in (page.extract_text() or '').split('\n')]
    for j, ln in enumerate(lines):
        if len(ln) == 1 and j > 0 and lines[j-1] and ln not in MARK:
            singles.append((i, ln, lines[j-1][-24:]))
print('plan v2.3 pages', len(r.pages), '真孤字行', len(singles), [s[1] for s in singles[:5]])
shutil.rmtree(tmp, ignore_errors=True)
