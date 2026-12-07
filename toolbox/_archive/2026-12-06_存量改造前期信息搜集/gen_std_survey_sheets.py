# -*- coding: utf-8 -*-
"""追加18个信息组sheet"""
import sys
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

OUT = Path(sys.argv[1])
wb = openpyxl.load_workbook(OUT)

NAVY="0A2540"; NAVY2="16496F"; ORANGE="C26A22"; LGREY="F2F5F8"; WHITE="FFFFFF"
HEI="黑体"; FANG="仿宋_GB2312"; MING="方正小标宋简体"
thin = Side(style="thin", color="B8C4D0")
BORD = Border(left=thin, right=thin, top=thin, bottom=thin)

def setfont(cell, name, size, bold=False, color="000000"):
    cell.font = Font(name=name, size=size, bold=bold, color=color)

def build(code, name, owner, scope, how, colC, rows, widths=None):
    ws = wb.create_sheet(f"{code} {name}")
    ws.merge_cells("A1:G1")
    c = ws["A1"]; c.value = f"{code}  {name}"
    c.alignment = Alignment(horizontal="left", vertical="center"); setfont(c, HEI, 14, True, NAVY)
    ws.row_dimensions[1].height = 26
    ws.merge_cells("A2:G2")
    c = ws["A2"]; c.value = f"归口：{owner}　｜　适用：{scope}　｜　填写方式：{how}"
    c.alignment = Alignment(horizontal="left", vertical="center"); setfont(c, FANG, 9, False, "5A6B7B")
    ws.row_dimensions[2].height = 16
    hdr = ["序号","信息项",colC,"单位／格式要求","适用性","归口部门","备注（数据来源、时点、无法提供原因）"]
    for i,h in enumerate(hdr, start=1):
        c = ws.cell(row=3, column=i); c.value = h
        c.fill = PatternFill("solid", fgColor=NAVY); setfont(c, HEI, 9.5, True, WHITE)
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True); c.border = BORD
    ws.row_dimensions[3].height = 30
    w = widths or [6,30,42,20,12,15,34]
    for i,x in enumerate(w, start=1):
        ws.column_dimensions[get_column_letter(i)].width = x
    ws.freeze_panes = "C4"
    r = 4
    for idx,row in enumerate(rows, start=1):
        item,unit,scope_i,own,note = (list(row)+["","","","",""])[:5]
        for ci,v in enumerate([idx,item,"",unit,scope_i,own,note], start=1):
            c = ws.cell(row=r, column=ci); c.value = v; c.border = BORD
            c.alignment = Alignment(vertical="center", wrap_text=(ci in (2,4,7)))
            if ci in (1,5):
                c.alignment = Alignment(horizontal="center", vertical="center")
            setfont(c, FANG, 9 if ci in (4,5,6,7) else 9.5)
        if r % 2 == 0:
            for ci in range(1,8):
                ws.cell(row=r, column=ci).fill = PatternFill("solid", fgColor=LGREY)
        ws.row_dimensions[r].height = 30
        r += 1
    dv = DataValidation(type="list", formula1='"通用,全服填,有限服填,选填,不适用"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"E4:E{r-1}")
    ws.sheet_view.showGridLines = False
    return ws

GEN="通用"; FS="全服填"; LS="有限服填"; OPT="选填"
ENG="工程部"; FIN="财务部"; GM="总经办"; HR="人力资源部"; SAL="销售部"; SEC="安全部"

# 01 基础信息与填报回执
ws = wb.create_sheet("01 基础信息与回执")
ws.merge_cells("A1:G1")
c=ws["A1"]; c.value="01  基础信息与填报回执"; c.alignment=Alignment(horizontal="left",vertical="center"); setfont(c,HEI,14,True,NAVY)
ws.row_dimensions[1].height=26
ws.merge_cells("A2:G2")
c=ws["A2"]; c.value="本表须由酒店管理层签字确认，随其他信息表一并提交；未能提供的项目须在此汇总登记"; c.alignment=Alignment(horizontal="left",vertical="center"); setfont(c,FANG,9,False,"5A6B7B")
for i,w in enumerate([6,30,42,20,12,15,34], start=1):
    ws.column_dimensions[get_column_letter(i)].width=w
hdr=["序号","项目","填报内容","单位／格式要求","适用性","归口部门","备注"]
for i,h in enumerate(hdr,start=1):
    c=ws.cell(row=3,column=i); c.value=h; c.fill=PatternFill("solid",fgColor=NAVY); setfont(c,HEI,9.5,True,WHITE)
    c.alignment=Alignment(horizontal="center",vertical="center",wrap_text=True); c.border=BORD
ws.row_dimensions[3].height=30
r=4
basic=[
 ("填报单位（酒店全称）","","通用",GM,"与营业执照一致"),
 ("填报负责人／职务","","通用",GM,"对数据真实性负责"),
 ("联系电话","","通用",GM,"便于核对"),
 ("提交日期","YYYY-MM-DD","通用",GM,""),
 ("酒店类型","","通用",GM,"全服务／有限服务／度假／其他"),
 ("所属业态","","通用",GM,"城市商务／城市度假／旅游目的地／交通枢纽"),
 ("开业年份","","通用",GM,"首次开业"),
 ("最近一次改造年份","","通用",ENG,"含局部翻新"),
 ("客房总数","间","通用",ENG,"含所有房型"),
 ("现行品牌","","通用",GM,"如挂靠国际品牌请注明"),
 ("管理模式","","通用",GM,"自营／委托管理／租赁／联营"),
 ("拟改造主要原因","","通用",GM,"可多选并简述"),
 ("初步期望改造后档次","","通用",GM,""),
 ("初步倾向的品牌路径","","通用",GM,"沿用／换牌／更换品牌方／待定"),
 ("各信息组责任人名单","","通用",GM,"格式：组号-部门-姓名-电话，每组一行填备注栏"),
 ("未能提供的项目及原因","","通用",GM,"写明信息组编号、项目名称、原因；无则填「无」"),
]
for idx,(item,unit,scope_i,own,note) in enumerate(basic,start=1):
    for ci,v in enumerate([idx,item,"",unit,scope_i,own,note],start=1):
        c=ws.cell(row=r,column=ci); c.value=v; c.border=BORD
        c.alignment=Alignment(vertical="center",wrap_text=(ci in (2,4,7)))
        if ci in (1,5): c.alignment=Alignment(horizontal="center",vertical="center")
        setfont(c,FANG,9 if ci in (4,5,6,7) else 9.5)
    if r%2==0:
        for ci in range(1,8): ws.cell(row=r,column=ci).fill=PatternFill("solid",fgColor=LGREY)
    ws.row_dimensions[r].height=26; r+=1
# 未能提供项目登记区
r+=1
ws.merge_cells(start_row=r,start_column=1,end_row=r,end_column=7)
c=ws.cell(row=r,column=1); c.value="未能提供项目登记（信息组编号／项目名称／原因／后续可提供时间）"
c.fill=PatternFill("solid",fgColor=NAVY2); setfont(c,HEI,10,True,WHITE)
c.alignment=Alignment(horizontal="left",vertical="center"); ws.row_dimensions[r].height=22; r+=1
for k in range(6):
    for ci in range(1,8):
        c=ws.cell(row=r,column=ci); c.border=BORD
        if ci==1: c.value=""; 
    ws.row_dimensions[r].height=24; r+=1
ws.merge_cells(start_row=r+1,start_column=1,end_row=r+1,end_column=7)
c=ws.cell(row=r+1,column=1)
c.value="酒店负责人签字：____________    填表人：____________    日期：____________"
setfont(c,FANG,10); c.alignment=Alignment(horizontal="right",vertical="center")
ws.freeze_panes="C4"; ws.sheet_view.showGridLines=False

build("02","物业与建筑基础","工程部",GEN,"表内填报；建筑图纸见附件A2",
 "填报内容（请在此填写）",[
 ("占地面积","平方米","通用",ENG,""),
 ("总建筑面积","平方米","通用",ENG,"含地下"),
 ("地上／地下层数","层","通用",ENG,""),
 ("建筑高度／层高","米","通用",ENG,""),
 ("建筑结构形式","","通用",ENG,"框架／剪力墙／钢结构等"),
 ("建成年代","年","通用",ENG,""),
 ("客房总数与各房型数量（标准间／大床房／套房／无障碍房等）","间","通用",ENG,"按房型列明"),
 ("各房型净面积区间","平方米","通用",ENG,""),
 ("餐饮区域面积与餐位数","平方米／个","通用",ENG,"全服填"),
 ("会议区域面积与最大容纳","平方米／人","全服填",SAL,"有限服填「不适用」"),
 ("康乐设施（泳池／温泉／SPA／健身房等）","","通用",ENG,"有限服多为无，填「无」"),
 ("公区面积（不含客房）","平方米","通用",ENG,""),
 ("停车位数量（自营／合作）","个","通用",ENG,""),
 ("客房是否有外窗及窗型","","通用",ENG,"影响排烟与采光改造"),
 ("历次改造时间与内容","","通用",ENG,"含局部翻新、机电更新"),
])

build("03","经营基线数据","财务部",GEN,"附件提供；数据格式见备注",
 "是否已提供／文件名称",[
 ("近24个月主要经营指标","","通用",FIN,"月度表：客房收入、餐饮收入、其他收入、总收入、ADR、OCC、RevPAR、总成本、总人工成本、EBITDA"),
 ("近24个月客房出租率与平均房价（分月）","","通用",FIN,"与OTA口径差异请注明"),
 ("近24个月分渠道收入结构","","通用",FIN,"直营／OTA／协议／会议／团队等占比"),
 ("近24个月客源结构","","通用",SAL,"散客／协议／团队／旅行社／长住，含占比"),
 ("分产品收入结构（客房／餐饮／会议／康乐／其他）","","通用",FIN,""),
 ("经营现金流与资本性支出（近三年）","","通用",FIN,"用于判断改造资金承受力"),
 ("当前应收账款与账期结构","","通用",FIN,""),
 ("","","",""),
])

build("04","资产权属与财务基础","财务部",GEN,"表内填报；权属与合同文件见附件A4",
 "填报内容（请在此填写）",[
 ("产权主体","","通用",FIN,""),
 ("土地／房产证载用途与剩余使用年限","年","通用",FIN,"含土地剩余年期"),
 ("是否存在抵押、查封或其他权利限制","","通用",FIN,"如受限须说明原因"),
 ("当前总投资额与已投入改造投入","万元","通用",FIN,"区分原始投资与历次改造"),
 ("账面净值","万元","通用",FIN,""),
 ("近三年折旧摊销","万元／年","通用",FIN,""),
 ("业主方改造出资意愿与方式","","通用",GM,"自筹／业主出资／合资／贷款"),
 ("业主对改造目标的诉求与限制条件","","通用",GM,"不可动项、保留要求"),
 ("经营期与租赁／管理合同期限","","通用",FIN,"到期时点"),
 ("年租金或管理费水平与递增机制","万元／年","通用",FIN,"含递增条款"),
 ("改造期间能否停业／部分停业及可承受停业时长","月","通用",GM,"直接影响分期改造方案"),
 ("","","",""),
])

build("05","人员编制与运营效率","人力资源部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("在岗人数与编制数","人","通用",HR,"按部门"),
 ("近三年员工流动率","","通用",HR,""),
 ("各岗位平均薪酬与人工成本总额","万元","通用",HR,"含社保及福利"),
 ("人房比（在职员工数／客房数）","","通用",HR,""),
 ("用工形式结构（正式／劳务派遣／外包）","","通用",HR,""),
 ("关键岗位缺口与招聘难点","","通用",HR,""),
 ("培训体系与近三年培训投入","万元","通用",HR,""),
 ("组织架构图","","通用",HR,"附件形式"),
])

