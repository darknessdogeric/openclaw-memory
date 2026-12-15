# -*- coding: utf-8 -*-
"""自动绑定孤字行：渲染→定位被拆开的两字词→在 md 中用 NBSP 绑定→重生成→复检，迭代收敛"""
import sys, io, os, glob, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
SO = r'C:\Program Files\LibreOffice\program\soffice.exe'
NB = '\u00a0'
md = [p for p in glob.glob(os.path.join(D, '*.md')) if os.path.basename(p).startswith('RemarkAI') and 'v2.3' in os.path.basename(p)][0]
dx = md[:-3] + '.docx'

def render_and_scan(docx_path):
    tmp = tempfile.mkdtemp(prefix='ab_')
    prof = tempfile.mkdtemp(prefix='abp_').replace('\\', '/')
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
    import pypdf
    r = pypdf.PdfReader(pdf)
    singles = []
    for i, page in enumerate(r.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or '').split('\n')]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1]:
                singles.append((i, ln, lines[j-1][-14:]))
    shutil.rmtree(tmp, ignore_errors=True)
    return len(r.pages), singles

for it in range(1, 5):
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\md2docx.py', md, dx], stdout=subprocess.DEVNULL)
    tmp = tempfile.mkdtemp(prefix='ab2_')
    shutil.copy(dx, os.path.join(tmp, 'plan.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'plan.docx')], stdout=subprocess.DEVNULL)
    res = render_and_scan(os.path.join(tmp, 'plan.docx'))
    shutil.rmtree(tmp, ignore_errors=True)
    if res is None:
        print('RENDER FAIL'); break
    pages, singles = res
    print('iter%d pages=%d singles=%d' % (it, pages, len(singles)))
    if not singles:
        break
    t = io.open(md, encoding='utf-8').read()
    changed = 0
    for pi, ch, tail in singles:
        pair = tail[-1:] + ch
        if pair in t:
            n = t.count(pair)
            t = t.replace(pair, tail[-1:] + NB + ch)
            changed += n
            print('   bind %r x%d' % (pair, n))
    if changed == 0:
        print('   no match for', [(s[1], s[2][-1:]) for s in singles]); break
    io.open(md, 'w', encoding='utf-8').write(t)
print('final docx', os.path.getsize(dx))
