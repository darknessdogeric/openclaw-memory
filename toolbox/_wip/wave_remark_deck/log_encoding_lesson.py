# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
CORR = r'C:\Users\ericz\self-improving\corrections.md'
RULES = r'C:\Users\ericz\self-improving\rules.md'
WIP = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'

row = ('| 2026-12-14 | **重复踩 PowerShell 5.1 编码坑（今日第二次）**：把含中文替换串的逻辑写进 .ps1 文件（UTF-8 无 BOM），'
       'PS 5.1 按 ANSI/GBK 读取脚本，中文字面量被解码成乱码，导致字符串匹配全部失配——改写实际没生效，'
       '但脚本报告已改，docx 仍是旧文案，QA 复检仍报同一处孤字行，白跑两轮。 | '
       '**铁律**：① .ps1/.bat 内不得出现任何中文面量，路径一律用 ASCII 通配符（如 Get-ChildItem 路径\05_*.docx）；'
       '② 文本查找替换一律走 Python 脚本；③ 改完必须回读校验（断言新串存在、旧串消失），不以脚本自报的已改为准。 | 已记录，立即生效 |\n')

with io.open(CORR, 'a', encoding='utf-8') as f:
    f.write('\n' + row)

rule = ('\n### R80: 脚本分层与中文安全\n'
        '**① 文本处理走 Python，脚本调度走 PowerShell。** .ps1/.bat 内不得出现中文面量（PS 5.1 按 ANSI 读 UTF-8 无 BOM，中文变乱码导致静默失配）；路径用 ASCII 通配符。\n'
        '**② 改完必须回读校验**：断言新串存在且旧串消失，不以脚本自报成功为准。\n'
        '**③ 写入后核验行数与字节数**（尤其日志/记忆类文件），不增反降即被覆盖。\n'
        '- 信度: 高（2026-12-14 两次实证）\n'
        '- 来源: 今日两份 docx 复检因 .ps1 中文失配连跑两轮无效\n'
        '- 创建日期: 2026-12-14\n')
with io.open(RULES, 'a', encoding='utf-8') as f:
    f.write(rule)

removed = []
for p in glob.glob(os.path.join(WIP, '*.ps1')):
    try:
        txt = io.open(p, encoding='utf-8').read()
    except Exception:
        txt = ''
    if any('\u4e00' <= ch <= '\u9fff' for ch in txt):
        os.remove(p)
        removed.append(os.path.basename(p))
print('corrections bytes', os.path.getsize(CORR))
print('rules bytes', os.path.getsize(RULES))
print('removed ps1 with CJK literals:', removed)
