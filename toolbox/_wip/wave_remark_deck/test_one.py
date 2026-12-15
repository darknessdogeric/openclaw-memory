# -*- coding: utf-8 -*-
import sys, os, tempfile, subprocess, shutil, time
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
f = os.path.join(D, '08_给李源与美方的确认清单_12条_2026-12-14.docx')
tmp = tempfile.mkdtemp(prefix='t1_'); prof = tempfile.mkdtemp(prefix='t1p_').replace('\\','/')
t0 = time.time()
p = subprocess.run(['C:\\Program Files\\LibreOffice\\program\\soffice.exe', '-env:UserInstallation=file:///' + prof, '--headless', '--norestore', '--convert-to', 'pdf', '--outdir', tmp, f], capture_output=True, text=True, timeout=120)
print('rc', p.returncode, 'sec', round(time.time()-t0,1), 'stdout', (p.stdout or '')[-200:], 'stderr', (p.stderr or '')[-200:])
print(os.listdir(tmp))
