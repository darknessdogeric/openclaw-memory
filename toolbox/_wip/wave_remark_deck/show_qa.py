# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open(r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\infographic_check.json", encoding="utf-8"))
print("scroll", d["overflowY"], "clipped", len(d["clipped"]), "svgOut", len(d["svgOut"]))
o = d.get("orphan", [])
print("orphan count", len(o))
for x in o:
    print("   w=%s fs=%s | %s" % (x["w"], x["fs"], x["txt"]))
print("sections:")
for s in d.get("sections", []):
    print("   top=%s h=%s %s" % (s["top"], s["h"], s["t"][:36]))
print("gaps", d.get("gaps"))
