# -*- coding: utf-8 -*-
"""孤字行检测器修正版：排除块引用/表格标记行（'>'、'|'等），只报真正的单字尾行"""
import sys, os, subprocess, tempfile, shutil, glob, json
sys.stdout.reconfigure(encoding='utf-8')
import pypdf
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
MARKERS = set('>|*#-=+~·—…、。，；：？！）】》"\'')

def scan_doc(docx_path):
    tmp = tempfile.mkdtemp(prefix='sq_')
    prof = tempfile.mkdtemp(prefix='sqp_').replace('\\', '/')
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
            if len(ln) == 1 and j > 0 and lines[j-1]:
                if ln in MARKERS:
                    continue
                singles.append((i, ln, lines[j-1][-24:]))
    shutil.rmtree(tmp, ignore_errors=True)
    return len(r.pages), singles

targets = []
for pat in ['01_供给侧接入规则与标准合同条款框架_v1.0*.docx', '01b_Supply-Side_Access_Rules_English_v1.0*.docx',
            'RemarkAI_波浪新文化_合资商业计划书_v2.3*.docx', '00_给李博士的9个问题*.docx',
            '05_项目前景深度分析*.docx', '06_涉外法律意见委托说明*.docx',
            '00_合作速览*v2.3*.docx', '01_技术资产三类清单*.docx', '02_授权IP合同条款核查清单*.docx']:
    for f in glob.glob(os.path.join(D, pat)):
        targets.append(f)
summary = []
for f in targets:
    tmp = tempfile.mkdtemp(prefix='ty_')
    shutil.copy(f, os.path.join(tmp, 'd.docx'))
    subprocess.run([PY, r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py', os.path.join(tmp, 'd.docx')], stdout=subprocess.DEVNULL)
    res = scan_doc(os.path.join(tmp, 'd.docx'))
    shutil.rmtree(tmp, ignore_errors=True)
    nm = os.path.basename(f)
    if res is None:
        summary.append(nm + ' -> RENDER FAIL')
        print(nm, '-> RENDER FAIL', flush=True)
        continue
    pages, singles = res
    summary.append('%s -> pages=%d singles=%d %s' % (nm, pages, len(singles), [s[1] for s in singles[:4]]))
    print(summary[-1], flush=True)
