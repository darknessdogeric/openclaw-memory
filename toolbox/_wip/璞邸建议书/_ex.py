# -*- coding: utf-8 -*-
import io, sys, os, subprocess, shutil
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
src = 'C:/Users/ericz/Desktop/北京璞邸酒店项目合作建议书.docx'
print('存在:', os.path.exists(src), os.path.getsize(src) if os.path.exists(src) else 0)
out = 'D:/B166ER-openclaw/workspace/toolbox/_wip/璞邸建议书/璞邸建议书.extract.txt'
os.makedirs(os.path.dirname(out), exist_ok=True)
try:
    from docx import Document
    d = Document(src)
    lines = []
    ti = 0
    for blk in d.element.body.iter():
        pass
    # 简易：段落 + 表格按文档顺序
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    body = d.element.body
    for child in body.iterchildren():
        if child.tag.endswith('}p'):
            p = Paragraph(child, d)
            t = p.text.strip()
            if t:
                lines.append('[P|%s] %s' % (p.style.name, t))
        elif child.tag.endswith('}tbl'):
            ti += 1
            tb = Table(child, d)
            lines.append('[TABLE %d]' % ti)
            for row in tb.rows:
                cells = [c.text.strip().replace(chr(10),' / ') for c in row.cells]
                lines.append('| ' + ' | '.join(cells) + ' |')
    io.open(out, 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print('段落+表格块:', len(lines), '字符:', sum(len(x) for x in lines))
    print('表格数:', ti)
except Exception as e:
    print('ERR', e)
