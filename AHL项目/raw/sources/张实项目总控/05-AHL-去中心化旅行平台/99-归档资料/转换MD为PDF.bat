@echo off
chcp 65001 >nul
echo.
echo ============================================
echo    AHL Markdown转PDF工具
echo ============================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未找到Python
    echo 请先安装Python: https://python.org
    pause
    exit /b 1
)

REM 检查markdown库
python -c "import markdown" >nul 2>&1
if errorlevel 1 (
    echo 📦 正在安装依赖库...
    pip install markdown -q
)

REM 运行转换脚本
echo.
python md_to_pdf.py

echo.
echo ============================================
echo 按任意键退出...
pause >nul
