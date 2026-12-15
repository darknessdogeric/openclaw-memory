# -*- coding: utf-8 -*-
"""09 号信息图：说明 md + 嵌图版 docx（竖版 + 横版两节）+ 缩略图"""
import sys, io, os, subprocess
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT

PNG9 = os.path.join(D, '09_架构与资产沉淀_信息图_9x16.png')
PNG16 = os.path.join(D, '09_架构与资产沉淀_信息图_16x9.png')

# 说明 md
md = [
 '# 架构与资产沉淀 · 信息图说明（09 号）',
 '',
 '**成文** 2026-12-15｜**编制** ERIC & B166ER｜**性质** 内部件（结构未定版，供谈判与内部对齐用）',
 '',
 '## 一句话',
 '',
 '**IP 在境内 · 股权在境外 · 授权走合同。** 境内合资公司（HKCo 控股 70%）持有新创 IP、商标、内容库、平台 IP 与国内账号；HKCo 持有海外账号、海外发行合同、海外客户与资金通道；两地之间以授权与制作服务费两条合同连接。',
 '',
 '## 图上五个模块',
 '',
 '| 模块 | 内容 | 关键数字 |',
 '|---|---|---|',
 '| ① 结构图 | 波浪（自有 IP，有偿授权）、美方技术方（AI 产能，技术许可）、HKCo（境外控股）、境内合资公司（资产沉淀） | 股权：美方 60–70% / Eric 20–25% / 10–15% |',
 '| ② 股权与资金 | 三方股比条形图 + 三期到账 | 650 万；首期 200（证据门 12 项）→ 二期 250（试点收口）→ 三期 200（结构确认）；60 天不齐即停 |',
 '| ③ 资产沉淀 | 境内＝资产持有人（IP、商标、内容库、平台 IP、国内账号与数据）；境外＝通道与结算（海外账号、海外合同、资金） | 商标类别 9/16/28/41/42 |',
 '| ④ 三条边界 | 境内不播出（负面清单 2024 第 13 条）｜IP 权属归合资公司（员工·外包·AI 生成物书面归属，波浪 IP 有偿不并表）｜授权链先查清（A1–A6） | — |',
 '| ⑤ 你的位置 | 工资 32–45 万/年（≤ 营收 12%）、股权 20–25%（4 年 vesting）、董事 1 席 + 重大事项否决权；三道门：证据门 → 试点收口 → 结构确认 | — |',
 '',
 '## 用法',
 '',
 '- **9:16 竖版**：手机看、发群、内部讲；',
 '- **16:9 横版**：会议投屏、与美方或波浪当面讲；',
 '- **嵌图版 docx**：直接贴进汇报材料或邮件正文；',
 '- 底部提示已印在图上：**数字为测算假设与谈判目标，非任何一方承诺；股权与出资安排以正式协议为准；对外文件不写股比、不写出资方身份。**',
 '',
 '## 注意',
 '',
 '1. 图中含**未获对方确认**的比例与金额，属谈判目标，非既成事实；',
 '2. 波浪 IP 为**外部授权**，不进合资公司资产表；',
 '3. 底层提示（现任身份先处理干净）在图中保留，仅内部件使用。',
 '',
]
io.open(os.path.join(D, '09_架构与资产沉淀_信息图_说明.md'), 'w', encoding='utf-8').write(chr(10).join(md))

# docx
doc = docx.Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.6)
sec.top_margin = sec.bottom_margin = Cm(1.6)
st = doc.styles['Normal']
st.font.name = 'Microsoft YaHei'
st.font.size = Pt(10.5)

doc.add_heading('架构与资产沉淀 · 信息图（09 号）', level=1)
p = doc.add_paragraph('IP 在境内 · 股权在境外 · 授权走合同　｜　结构未定版，内部件')
p.runs[0].font.size = Pt(10)
p.runs[0].font.color.rgb = RGBColor(0x60, 0x70, 0x88)
doc.add_picture(PNG9, width=Cm(17.8))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('图 1｜9:16 竖版（手机阅读与内部宣讲）').alignment = WD_ALIGN_PARAGRAPH.CENTER
for r in doc.paragraphs[-1].runs:
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x77, 0x86, 0x99)

doc.add_page_break()
doc.add_heading('图 2｜16:9 横版（会议投屏与当面沟通）', level=1)

sec2 = doc.add_section()
sec2.orientation = WD_ORIENT.LANDSCAPE
sec2.page_width, sec2.page_height = Cm(29.7), Cm(21)
sec2.left_margin = sec2.right_margin = Cm(1.4)
sec2.top_margin = sec2.bottom_margin = Cm(1.4)
doc.add_picture(PNG16, width=Cm(26.6))
doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('数字为测算假设与谈判目标，非任何一方承诺；股权与出资安排以正式协议为准。对外文件不写股比、不写出资方身份。').alignment = WD_ALIGN_PARAGRAPH.CENTER
for r in doc.paragraphs[-1].runs:
    r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor(0x77, 0x86, 0x99)

out = os.path.join(D, '09_架构与资产沉淀_信息图_嵌图版.docx')
doc.save(out)
print('docx', os.path.getsize(out))
print('files:', [f for f in sorted(os.listdir(D)) if f.startswith('09_')])
