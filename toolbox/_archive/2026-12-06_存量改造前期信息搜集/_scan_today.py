# -*- coding: utf-8 -*-
"""Scan today's text files for U+FFFD / BOM. ASCII-only source."""
import os, datetime
roots = [
 "D:/B166ER-openclaw/workspace/anyi-ops-kb",
 "D:/B166ER-openclaw/workspace/memory",
 "D:/B166ER-openclaw/workspace/toolbox",
 "C:/Users/ericz/Desktop",
]
CUT = datetime.datetime(2026, 12, 6, 0, 0, 0).timestamp()
BOM = bytes([0xEF, 0xBB, 0xBF])
bad = []
cnt = 0
for r in roots:
    for dp, dn, fn in os.walk(r):
        for f in fn:
            if not f.lower().endswith((".md", ".txt", ".py")): continue
            p = os.path.join(dp, f)
            try:
                if os.path.getmtime(p) < CUT: continue
            except OSError: continue
            cnt += 1
            raw = open(p, "rb").read()
            try:
                t = raw.decode("utf-8")
            except UnicodeDecodeError:
                bad.append((p, "decode_fail")); continue
            n = t.count(chr(0xFFFD))
            bom = raw.startswith(BOM)
            if n or bom:
                bad.append((p, "ufffd=%d bom=%s" % (n, bom)))
print("scanned today files:", cnt)
print("damaged:", len(bad))
for p, why in bad:
    print("  ", p, why)