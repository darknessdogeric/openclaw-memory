# -*- coding: utf-8 -*-
"""Fill ONLY column F (assessment method) for the rows owned by the Industry Development Department.
Columns C/E/G/H are pre-filled and MUST NOT be modified.
"""
import sys, shutil, math
from pathlib import Path
import openpyxl

src = Path(sys.argv[1]); out = Path(sys.argv[2])
shutil.copyfile(src, out)
wb = openpyxl.load_workbook(out)
ws = wb['1.安逸酒店集团']

BASE = '完成目标值得X分；完成值较目标值每增长或降低1%，加或扣X分，按线性比例得分，最多加X分，扣完为止。'

F = {}
F[11] = (BASE + chr(10) +
  '具体考核办法：' + chr(10) +
  '①“实现利润240万元”按“锦绣天府号”项目经营口径核算，指2027年度列车运营经审计确认的净利润；' + chr(10) +
  '②数据来源为四川银创产融资本控股有限公司、四川心已远国际旅行社与安逸酒店集团三方年度结算确认文件，经财务金融部复核确认；' + chr(10) +
  '③上年度利润于2028年3月31日前完成确认，逾期未确认的按未完成计；' + chr(10) +
  '④因我方原因导致列车停运、重大安全事故或未履行运营方义务造成运营中断的，利润目标不计分，按未完成计。')
F[13] = (BASE + chr(10) +
  '具体考核办法：' + chr(10) +
  '①“总投入150万元”按2027年度实际支付并计入项目成本的费用总额口径核算，含研发投入、外包服务费、软硬件采购与第三方数据采购，不含集团统一底座建设费用与人力成本；' + chr(10) +
  '②“建成数字中台三期”“建成集团AI体系架构”以项目立项批复、招采合同、阶段验收记录及集团信息化验收合格结论为准，未取得验收合格结论的，对应部分视为未完成；' + chr(10) +
  '③立项未获批复、集团统一底座接口未按期开放导致无法实施的部分，不计入我方责任，据实调整目标值；' + chr(10) +
  '④数据来源为财务金融部成本台账与集团科技口验收记录，上年度于2028年3月31日前完成确认。')
F[15] = (BASE + chr(10) +
  '具体考核办法：' + chr(10) +
  '①“实现销售收入500万元”为安逸茶业公司2027年度销售增量部分，由茶叶公司承担实现责任；产业发展部承担督导责任，不就销售额单独计分，按督导节点完成情况计分；' + chr(10) +
  '②计分节点：2027年3月31日前完成新品牌商标注册申报、私域平台上线并具备下单结算功能；2027年6月30日前线下点位由2个增至10个以上、运营商接入3家以上；2027年9月30日前形成可复制的点位运营手册；' + chr(10) +
  '③节点达成以商标受理通知、平台上线验证记录、点位与运营商清单、运营手册正式文本为准，按季通报，季末节点未达不计入该项得分；' + chr(10) +
  '④数据来源为产业发展部季度台账与集团新零售业务通报。')

for r in (11, 13, 15):
    c = ws['F%d' % r]
    c.value = F[r]
    lines = 0
    for seg in F[r].split(chr(10)):
        lines += max(1, math.ceil(len(seg) / 23.0))
    ws.row_dimensions[r].height = max(ws.row_dimensions[r].height or 0, lines * 15.5 + 6)
    print('F%d filled  %d字 行高=%s' % (r, len(F[r]), ws.row_dimensions[r].height))

wb.save(out)
print('SAVED', out, out.stat().st_size)