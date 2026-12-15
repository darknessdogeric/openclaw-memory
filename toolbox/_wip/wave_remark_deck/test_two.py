# -*- coding: utf-8 -*-
import sys, os, tempfile, subprocess, time
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
f = os.path.join(D, '08_给李源与美方的确认清单_12条_2026-12-14.docx')
tmp = tempfile.mkdtemp(prefix='t2_'); prof = tempfile.mkdtemp(prefix='t2p_').replace('\\','/')
t0 = time.time()
p = subprocess.Popen(['C:\\Program Files\\LibreOffice\\program\\soffice.exe', '-env:UserInstallation=file:///' + prof, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', tmp, f], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    p.wait(timeout=100)
except subprocess.TimeoutExpired:
    p.kill(); print('TIMEOUT')
print('sec', round(time.time()-t0,1), 'files', os.listdir(tmp))