build("06","机电系统现状","工程部",GEN,"表内填报；设备台账见附件A6",
 "填报内容（请在此填写）",[
 ("冷热源：主机品牌型号、台数、制冷量、能效等级、投用年份","","通用",ENG,""),
 ("锅炉与热源：品牌型号、台数、投用年份","","通用",ENG,""),
 ("配电：变压器容量与台数、投用年份、供电引入方式、备用电源配置","","通用",ENG,""),
 ("电梯：台数、品牌、载重、投用年份、最近检验结论、是否需更换","","通用",ENG,"影响改造可行性"),
 ("给排水：水泵、水箱、二次供水方式、管网材质与敷设年份","","通用",ENG,""),
 ("新风与空调末端形式","","通用",ENG,""),
 ("生活热水系统形式与供应能力","","通用",ENG,""),
 ("智能化系统现状（PMS／CRS／CRM／自助机／客控）","","通用",ENG,"是否可承接集团数智化穿透"),
 ("弱电系统（网络、安防、监控、无线覆盖）","","通用",ENG,""),
 ("已停产设备的配件清单（品牌、型号、缺件名称）","","通用",ENG,"影响设备更换方案"),
 ("近三年机电系统故障与维修记录","","通用",ENG,""),
])

build("07","消防系统现状","安全部＋工程部",GEN,"表内填报；消防文件见附件A7",
 "填报内容（请在此填写）",[
 ("火灾自动报警系统：品牌型号、投用年份、最近检测结论","","通用",SEC,""),
 ("自动喷淋系统：品牌型号、投用年份、最近检测结论","","通用",SEC,""),
 ("消火栓系统与消防水池","","通用",SEC,""),
 ("防排烟系统形式与状态","","通用",SEC,""),
 ("防火分区与疏散宽度、疏散距离现状核算数据","","通用",SEC,"改造后是否达标的关键约束"),
 ("应急照明与疏散指示系统","","通用",SEC,""),
 ("灭火器材配置与有效期","","通用",SEC,""),
 ("消防验收或备案文件","","通用",SEC,"附件A7"),
 ("现有消防图纸","","通用",ENG,"附件A7"),
 ("能否分批验收的可行性说明","","通用",ENG,"直接影响分期改造方案"),
 ("消防维保单位与维保记录","","通用",SEC,""),
])

