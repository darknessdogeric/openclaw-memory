$ErrorActionPreference = 'SilentlyContinue'
$py = 'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
$tmp = 'C:\Users\ericz\AppData\Local\Temp\docqa4'
Remove-Item $tmp -Recurse -Force
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$src = Get-ChildItem 'C:\Users\ericz\Desktop\RemarkAI_*\05_*.docx' | Select-Object -First 1
if (-not $src) { Write-Output 'SRC NOT FOUND'; exit }
Copy-Item $src.FullName (Join-Path $tmp 'analysis.docx') -Force
Get-Process soffice, soffice.bin | Stop-Process -Force
Start-Sleep -Seconds 2
Write-Output ('SRC ' + $src.Name)
& $py 'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck\scan_path.py' (Join-Path $tmp 'analysis.docx') 2>&1 | Out-String
