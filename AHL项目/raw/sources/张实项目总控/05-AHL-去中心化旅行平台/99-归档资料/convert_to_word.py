import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
import markdown
import re

def set_chinese_font(run, font_name='Microsoft YaHei', size=11, bold=False):
    """设置中文字体"""
    font = run.font
    font.name = font_name
    font.size = Pt(size)
    font.bold = bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'), font_name)

def md_to_docx(md_file, docx_file, title=None):
    """将Markdown转换为Word文档"""
    
    # 读取Markdown文件
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # 创建Word文档
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = 'Microsoft YaHei'
    style._element.rPr.rFonts.set(qn('w:eastAsia'), 'Microsoft YaHei')
    style.font.size = Pt(11)
    
    # 解析markdown（简化版）
    lines = md_content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # 跳过空行
        if not line:
            i += 1
            continue
        
        # 标题处理
        if line.startswith('# '):
            p = doc.add_heading(line[2:], level=0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_chinese_font(run, size=18, bold=True)
        elif line.startswith('## '):
            p = doc.add_heading(line[3:], level=1)
            for run in p.runs:
                set_chinese_font(run, size=16, bold=True)
        elif line.startswith('### '):
            p = doc.add_heading(line[4:], level=2)
            for run in p.runs:
                set_chinese_font(run, size=14, bold=True)
        elif line.startswith('#### '):
            p = doc.add_heading(line[5:], level=3)
            for run in p.runs:
                set_chinese_font(run, size=12, bold=True)
        # 表格处理
        elif line.startswith('|') and i + 1 < len(lines) and '---' in lines[i + 1]:
            # 提取表格
            table_lines = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_lines.append(lines[i])
                i += 1
            
            if len(table_lines) >= 2:  # 至少有表头和分隔符
                # 解析表格
                rows = []
                for line in table_lines:
                    if '---' in line:
                        continue
                    cells = [cell.strip() for cell in line.split('|')[1:-1]]
                    if cells:
                        rows.append(cells)
                
                if rows:
                    table = doc.add_table(rows=len(rows), cols=len(rows[0]))
                    table.style = 'Light Grid Accent 1'
                    
                    for row_idx, row_data in enumerate(rows):
                        row = table.rows[row_idx]
                        for col_idx, cell_text in enumerate(row_data):
                            if col_idx < len(row.cells):
                                cell = row.cells[col_idx]
                                cell.text = cell_text
                                for para in cell.paragraphs:
                                    for run in para.runs:
                                        set_chinese_font(run, size=10)
            continue
        # 列表处理
        elif line.startswith('- ') or line.startswith('* '):
            p = doc.add_paragraph(line[2:], style='List Bullet')
            for run in p.runs:
                set_chinese_font(run)
        elif re.match(r'^\d+\. ', line):
            text = re.sub(r'^\d+\. ', '', line)
            p = doc.add_paragraph(text, style='List Number')
            for run in p.runs:
                set_chinese_font(run)
        # 普通段落
        else:
            p = doc.add_paragraph(line)
            for run in p.runs:
                set_chinese_font(run)
        
        i += 1
    
    # 保存文档
    doc.save(docx_file)
    print(f"Created: {docx_file}")

# 工作目录
work_dir = r'C:\Users\Administrator\Desktop\张实项目总控\06-AHL-去中心化旅行平台'
target_dir = r'C:\Users\Administrator\Desktop\项目说明书'

# 确保目标目录存在
os.makedirs(target_dir, exist_ok=True)

# 转换文件列表
files_to_convert = [
    ('01-政府申请-项目说明书.md', '01-政府申请-项目说明书.docx'),
    ('附件2-市场调研报告.md', '附件2-市场调研报告.docx'),
    ('附件3-财务预测模型.md', '附件3-财务预测模型.docx'),
]

print("Converting Markdown to Word...")
print("="*60)

for md_name, docx_name in files_to_convert:
    md_path = os.path.join(work_dir, md_name)
    docx_path = os.path.join(target_dir, docx_name)
    
    if os.path.exists(md_path):
        try:
            md_to_docx(md_path, docx_path)
            print(f"[OK] {md_name} -> {docx_name}")
        except Exception as e:
            print(f"[ERROR] {md_name}: {e}")
    else:
        print(f"[SKIP] Not found: {md_name}")

# 技术架构文件需要从docs文件夹复制
docs_dir = r'C:\Users\Administrator\.openclaw\workspace\docs'
arch_md = os.path.join(docs_dir, 'AHL-技术架构设计-V5.0.md')
arch_docx = os.path.join(target_dir, '附件4-技术架构详细设计.docx')

if os.path.exists(arch_md):
    try:
        md_to_docx(arch_md, arch_docx)
        print(f"[OK] AHL-技术架构设计-V5.0.md -> 附件4-技术架构详细设计.docx")
    except Exception as e:
        print(f"[ERROR] Architecture doc: {e}")

print("="*60)
print("Conversion completed!")
print(f"\nFiles saved to: {target_dir}")

# 列出生成的文件
print("\nGenerated files:")
for f in os.listdir(target_dir):
    if f.endswith('.docx'):
        size = os.path.getsize(os.path.join(target_dir, f))
        print(f"  - {f} ({size/1024:.1f} KB)")