build("08","结构安全与鉴定","工程部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("结构检测与安全性鉴定报告","","通用",ENG,"含抗震承载力结论"),
 ("近三年结构改造或加固记录","","通用",ENG,""),
 ("楼板活荷载与集中荷载限制","","通用",ENG,"影响康乐与空间改造"),
 ("地下水位与渗漏情况","","通用",ENG,""),
 ("基础与沉降观测情况","","通用",ENG,""),
 ("","","",""),
])

build("09","设备台账与剩余寿命","工程部",GEN,"附件提供；按系统分别成表",
 "是否已提供／文件名称",[
 ("厨房设备台账","","全服填",ENG,"品牌型号、数量、投用年份、剩余寿命"),
 ("电梯设备台账","","通用",ENG,"同上"),
 ("发电机组台账","","通用",ENG,"同上"),
 ("锅炉设备台账","","通用",ENG,"同上"),
 ("空调系统设备台账","","通用",ENG,"同上"),
 ("配电系统设备台账","","通用",ENG,"同上"),
 ("给排水设备台账","","通用",ENG,"同上"),
 ("排油烟系统设备台账","","全服填",ENG,"同上"),
 ("弱电设备台账","","通用",ENG,"同上"),
 ("消防设备台账","","通用",ENG,"同上"),
 ("特种设备（电梯、锅炉、压力容器）使用登记与定期检验","","通用",ENG,"含检验有效期"),
])

