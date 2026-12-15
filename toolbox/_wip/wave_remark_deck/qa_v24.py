# -*- coding: utf-8 -*-
"""重建信息图嵌图版 docx + 全量版式体检（修正检测器）"""
import sys, os, io, glob, shutil, tempfile, subprocess
sys.stdout.reconfigure(encoding='utf-8')
import pypdf
D = r'C:\\Users\\ericz\\Desktop\\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\\B166ER-openclaw\\workspace\\toolbox\\_wip\\wave_remark_deck'
PY = r'C:\\Users\\ericz\\python-sdk\\python3.13.2\\python.exe'
SO = r"C:\\Program Files\\LibreOffice\\program\\soffice.exe"
MARK = set('>|*#-=+~')

# 1. 嵌图版 docx
r = subprocess.run([PY, os.path.join(T, 'build_infographic_docx.py')], capture_output=True, text=True, encoding='utf-8', errors='replace')
print('infographic docx:', (r.stdout or '').strip().replace(chr(10), ' | ')[:300])
print('ERR:', (r.stderr or '')[-400:])

def scan(docx_path):
    tmp = tempfile.mkdtemp(prefix='fz_')
    prof = tempfile.mkdtemp(prefix='fzp_').replace('\\', '/')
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
    rd = pypdf.PdfReader(pdf)
    singles = []
    for i, page in enumerate(rd.pages, 1):
        lines = [ln.strip() for ln in (page.extract_text() or '').split(chr(10))]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1] and ln not in MARK:
                singles.append((i, ln))
    shutil.rmtree(tmp, ignore_errors=True)
    return len(rd.pages), singles

pats = ['RemarkAI_波浪新文化_合资商业计划书_v2.4*.docx', '00_合作速览*v2.4*.docx',
        '01_供给侧接入规则与标准合同条款框架_v1.0*.docx', '01b_Supply-Side_Access_Rules_English*.docx',
        '01_技术资产三类清单*.docx', '02_授权IP合同条款核查清单*.docx', '04_知识库总览一页纸*.docx',
        '05_项目前景深度分析*.docx', '06_涉外法律意见委托说明*v1.1*.docx', '07_项目真实结构*.docx',
        '08_给李源与美方的确认清单*.docx']
lines = []
for pat in pats:
    for f in glob.glob(os.path.join(D, pat)):
        tmp = tempfile.mkdtemp(prefix='ty2_')
        shutil.copy(f, os.path.join(tmp, 'd.docx'))
        subprocess.run([PY, os.path.join(T, 'fix_cn_typography.py'), os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
        res = scan(os.path.join(tmp, 'd.docx'))
        shutil.rmtree(tmp, ignore_errors=True)
        nm = os.path.basename(f)
        if res is None:
            lines.append(nm + ' -> RENDER FAIL'); print(lines[-1], flush=True)
        else:
            lines.append('%s -> pages=%d 真孤字行=%d %s' % (nm, res[0], len(res[1]), [s[1] for s in res[1][:4]]))
            print(lines[-1], flush=True)
io.open(os.path.join(T, 'qa_v24.txt'), 'w', encoding='utf-8').write(chr(10).join(lines))
