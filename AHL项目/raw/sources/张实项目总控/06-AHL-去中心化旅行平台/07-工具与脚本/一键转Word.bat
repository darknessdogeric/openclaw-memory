@echo off
chcp 65001 >nul
echo ==========================================
echo  苏州项目Markdown转Word转换工具
echo ==========================================
echo.

set "SOURCE_DIR=%~dp0"
set "PANDOC_PATH=C:\Program Files\Pandoc\pandoc.exe"

if not exist "%PANDOC_PATH%" (
    echo [错误] 未找到Pandoc，请先安装Pandoc
    echo 下载地址: https://pandoc.org/installing.html
    echo.
    pause
    exit /b 1
)

echo 正在转换文件...
echo.

echo 转换: 01-完整方案书.md ...
"%PANDOC_PATH%" "%SOURCE_DIR%01-完整方案书.md" -o "%SOURCE_DIR%01-完整方案书.docx" --toc --toc-depth=2
echo   OK - 01-完整方案书.docx
echo.

echo 转换: 02-PPT结构大纲.md ...
"%PANDOC_PATH%" "%SOURCE_DIR%02-PPT结构大纲.md" -o "%SOURCE_DIR%02-PPT结构大纲.docx"
echo   OK - 02-PPT结构大纲.docx
echo.

echo 转换: 03-需求清单.md ...
"%PANDOC_PATH%" "%SOURCE_DIR%03-需求清单.md" -o "%SOURCE_DIR%03-需求清单.docx"
echo   OK - 03-需求清单.docx
echo.

echo 转换: 04-TOKEN成本分析.md ...
"%PANDOC_PATH%" "%SOURCE_DIR%04-TOKEN成本分析.md" -o "%SOURCE_DIR%04-TOKEN成本分析.docx"
echo   OK - 04-TOKEN成本分析.docx
echo.

echo ==========================================
echo  所有文件转换完成！
echo ==========================================
echo.
echo 生成的Word文件：
dir "%SOURCE_DIR%*.docx" /b
echo.
pause