build("10","能耗与运行成本","工程部＋财务部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("近三年逐月用电量与电费","","通用",ENG,""),
 ("近三年逐月天然气用量与费用","","通用",ENG,"有限服务型无天然气填「无」"),
 ("近三年逐月用水量与水费","","通用",ENG,""),
 ("近三年维保费用（分系统）","","通用",ENG,""),
 ("单位面积能耗与单位客房能耗","","通用",ENG,"与同档酒店对标"),
 ("能源合同形式与单价","","通用",ENG,""),
 ("","","",""),
])

build("11","改造限制条件与审批","工程部＋总经办",GEN,"表内填报；报建文件见附件A11",
 "填报内容（请在此填写）",[
 ("规划条件与可建容积率、限高","","通用",ENG,"改造后能否加建或增加面积"),
 ("报建与审批限制","","通用",ENG,"含是否需重新报建"),
 ("既有建筑改造的审批路径与周期","","通用",ENG,""),
 ("消防设计审查与验收要求（含能否分批）","","通用",ENG,""),
 ("环保与排污限制","","通用",ENG,"含餐饮油烟、噪声排放"),
 ("特种设备改造的限制","","通用",ENG,""),
 ("不可动项与业主保留要求","","通用",GM,"如保留立面、保留租户"),
 ("改造施工期间经营不中断要求","","通用",GM,"能否分区施工"),
 ("政府支持政策与可争取的奖补","","通用",GM,"含文旅专项与改造补贴"),
 ("","","",""),
])

build("12","设计与检测成果","工程部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("建筑竣工图（CAD或PDF）","","通用",ENG,"含各层平面"),
 ("结构、机电、消防施工图","","通用",ENG,""),
 ("历次改造图纸","","通用",ENG,""),
 ("已有检测与评估报告","","通用",ENG,"结构、防水、电气、消防"),
 ("室内装饰图纸与软装清单","","通用",ENG,""),
 ("厨房与洗衣房工艺图","","全服填",ENG,""),
 ("园区总平面与室外管网图","","通用",ENG,""),
])

build("13","品牌标准与合同","总经办",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("现行品牌最新版设计与运营标准","","通用",GM,""),
 ("近三年品牌标准审计报告及遗留整改项清单","","通用",GM,"影响改造必做项"),
 ("品牌方历次整改通知与回复","","通用",GM,""),
 ("现行管理合同或租赁合同","","通用",GM,"含期限、递增、退出条款"),
 ("合同中与改造、品牌更换相关的限制条款","","通用",GM,"换牌可行性的关键"),
 ("业主对品牌现状的意见","","通用",GM,""),
])

