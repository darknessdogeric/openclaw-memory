#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Markdown转Word转换脚本
需要安装: pip install python-docx markdown
"""

import os
import sys
from pathlib import Path

def check_dependencies():
    """检查依赖是否安装"""
    try:
        import docx
        import markdown
        return True
    except ImportError as e:
        print("[错误] 缺少依赖，请先安装：")
        print("  pip install python-docx markdown")
        print(f"\n详细错误: {e}")
        return False

def convert_md_to_docx(md_file, docx_file):
    """将Markdown文件转换为Word文档"""
    from docx import Document
    from docx.shared import Pt, RGBColor, Inches
    from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
    import re
    
    # 读取Markdown内容
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # 创建Word文档
    doc = Document()
    
    # 设置默认字体
    style = doc.styles['Normal']
    style.font.name = '微软雅黑'
    style.font.size = Pt(10.5)
    
    # 处理Markdown内容
    lines = md_content.split('\n')
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # 处理标题
        if line.startswith('# '):
            heading = doc.add_heading(line[2:], level=1)
            heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            i += 1
            continue
        elif line.startswith('## '):
            doc.add_heading(line[3:], level=2)
            i += 1
            continue
        elif line.startswith('### '):
            doc.add_heading(line[4:], level=3)
            i += 1
            continue
        elif line.startswith('#### '):
            doc.add_heading(line[5:], level=4)
            i += 1
            continue
        
        # 处理表格
        if line.startswith('|') and i + 1 < len(lines) and '---' in lines[i + 1]:
            # 提取表格内容
            table_lines = []
            while i < len(lines) and lines[i].startswith('|'):
                if '---' not in lines[i]:
                    table_lines.append(lines[i])
                i += 1
            
            if table_lines:
                # 解析表格
                headers = [cell.strip() for cell in table_lines[0].split('|')[1:-1]]
                rows = []
                for table_line in table_lines[1:]:
                    cells = [cell.strip() for cell in table_line.split('|')[1:-1]]
                    rows.append(cells)
                
                # 创建表格
                if headers and rows:
                    table = doc.add_table(rows=1+len(rows), cols=len(headers))
                    table.style = 'Table Grid'
                    
                    # 填充表头
                    for j, header in enumerate(headers):
                        table.rows[0].cells[j].text = header
                    
                    # 填充数据
                    for row_idx, row in enumerate(rows):
                        for col_idx, cell in enumerate(row):
                            if col_idx < len(headers):
                                table.rows[row_idx + 1].cells[col_idx].text = cell
            continue
        
        # 处理代码块
        if line.startswith('```'):
            code_content = []
            i += 1
            while i < len(lines) and not lines[i].startswith('```'):
                code_content.append(lines[i])
                i += 1
            if code_content:
                p = doc.add_paragraph()
                p.add_run('\n'.join(code_content)).font.name = 'Consolas'
            i += 1
            continue
        
        # 处理普通段落
        if line.strip():
            # 处理粗体 **text**
            line = re.sub(r'\*\*(.+?)\*\*', r'\1', line)
            # 处理斜体 *text*
            line = re.sub(r'\*(.+?)\*', r'\1', line)
            
            p = doc.add_paragraph(line)
        else:
            # 空行
            pass
        
        i += 1
    
    # 保存文档
    doc.save(docx_file)
    return True

def main():
    """主函数"""
    print("=" * 50)
    print("  苏州项目Markdown转Word转换工具")
    print("=" * 50)
    print()
    
    # 检查依赖
    if not check_dependencies():
        input("\n按回车键退出...")
        sys.exit(1)
    
    # 获取当前目录
    current_dir = Path(__file__).parent
    
    # 要转换的文件列表
    files_to_convert = [
        ("01-完整方案书.md", "01-完整方案书.docx"),
        ("02-PPT结构大纲.md", "02-PPT结构大纲.docx"),
        ("03-需求清单.md", "03-需求清单.docx"),
        ("04-TOKEN成本分析.md", "04-TOKEN成本分析.docx"),
    ]
    
    print("正在转换文件...\n")
    
    success_count = 0
    for md_name, docx_name in files_to_convert:
        md_path = current_dir / md_name
        docx_path = current_dir / docx_name
        
        if not md_path.exists():
            print(f"[跳过] 未找到文件: {md_name}")
            continue
        
        try:
            print(f"转换: {md_name} ...")
            convert_md_to_docx(str(md_path), str(docx_path))
            print(f"  OK - {docx_name}")
            success_count += 1
        except Exception as e:
            print(f"  [错误] 转换失败: {e}")
        print()
    
    print("=" * 50)
    print(f"  转换完成！成功 {success_count}/{len(files_to_convert)}")
    print("=" * 50)
    print()
    
    # 列出生成的文件
    docx_files = list(current_dir.glob("*.docx"))
    if docx_files:
        print("生成的Word文件：")
        for f in docx_files:
            print(f"  - {f.name}")
    
    print()
    input("按回车键退出...")

if __name__ == "__main__":
    main()
