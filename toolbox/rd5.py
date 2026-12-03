from docx import Document
import sys
def dump(p, n=40):
    d=Document(p)
    out=[]
    for par in d.paragraphs:
        t=par.text.strip()
        if t: out.append(t)
    print("="*70); print("FILE:", p.split("/")[-1]); print("paras:", len(d.paragraphs), "tables:", len(d.tables))
    for line in out[:n]: print(line[:300])
    for ti,tb in enumerate(d.tables[:3],1):
        print("[TABLE %d]"%ti)
        for r in tb.rows[:12]:
            cells=[c.text.strip().replace("\n"," / ") for c in r.cells]
            print("  | ".join(cells)[:300])
dump(r"D:\产业发展部\酒店调研及会议纪要\2026-11-26_安逸酒店集团与雅高集团座谈交流会_v2.docx", 30)
dump(r"D:\产业发展部\酒店调研及会议纪要\四川省旅投集团引入智元机器人探讨AI与酒店场景结合及数据合规-2026年12月1日-来自【得到大脑】.md" if False else r"D:\产业发展部\酒店调研及会议纪要\四川省旅投集团引入智元机器人探讨AI与酒店场景结合及数据合规-2026年12月1日-来自【得到大脑】.md", 5)
