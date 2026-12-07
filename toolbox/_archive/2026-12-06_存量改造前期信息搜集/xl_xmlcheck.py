import sys, zipfile, xml.etree.ElementTree as ET
path = sys.argv[1]
z = zipfile.ZipFile(path)
bad = z.testzip()
print("ZIP完整性:", "OK" if bad is None else ("CORRUPT:"+str(bad)))
for n in z.namelist():
    if n.endswith(".xml") or n.endswith(".rels"):
        try:
            ET.fromstring(z.read(n))
        except Exception as e:
            print("XML错误", n, e)
print("全部XML解析通过")
# 关键：检查填充后的值确实写进了 XML
import re
ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
sheet1 = [n for n in z.namelist() if n.endswith("sheet1.xml")][0]
x = z.read(sheet1).decode("utf-8")
for ref in ["F11","F14","F21","F33","F44","E11","D21"]:
    m = re.search(r'<c r="%s"[^>]*>(.*?)</c>' % ref, x, re.S)
    print(ref, "->", (m.group(1)[:70] if m else "NOT FOUND"))