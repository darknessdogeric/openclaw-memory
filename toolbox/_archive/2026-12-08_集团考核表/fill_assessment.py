# -*- coding: utf-8 -*-
"""Fill the 2027 performance-assessment table for the Industry Development Department."""
import sys, shutil, math, io
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment

src = Path(sys.argv[1]); out = Path(sys.argv[2])
shutil.copyfile(src, out)
wb = openpyxl.load_workbook(out)
ws = wb['1.安逸酒店集团']

BASE = '完成目标值得X分；完成值较目标值每增长或降低1%，加或扣X分，按线性比例得分，最多加X分，扣完为止。'

E = {}
E[11] = ('「锦绣天府号」稳定运营。2027年运营综合服务费收入700万元，列车项目贡献毛利170万元'
         '（成本收入比75.45%，延续2026年1—10月实际发生数）；项目层面实现利润240万元。')
F = {}
F[11] = (BASE + '产业发展部考核口径：以安逸酒店集团确认的运营综合服务费收入与列车项目毛利为准，'
         '数据来源为财务金融部2027年度决算及内部结算台账；项目层面利润240万元为银创产融资本方'
         '与心已远旅行社交付口径，不作为产业发展部单独计分依据。')
E[13] = ('2027年底建成集团AI体系应用层并完成首批试点。统一底座由集团“AI与数据中台”模块统一建设；'
         '集团层面落地内部办公与数据分析两项能力，单店层面完成收益管理与客户需求洞察雷达首批试点。'
         '应用层费用80万元（以立项批复为准），产业发展部2027年信息化支出43.5万元。')
F[13] = (BASE + '以立项批复、招标合同、阶段验收记录及集团信息化验收为准。立项未获批复、底座接口'
         '未按期开放或试点未通过验收的，对应部分按未完成计。数字中台三期不纳入本项考核。')
E[15] = ('2027年底实现销售收入500万元（二销业务由安逸产业公司承接，产业发展部承担督导责任）。'
         '产业发展部考核口径为督导到位与机制建立：完成新品牌第35类商标注册，私域平台上线并可下单可结算，'
         '线下点位由2个增至10个以上，运营商接入3家以上，双方每两周沟通与数据汇总机制运行；'
         '集团侧分账收入48万元（首年GMV240万元基准、分账比例20%）。')
F[15] = (BASE + '销售收入500万元由安逸产业公司承担实现责任，产业发展部不单独计分；督导到位情况按季度'
         '通报节点考核，数据来源为产业发展部季度台账与集团新零售分账凭证。')

NEW = {}
NEW[18] = {
  'C': '品牌与产品标准输出',
  'E': ('2027年底形成主题文化酒店品牌命名规则、产品标准与输出方法，输出手册与交付清单各1套；'
         '以国堰宾馆为样板，新增按该范式落地项目不少于1个。新签战略合作框架协议不少于6项，'
         '其中雅高、笙美、悦榕、上海锦江、中旅西南、空港投资六方推进落地不少于3项；'
         '储备项目不少于10个，签约落地不少于3个。'),
  'F': (BASE + '以交付手册、交付清单、框架协议及转协议正式文本、项目立项文件为准。'),
  'G': '产业发展部',
  'H': '集团三年行动方案',
}
NEW[26] = {
  'C': '管道费体系建设与部门直接创收',
  'E': ('2027年底完成管道费台账建立与已输出项目全年应收归集开票，向下属酒店完成首轮赋能全覆盖；'
         '管道费归集200万元以上、安逸会务100万元以上、新零售分账48万元以上，部门直接创收合计350万元以上；'
         '新增争取省级以上政策性奖补不少于2项、资金到位不少于2000万元。'),
  'F': (BASE + '以财务金融部确认的管道费归集与分账凭证、奖补资金到位文件为准。'),
  'G': '产业发展部',
  'H': '集团三年行动方案',
}

def setv(row, col, val, halign=None):
    c = ws['%s%d' % (col, row)]
    c.value = val
    if halign:
        c.alignment = Alignment(horizontal=halign, vertical='center', wrap_text=True)
    return c

for r in (11, 13, 15):
    setv(r, 'E', E[r])
    setv(r, 'F', F[r])
    ne = len(E[r]); nf = len(F[r])
    lines = max(math.ceil(ne / 36.0), math.ceil(nf / 24.0))
    ws.row_dimensions[r].height = max(ws.row_dimensions[r].height or 0, lines * 15.5 + 6)
    print('R%d filled  E=%d字 F=%d字 行高=%s' % (r, ne, nf, ws.row_dimensions[r].height))

for r, d in NEW.items():
    for col, val in d.items():
        halign = 'center' if col in ('C', 'G', 'H') else None
        setv(r, col, val, halign)
    ne = len(d['E']); nf = len(d['F'])
    lines = max(math.ceil(ne / 36.0), math.ceil(nf / 24.0))
    ws.row_dimensions[r].height = lines * 15.5 + 6
    print('R%d NEW  %s | E=%d字 行高=%s' % (r, d['C'], ne, ws.row_dimensions[r].height))

# G10 追加产业发展部（品牌管理输出为产发部 2027 第一目标，2026 年品牌输出数亦由产发部牵头）
g10 = ws['G10'].value
if g10 and '产业发展部' not in str(g10):
    ws['G10'] = str(g10) + ' / 产业发展部'
    print('G10 ->', ws['G10'].value)

wb.save(out)
print('SAVED', out, out.stat().st_size)