build("14","竞品与对标数据","销售部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("同区域同档次竞对清单","","通用",SAL,"含直接竞对、高端竞对与替代品"),
 ("竞对价格与评分对标","","通用",SAL,"STR或类似报告"),
 ("竞对房量、开业年份、产品构成","","通用",SAL,""),
 ("本酒店在同城的相对位置","","通用",SAL,"经营与产品维度"),
 ("现有会员体系与直销渠道占比","","通用",SAL,"改造后直销目标的基础"),
 ("客诉集中项清单","","通用",SAL,"直接指向改造必做项"),
])

build("15","客户与信息系统","财务部＋销售部",GEN,"附件提供",
 "是否已提供／文件名称",[
 ("近24个月客史数据结构与留存情况","","通用",FIN,"能否支持会员画像与复购测算"),
 ("会员体系归属与打通现状","","通用",GM,"集团会员统一方案的接入前提"),
 ("PMS／CRS／CRM品牌与版本","","通用",ENG,"是否具备接入条件"),
 ("收入数据归集口径与报表能力","","通用",FIN,"影响收益管理落地"),
 ("中央预订与集团直销在店落地情况","","通用",GM,""),
 ("","","",""),
])

build("16","产品体系与业态特色","销售部＋餐饮部",GEN,"表内填报",
 "填报内容（请在此填写）",[
 ("餐饮设施：餐厅数、餐位、菜系、特色菜","","全服填",SAL,"有限服填「不适用」"),
 ("会议与宴会：场地数、容纳量、设施配置","","全服填",SAL,""),
 ("康乐设施：泳池／温泉／SPA／健身房等","","通用",SAL,""),
 ("主题与在地文化资源利用现状","","通用",SAL,"主题文化型改造的素材基础"),
 ("婚宴与本地生活服务","","全服填",SAL,""),
 ("特色产品与卖点清单","","通用",SAL,""),
 ("文化主题或IP资源现状","","通用",SAL,""),
])

build("17","现状问题与改造诉求","总经办",GEN,"表内填报",
 "填报内容（请在此填写）",[
 ("当前经营面临的核心问题（前3项）","","通用",GM,""),
 ("业主最希望改造解决的问题","","通用",GM,""),
 ("必须保留的经营特色","","通用",GM,""),
 ("维持性改造清单（轻重缓急）","","通用",ENG,"影响改造优先级排序"),
 ("本酒店希望达到的档次与目标客群","","通用",GM,""),
 ("是否愿意引入外部品牌或专业运营方","","通用",GM,""),
 ("可否接受边经营边改造","","通用",GM,""),
 ("其他需要说明的情况","","通用",GM,""),
])

build("18","附件清单与提交回执","各归口部门",GEN,"表内填报；附件随表提交",
 "是否已提供／文件名称",[
 ("建筑图纸（各层平面、客房布置、消防系统）","CAD或PDF","通用",ENG,"A2"),
 ("竣工图与历次改造图纸","CAD或PDF","通用",ENG,"A12"),
 ("产权证书、土地使用年限证明","扫描件","通用",FIN,"A4"),
 ("抵押与权利限制证明","扫描件","通用",FIN,"A4"),
 ("管理合同／租赁合同及补充协议","扫描件","通用",GM,"A13"),
 ("近24个月经营数据表","Excel","通用",FIN,"A3"),
 ("近三年能耗与维保费用表","Excel","通用",ENG,"A10"),
 ("设备台账（按系统）","Excel","通用",ENG,"A9"),
 ("人员编制与人工成本表","Excel","通用",HR,"A5"),
 ("结构检测与鉴定报告","PDF","通用",ENG,"A8"),
 ("消防验收或备案文件","扫描件","通用",SEC,"A7"),
 ("特种设备登记与检验证明","扫描件","通用",ENG,"A9"),
 ("审批与报建相关文件","扫描件","通用",ENG,"A11"),
 ("品牌标准与审计报告","PDF","通用",GM,"A13"),
 ("竞品与对标数据","Excel","通用",SAL,"A14"),
 ("客诉集中项清单","Excel","通用",SAL,"A14"),
 ("客史数据与信息系统说明","Excel","通用",FIN,"A15"),
 ("酒店现场照片（客房、公区、餐饮、机电、外立面）","JPG","通用",GM,""),
 ("改造图纸或方案（如已有）","PDF","通用",GM,""),
])

wb.save(OUT)
print("SAVED", OUT, OUT.stat().st_size)
print("SHEETS:", len(wb.sheetnames))
for s in wb.sheetnames: print("  ", s)