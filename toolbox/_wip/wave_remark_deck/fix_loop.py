# -*- coding: utf-8 -*-
"""自动迭代修 Word 孤字行：渲染 -> 定位 -> md 绑定 -> 重生成 -> 复检（最多 N 轮）"""
import sys, os, io, re, subprocess, tempfile, shutil
sys.stdout.reconfigure(encoding="utf-8")
import pypdf
NB = "\u00a0"
SO = r"C:\Program Files\LibreOffice\program\soffice.exe"
PY = r"C:\Users\ericz\python-sdk\python3.13.2\python.exe"
MD2DOCX = r"D:\B166ER-openclaw\workspace\toolbox\md2docx.py"
TYPO = r"D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\fix_cn_typography.py"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
BASE = "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13"

def render(docx_path, tmp, prof):
    p = subprocess.Popen([SO, "-env:UserInstallation=file:///" + prof, "--headless", "--norestore",
                          "--convert-to", "pdf", "--outdir", tmp, docx_path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        p.wait(timeout=240)
    except subprocess.TimeoutExpired:
        p.kill(); return None
    c = os.path.join(tmp, os.path.splitext(os.path.basename(docx_path))[0] + ".pdf")
    return c if os.path.exists(c) else None

def hits_of(pdf):
    r = pypdf.PdfReader(pdf); out = []
    for page in r.pages:
        lines = [ln.strip() for ln in (page.extract_text() or "").split("\n")]
        for j, ln in enumerate(lines):
            if len(ln) == 1 and j > 0 and lines[j-1]:
                out.append((ln, lines[j-1]))
    return out

def bind(md_path, hits):
    lines = io.open(md_path, encoding="utf-8").read().split("\n")
    n = 0
    for ch, prev in hits:
        tails = []
        for L in (prev, prev[-12:], prev[-9:], prev[-7:], prev[-5:], prev[-4:], prev[-3:]):
            if L and L not in tails:
                tails.append(L)
        for i, ln in enumerate(lines):
            for L in tails:
                start = 0
                while True:
                    pos = ln.find(L, start)
                    if pos < 0:
                        break
                    at = pos + len(L)
                    if at < len(ln) and ln[at] == ch and (at == 0 or ln[at-1] != NB):
                        ln = ln[:at] + NB + ln[at:]
                        n += 1
                    start = at + 1
                break
            lines[i] = ln
    io.open(md_path, "w", encoding="utf-8").write("\n".join(lines))
    return n

def main():
    md = os.path.join(D, BASE + ".md")
    docx = os.path.join(D, BASE + ".docx")
    for it in range(1, 6):
        tmp = tempfile.mkdtemp(prefix="loop_"); prof = tempfile.mkdtemp(prefix="lo_").replace("\\", "/")
        pdf = render(docx, tmp, prof)
        if not pdf:
            print("iter%d: render failed" % it, flush=True); shutil.rmtree(tmp, True); break
        h = hits_of(pdf)
        print("iter%d: 单字行 %d" % (it, len(h)), flush=True)
        if not h:
            shutil.rmtree(tmp, True); break
        b = bind(md, h)
        print("   bound=%d -> regenerate" % b, flush=True)
        subprocess.run([PY, MD2DOCX, md, docx], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run([PY, TYPO, BASE + ".docx"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(tmp, True)
    print("DONE", flush=True)

if __name__ == "__main__":
    main()
