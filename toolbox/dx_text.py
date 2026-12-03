import sys, zipfile, re
from pathlib import Path
def docx_text(p):
    z = zipfile.ZipFile(p)
    xml = z.read("word/document.xml").decode("utf-8", "ignore")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab[^>]*/>", "\t", xml)
    txt = re.sub(r"<[^>]+>", "", xml)
    txt = txt.replace("&amp;","&").replace("&lt;","<").replace("&gt;",">")
    lines = [l.strip() for l in txt.split("\n")]
    return "\n".join(l for l in lines if l)
for f in sys.argv[1:]:
    p = Path(f)
    out = p.with_suffix(".txt")
    t = docx_text(p)
    out.write_text(t, encoding="utf-8")
    print(out.name, len(t), "chars")