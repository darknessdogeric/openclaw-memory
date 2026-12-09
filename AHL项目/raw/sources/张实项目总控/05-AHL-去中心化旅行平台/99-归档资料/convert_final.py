import os
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import re

def set_font(run, name='Microsoft YaHei', size=11, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(color[0], color[1], color[2])
    run._element.rPr.rFonts.set(qn('w:eastAsia'), name)

def convert_file(md_path, docx_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    style.font.size = Pt(11)
    
    lines = content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i += 1
            continue
        if line.startswith('# ') and i < 3:
            p = doc.add_paragraph()
            run = p.add_run(line[2:])
            set_font(run, size=18, bold=True, color=(26, 84, 144))
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith('# '):
            p = doc.add_heading(line[2:], level=1)
            for r in p.runs:
                set_font(r, size=16, bold=True, color=(26, 84, 144))
        elif line.startswith('## '):
            p = doc.add_heading(line[3:], level=2)
            for r in p.runs:
                set_font(r, size=14, bold=True, color=(44, 90, 160))
        elif line.startswith('### '):
            p = doc.add_heading(line[4:], level=3)
            for r in p.runs:
                set_font(r, size=12, bold=True)
        elif line.startswith('#### '):
            p = doc.add_paragraph()
            run = p.add_run(line[5:])
            set_font(run, size=11, bold=True)
        elif line.startswith('|') and i + 1 < len(lines) and '---' in lines[i + 1]:
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i])
                i += 1
            rows = []
            for line in table_lines:
                if '---' in line:
                    continue
                cells = [c.strip() for c in line.split('|')[1:-1]]
                if cells:
                    rows.append(cells)
            if rows:
                table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                table.style = 'Light Grid Accent 1'
                for ri, rd in enumerate(rows):
                    row = table.rows[ri]
                    for ci, ct in enumerate(rd):
                        if ci < len(row.cells):
                            row.cells[ci].text = ct
            continue
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(line[2:], style='List Bullet')
            for r in p.runs:
                set_font(r)
        elif re.match(r'^\d+\. ', line):
            p = doc.add_paragraph(re.sub(r'^\d+\. ', '', line), style='List Number')
            for r in p.runs:
                set_font(r)
        else:
            p = doc.add_paragraph(line)
            for r in p.runs:
                set_font(r)
        i += 1
    
    doc.save(docx_path)
    print(f'Converted: {os.path.basename(docx_path)}')

source_dir = r'C:\Users\Administrator\Desktop\张实项目总控\06-AHL-去中心化旅行平台'
target_dir = r'C:\Users\Administrator\Desktop\项目说明书'

files = [
    ('AHL核心团队成员介绍.md', 'AHL核心团队成员介绍.docx'),
    ('01-政府申请-项目说明书-去中心化协议版.md', '01-政府申请-项目说明书.docx'),
    ('02-商业计划书-投资人版-V2.0.md', '02-商业计划书-投资人版.docx'),
    ('AHL团队认知手册.md', 'AHL团队认知手册.docx'),
]

print('='*60)
print('Converting updated files with team names...')
print('='*60)
for md, docx in files:
    convert_file(os.path.join(source_dir, md), os.path.join(target_dir, docx))
print('='*60)
print('All files converted successfully!')
