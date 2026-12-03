# -*- coding: utf-8 -*-
"""核 AI 平台文件各版本差异（主目录 vs 归档区），确认 40 店 RevPAR 数据现行状态"""
import io, os, sys, re, glob, hashlib
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
KB = os.path.join(WS, 'anyi-ops-kb')
OUT = os.path.join(WS, 'tmp', '_ai_ver.txt')
buf = io.StringIO()


def P(*a):
    print(*a, file=buf)


cands = glob.glob(os.path.join(KB, '**', '*AI与数据中台*总体建设方案*.md'), recursive=True)
P('找到 %d 份：' % len(cands))
for c in sorted(cands):
    rel = os.path.relpath(c, KB)
    t = open(c, encoding='utf-8', errors='replace').read()
    P('  %-72s %6d B  mtime %s' % (rel[:72], len(t.encode('utf-8')),
      __import__('time').strftime('%m-%d %H:%M', __import__('time').localtime(os.path.getmtime(c)))))

P('')
P('=' * 92)
P('各版本中含 RevPAR / 客房收入 的段落')
for c in sorted(cands):
    rel = os.path.relpath(c, KB)
    P('')
    P('--- ' + rel)
    L = open(c, encoding='utf-8', errors='replace').read().split('\n')
    for i, l in enumerate(L):
        s = l.strip()
        if re.search(r'(RevPAR|客房收入|出租率|可售|间夜|房量|口径判定|2025|同比)', s) and re.search(r'\d', s) and len(s) < 250:
            P('   L%-4d %s' % (i + 1, s[:215]))

P('')
P('=' * 92)
P('归档区版本是否含"口径纠正"说明（对比同目录其他归档件）')
for d in glob.glob(os.path.join(KB, '**', '_归档_口径纠正_2026-11-21'), recursive=True):
    P('归档目录: ' + os.path.relpath(d, KB))
    for f in sorted(os.listdir(d))[:30]:
        P('   ' + f[:90])

open(OUT, 'w', encoding='utf-8').write(buf.getvalue())
print('written ' + OUT + ' (%d B)' % os.path.getsize(OUT))
