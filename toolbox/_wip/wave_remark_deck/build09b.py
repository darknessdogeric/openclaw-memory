# -*- coding: utf-8 -*-
import io, os, glob, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
T = r'D:\B166ER-openclaw\workspace\toolbox\_wip\wave_remark_deck'
PY = r'C:\Users\ericz\python-sdk\python3.13.2\python.exe'
BAD = ['ERIC', 'Eric', '张实', 'B166ER', '创始人', '中国区负责人', '在职身份', '你的位置']
for f in sorted(glob.glob(os.path.join(D, '09B_*'))):
    if f.endswith('.html') or f.endswith('.md'):
        t = io.open(f, encoding='utf-8').read()
        hits = [b for b in BAD if b in t]
        print(os.path.basename(f), '->', 'CLEAN' if not hits else ('HITS: ' + str(hits)))

# 说明 md
md = [
 '# 架构与资产沉淀 · 信息图说明（09B 号 · 对外版）',
 '',
 '**成文** 2026-12-15｜**性质** 对外洽谈用（内部版见 09 号）',
 '',
 '## 与内部版（09 号）的差别',
 '',
 '| 项 | 内部版 09 | 对外版 09B |',
 '|---|---|---|',
 '| 主体称谓 | 波浪新文化 / 美方技术方 / Eric | 内容与运营合作方 / 海外技术方 / 团队激励池 |',
 '| 个人角色 | 出现「创始人 · 中国区负责人」 | 不出现 |',
 '| 报酬模块 | 工资、股权、董事与否决权 | 整块删除，替换为「为什么这样搭」 |',
 '| 提示语 | 含「在职身份先处理干净」 | 已删除 |',
 '| 署名 | ERIC & B166ER | 无 |',
 '',
 '## 一句话',
 '',
 '**IP 在境内 · 股权在境外 · 授权走合同。** 境内合资公司（HKCo 控股 70%）持有新创 IP、商标、内容库、平台 IP 与国内账号；HKCo 持有海外账号、海外发行合同、海外客户与资金通道；两地以授权与制作服务费两条合同连接。',
 '',
 '## 五个模块',
 '',
 '1. **结构图**：合作方（自有 IP，有偿授权、不并表）｜海外技术方（AI 产能，技术许可、不一次性入股）｜HKCo（境外控股）｜境内合资公司（资产沉淀）；',
 '2. **股权与资金**：投资方 60–70% / 团队激励池 20–25% / 合作方 10–15%；650 万分三期，60 天不齐即停；',
 '3. **资产沉淀**：境内＝资产持有人；境外＝通道与结算；',
 '4. **三条边界**：境内不播出｜IP 权属归合资公司｜授权链先查清；',
 '5. **为什么这样搭**：资产在境内、股权在境外、授权走合同；推进节奏三道门。',
 '',
 '## 用法',
 '',
 '- 9:16 竖版：手机阅读与宣讲；16:9 横版：会议投屏；嵌图版 docx：直接贴材料。',
 '- 数字为测算假设与洽谈目标，非任何一方承诺；股权与出资安排以正式协议为准。',
 '',
]
io.open(os.path.join(D, '09B_架构与资产沉淀_信息图_对外版_说明.md'), 'w', encoding='utf-8').write(chr(10).join(md))

# 嵌图版 docx
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
P9 = os.path.join(D, '09B_架构与资产沉淀_信息图_对外版_9x16.png')
P16 = os.path.join(D, '09B_架构与资产沉淀_信息图_对外版_16x9.png')
doc = docx.Document()
st = doc.styles['Normal']; st.font.name = 'Microsoft YaHei'; st.font.size = Pt(10.5)
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(1.6); sec.top_margin = sec.bottom_margin = Cm(1.6)
doc.add_heading('架构与资产沉淀 · 信息图（对外版）', level=1)
p = doc.add_paragraph('IP 在境内 · 股权在境外 · 授权走合同　｜　结构未定版，供洽谈用')
p.runs[0].font.size = Pt(10); p.runs[0].font.color.rgb = RGBColor(0x60, 0x70, 0x88)
doc.add_picture(P9, width=Cm(17.8)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('图 1｜9:16 竖版').alignment = WD_ALIGN_PARAGRAPH.CENTER
for rr in doc.paragraphs[-1].runs:
    rr.font.size = Pt(8.5); rr.font.color.rgb = RGBColor(0x77, 0x86, 0x99)
doc.add_page_break()
doc.add_heading('图 2｜16:9 横版', level=1)
s2 = doc.add_section(); s2.orientation = WD_ORIENT.LANDSCAPE
s2.page_width, s2.page_height = Cm(29.7), Cm(21)
s2.left_margin = s2.right_margin = Cm(1.4); s2.top_margin = s2.bottom_margin = Cm(1.4)
doc.add_picture(P16, width=Cm(26.6)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph('数字为测算假设与洽谈目标，非任何一方承诺；股权与出资安排以正式协议为准。').alignment = WD_ALIGN_PARAGRAPH.CENTER
for rr in doc.paragraphs[-1].runs:
    rr.font.size = Pt(8.5); rr.font.color.rgb = RGBColor(0x77, 0x86, 0x99)
out = os.path.join(D, '09B_架构与资产沉淀_信息图_对外版_嵌图版.docx')
doc.save(out)
print('docx', os.path.getsize(out))
