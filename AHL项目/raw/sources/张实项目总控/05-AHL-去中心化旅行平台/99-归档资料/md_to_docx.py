#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
将Markdown文件转换为Word文档
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re
import os

def markdown_to_docx(md_file, docx_file):
    """将Markdown文件转换为Word文档"""
    
    # 读取Markdown文件
    with open(md_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 创建Word文档
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Microsoft YaHei'
    font.size = Pt(11)
    
    # 按行解析Markdown
    lines = content.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # 跳过空行
        if not line:
            i += 1
            continue
        
        # 处理标题
        if line.startswith('# ') and not line.startswith('## '):
            # 一级标题
            text = line[2:].strip()
            p = doc.add_heading(text, level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue
            
        elif line.startswith('## '):
            # 二级标题
            text = line[3:].strip()
            doc.add_heading(text, level=2)
            i += 1
            continue
            
        elif line.startswith('### '):
            # 三级标题
            text = line[4:].strip()
            doc.add_heading(text, level=3)
            i += 1
            continue
            
        elif line.startswith('#### '):
            # 四级标题
            text = line[5:].strip()
            doc.add_heading(text, level=4)
            i += 1
            continue
        
        # 处理分隔线
        if line == '---':
            doc.add_paragraph('─' * 50)
            i += 1
            continue
        
        # 处理代码块
        if line.startswith('```'):
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            code_text = '\n'.join(code_lines)
            p = doc.add_paragraph(code_text)
            p.style = 'Intense Quote'
            i += 1
            continue
        
        # 处理表格
        if '|' in line and i + 1 < len(lines) and '|' in lines[i + 1] and '---' in lines[i + 1]:
            # 这是表格开始
            table_lines = [line]
            i += 2  # 跳过分隔行
            while i < len(lines) and '|' in lines[i]:
                table_lines.append(lines[i])
                i += 1
            
            # 解析表格
            rows_data = []
            for table_line in table_lines:
                cells = [cell.strip() for cell in table_line.split('|') if cell.strip()]
                if cells:
                    rows_data.append(cells)
            
            if rows_data:
                # 创建表格
                num_cols = max(len(row) for row in rows_data)
                table = doc.add_table(rows=len(rows_data), cols=num_cols)
                table.style = 'Table Grid'
                
                for row_idx, row_data in enumerate(rows_data):
                    row = table.rows[row_idx]
                    for col_idx, cell_text in enumerate(row_data):
                        if col_idx < num_cols:
                            row.cells[col_idx].text = cell_text
            continue
        
        # 处理列表
        if line.startswith('- ') or line.startswith('* '):
            text = line[2:].strip()
            # 处理加粗
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'__(.*?)__', r'\1', text)
            doc.add_paragraph(text, style='List Bullet')
            i += 1
            continue
        
        if re.match(r'^\d+\.\s', line):
            text = re.sub(r'^\d+\.\s', '', line)
            # 处理加粗
            text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
            text = re.sub(r'__(.*?)__', r'\1', text)
            doc.add_paragraph(text, style='List Number')
            i += 1
            continue
        
        # 处理普通段落（包括加粗、斜体等）
        text = line
        
        # 移除Markdown格式标记
        text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)  # 加粗
        text = re.sub(r'__(.*?)__', r'\1', text)      # 加粗
        text = re.sub(r'\*(.*?)\*', r'\1', text)      # 斜体
        text = re.sub(r'_(.*?)_', r'\1', text)        # 斜体
        text = re.sub(r'`(.*?)`', r'\1', text)        # 代码
        
        # 处理链接 [text](url) -> text
        text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
        
        if text.strip():
            doc.add_paragraph(text)
        
        i += 1
    
    # 保存文档
    doc.save(docx_file)
    print(f"[OK] Word文档已生成: {docx_file}")

if __name__ == '__main__':
    md_file = '天府软件园入驻申请-项目计划书.md'
    docx_file = '天府软件园入驻申请-项目计划书.docx'
    
    if os.path.exists(md_file):
        markdown_to_docx(md_file, docx_file)
    else:
        print(f"[ERROR] 找不到文件: {md_file}")
