#!/usr/bin/env python3
"""
AHL Markdown转PDF工具
==================
使用方法:
1. 安装wkhtmltopdf: https://wkhtmltopdf.org/downloads.html
2. 运行: python md_to_pdf.py
"""

import markdown
import os
import sys
import subprocess
from pathlib import Path

# 配置wkhtmltopdf路径
WKHTMLTOPDF_PATH = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'

# CSS样式
CSS_STYLE = """
<style>
    @page {
        size: A4;
        margin: 2cm;
    }
    body {
        font-family: 'Microsoft YaHei', 'SimHei', 'Noto Sans CJK SC', Arial, sans-serif;
        font-size: 11pt;
        line-height: 1.6;
        color: #333;
    }
    h1 {
        color: #2c3e50;
        font-size: 22pt;
        border-bottom: 2px solid #3498db;
        padding-bottom: 10px;
        margin-top: 30px;
    }
    h2 {
        color: #34495e;
        font-size: 16pt;
        border-left: 4px solid #3498db;
        padding-left: 12px;
        margin-top: 25px;
    }
    h3 {
        color: #555;
        font-size: 13pt;
        margin-top: 20px;
    }
    p {
        margin: 10px 0;
        text-align: justify;
    }
    table {
        width: 100%;
        border-collapse: collapse;
        margin: 15px 0;
        font-size: 10pt;
    }
    th, td {
        border: 1px solid #ddd;
        padding: 8px 10px;
        text-align: left;
    }
    th {
        background-color: #3498db;
        color: white;
        font-weight: bold;
    }
    tr:nth-child(even) {
        background-color: #f9f9f9;
    }
    code {
        background-color: #f4f4f4;
        padding: 2px 5px;
        border-radius: 3px;
        font-family: Consolas, Monaco, monospace;
        font-size: 10pt;
    }
    pre {
        background-color: #f8f8f8;
        padding: 12px;
        border-radius: 5px;
        border-left: 4px solid #3498db;
        overflow-x: auto;
        font-family: Consolas, Monaco, monospace;
        font-size: 9pt;
    }
    blockquote {
        border-left: 4px solid #3498db;
        margin: 15px 0;
        padding: 10px 15px;
        background-color: #f9f9f9;
        color: #555;
    }
    ul, ol {
        margin: 10px 0;
        padding-left: 30px;
    }
    li {
        margin: 5px 0;
    }
    hr {
        border: none;
        border-top: 1px solid #ddd;
        margin: 25px 0;
    }
    .page-break {
        page-break-after: always;
    }
</style>
"""

def md_to_html(md_file, html_file):
    """将Markdown转换为HTML"""
    with open(md_file, 'r', encoding='utf-8') as f:
        md_content = f.read()
    
    # 转换markdown
    html_content = markdown.markdown(
        md_content,
        extensions=['tables', 'fenced_code', 'toc', 'nl2br']
    )
    
    # 构建完整HTML
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{os.path.basename(md_file).replace('.md', '')}</title>
    {CSS_STYLE}
</head>
<body>
{html_content}
</body>
</html>"""
    
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(full_html)
    
    return html_file

def html_to_pdf(html_file, pdf_file):
    """使用wkhtmltopdf将HTML转换为PDF"""
    if not os.path.exists(WKHTMLTOPDF_PATH):
        print(f"❌ 错误: 未找到wkhtmltopdf")
        print(f"请从以下地址下载安装:")
        print(f"https://wkhtmltopdf.org/downloads.html")
        return False
    
    cmd = [
        WKHTMLTOPDF_PATH,
        '--encoding', 'utf-8',
        '--page-size', 'A4',
        '--margin-top', '20mm',
        '--margin-bottom', '20mm',
        '--margin-left', '15mm',
        '--margin-right', '15mm',
        '--enable-local-file-access',
        '--print-media-type',
        '--footer-center', '[page] / [topage]',
        '--footer-font-size', '9',
        html_file,
        pdf_file
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            return True
        else:
            print(f"❌ 转换失败: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ 错误: {str(e)}")
        return False

def convert_file(md_file):
    """转换单个文件"""
    if not os.path.exists(md_file):
        print(f"❌ 文件不存在: {md_file}")
        return False
    
    base_name = os.path.splitext(md_file)[0]
    html_file = base_name + '.html'
    pdf_file = base_name + '.pdf'
    
    print(f"\n📄 正在转换: {os.path.basename(md_file)}")
    
    # Step 1: MD -> HTML
    print("  1️⃣ Markdown → HTML...")
    md_to_html(md_file, html_file)
    print(f"     ✅ 已生成: {os.path.basename(html_file)}")
    
    # Step 2: HTML -> PDF
    print("  2️⃣ HTML → PDF...")
    if html_to_pdf(html_file, pdf_file):
        print(f"     ✅ 已生成: {os.path.basename(pdf_file)}")
        # 可选：删除临时HTML文件
        # os.remove(html_file)
        return True
    else:
        print(f"     ⚠️ PDF生成失败，但HTML文件可用")
        return False

def main():
    """主函数"""
    print("="*60)
    print("AHL Markdown转PDF工具")
    print("="*60)
    
    # 要转换的文件列表
    files = [
        '01-政府申请-项目说明书.md',
        '02-商业计划书-投资人版.md',
        '03-用户说明书与取费标准.md',
        '04-团队分享汇报材料.md'
    ]
    
    success_count = 0
    
    for file in files:
        if convert_file(file):
            success_count += 1
    
    print("\n" + "="*60)
    print(f"转换完成: {success_count}/{len(files)} 个文件")
    print("="*60)
    
    if success_count < len(files):
        print("\n⚠️  提示: 如果PDF未生成，请安装wkhtmltopdf:")
        print("   下载地址: https://wkhtmltopdf.org/downloads.html")
        print("   安装后重新运行此脚本")

if __name__ == '__main__':
    main()
