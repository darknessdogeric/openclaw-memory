# -*- coding: utf-8 -*-
"""intake.py —— 酒店测算需求采集与提问引擎

用法：
    python intake.py --profile profile.json --out 补数清单.md
    python intake.py --demo                 # 打印分类判定示例
输入 profile.json 至少含：
    property_situation  租赁改造|自持改造|新建自建|委托管理|加盟改造
    property_type      存量改造|新建|租赁物业|自有物业
    city_tier          一线|新一线|二线|三线|四线及以下
    district           核心商务区|次核心|新兴板块|交通枢纽|旅游目的地|度假带|产业园区|其他
    brand_tier         经济型|舒适型|中端|中高端|高端|奢华
    rooms               客房数（可空）
    usage              商务|休闲|团队会展|景区度假|长住公寓|混合
    season             强季节|弱季节|无
"""
import io, os, sys, json, argparse
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CITY = ["一线", "新一线", "二线", "三线", "四线及以下"]
DISTRICT = ["核心商务区", "次核心", "新兴板块", "交通枢纽", "旅游目的地", "度假带", "产业园区", "其他"]
TIER = ["经济型", "舒适型", "中端", "中高端", "高端", "奢华"]
SITUATION = ["租赁改造", "自持改造", "新建自建", "委托管理", "加盟改造"]
PTYPE = ["存量改造", "新建", "租赁物业", "自有物业"]
USAGE = ["商务", "休闲", "团队会展", "景区度假", "长住公寓", "混合"]

# 提问库：q=问题 / why=为什么卡结论 / src=去哪取数 / fb=取不到怎么办（降级）
Q = {
 "rooms": dict(q="客房数与房型结构（可售间夜按房型拆分）？",
   why="可售房夜数＝客房数×365，一切收入指标的基数",
   src="物业图纸/消防验收/房间清册；房型表问业主或运营方",
   fb="用建筑面积÷单房面积反推，并标 低置信度"),
 "area": dict(q="地上计容建筑面积与单房建筑面积（含公区摊分口径）？",
   why="单平造价与单房造价的换算基础",
   src="规划许可证/不动产证/竣工图",
   fb="用同物业类型经验值倒推，标 低置信度"),
 "rent": dict(q="年租金、递增率、免租期、押金、租金是否含物业与推广费？",
   why="租赁情形下租金是刚性成本，直接决定现金流与可行性",
   src="租赁合同/意向书/业主报价单",
   fb="用周边可比物业租金区间估算，标 低置信度并做敏感性"),
 "lease_term": dict(q="租期年限与到期处置（续约/退出假设）？",
   why="期末价值与残值假设",
   src="租赁合同",
   fb="假设与运营期同长，标 低置信度"),
 "brand": dict(q="品牌与管理模式（自有/加盟/特许/委托管理）？是否已有品牌方意向与报价？",
   why="决定品牌许可费、CRS费、奖励管理费，以及能否套集团品牌预设",
   src="品牌合作意向书/委托管理合同/品牌方报价单",
   fb="按品牌档次取行业区间，标 中置信度"),
 "city": dict(q="项目所在城市与城市线级？同商圈可比竞对的 ADR 与 OCC 实测值？",
   why="ADR/OCC 是收入端第一敏感参数；城市线级决定基准档次",
   src="STR/浩华月报；竞对官网与OTA价格快照；统计局与文旅局公报",
   fb="用城市线级基准区间，标 低置信度并做敏感性"),
 "comp_set": dict(q="半径 1.5–2km 内竞对清单（直邻与正面竞对）及其最近实际 ADR/OCC？",
   why="可比集是市场可达收入的上限",
   src="实地走访截图＋OTA 历史价；华住/锦江门店披露",
   fb="只做数量级判断，明确写不可测算，列阻断项"),
 "district": dict(q="区位与客流结构（白天客流/夜间客流/展会与景区在旺季的影响）？",
   why="区位决定淡旺季幅度与出租率天花板",
   src="实地走访计数；商圈报告；景区/会展局数据",
   fb="用城市线级与区位的典型季节性，标 低置信度"),
 "usage": dict(q="客群结构与用途（商务/休闲/团队会展/景区度假/长住）及其占比？",
   why="决定餐饮会议康养收入占比与成本率",
   src="同物业历史经营数据；业主访谈",
   fb="用品牌档次与用途的典型占比，标 中置信度"),
 "season": dict(q="季节性幅度（旺季月出租率 ÷ 淡季月出租率）与旺季月数？",
   why="决定爬坡期长度与现金流缺口出现在哪个月",
   src="历史月度经营报表；同商圈月度 ADR/OCC 曲线",
   fb="用城市线级典型季节曲线，标 低置信度"),
 "guestroom_split": dict(q="散客/团队/长住/OTA 间夜占比？",
   why="间夜结构 × 各渠道 ADR 系数决定加权 ADR",
   src="PMS 渠道报表；OTA 占比可从 OTA 曝光反推",
   fb="用品牌档次默认结构，标 中置信度"),
 "ota_double_count": dict(q="OTA 挂牌价是否含双早？在计算客房收入时早餐是否已计入餐饮收入？",
   why="历史教训：OTA 挂牌价含双早，若再扣早餐成本即双重折让",
   src="OTA 价格快照拆解（是否含早）；餐饮收入口径定义",
   fb="未确认前按不含早口径测算并单列敏感性，列阻断项"),
 "fitout": dict(q="改造范围清单与单价（土建/机电/精装/FF&E/弱电），是否含客房全拆？",
   why="决定硬成本与单房造价；改造系数只用于对标，不用于算钱",
   src="设计概算/施工图预算/施工合同/清单",
   fb="按同物业类型单房造价经验值，标 低置信度"),
 "capex_split": dict(q="建设期投入跨年比例？",
   why="现金流年序分配与建设期利息",
   src="施工进度计划",
   fb="全部计入年序 0，标 假设"),
 "stop_loss": dict(q="改造期停业损失（停业月数、可售房损失率）？",
   why="存量改造的隐性成本，易被漏掉",
   src="施工组织设计/业主确认的停业方案",
   fb="按改造月数×停业影响系数估算，列阻断项"),
 "debt": dict(q="是否计入融资？贷款比例、利率、期限？",
   why="股权 IRR 与项目 IRR 差异；建设期利息进入投资额",
   src="融资方案/银行意向",
   fb="按行业默认结构，标 中置信度"),
 "tax": dict(q="税务口径（增值税及附加、企业所得税、土地使用税与房产税是否含）？",
   why="净现金流与 IRR",
   src="财务口径确认/税务顾问",
   fb="用模板默认口径并显式标注"),
 "exit": dict(q="期末处置假设（是否计入期末价值、资本化率）？",
   why="NPV 结论",
   src="资产管理方意见/投资委员会口径",
   fb="按模板默认（不计入），并单列含期末价值情景"),
 "renew_capex": dict(q="运营期 FF&E 储备金比例与重大改造计划？",
   why="长期现金流真实性",
   src="运营预算/品牌方标准",
   fb="用行业经验 2%–3%，标 中置信度"),
 "opex_bench": dict(q="人工编制与能耗基线（可比同物业的人房比与元/间能耗）？",
   why="GOP 与 EBITDA 的成本端",
   src="同物业历史报表；当地公用事业价目",
   fb="用品牌预设值，标 中置信度"),
 "conflicts": dict(q="口径冲突点：财务/运营/品牌三方数据打架时以谁为准？",
   why="历史教训：多源不一致时必须先建唯一权威答案",
   src="由 Eric 指定权威源",
   fb="无权威源则该指标列阻断项，不进模型"),
}

TIER_MAP = {
 "经济型": ("有限服务", "低"), "舒适型": ("有限服务", "低中"), "中端": ("有限服务", "中"),
 "中高端": ("有限服务", "中高"), "高端": ("全服务", "高"), "奢华": ("全服务", "高"),
}
USAGE_FB = {"景区度假": "度假带", "团队会展": "商务", "长住公寓": "商务", "休闲": "商务", "混合": "商务"}


def classify(p):
    city = p.get("city_tier", "")
    dist = p.get("district", "")
    tier = p.get("brand_tier", "")
    sit = p.get("property_situation", "")
    ptype = p.get("property_type", "")
    usage = p.get("usage", "")
    rooms = p.get("rooms") or 0
    tpl, conf = TIER_MAP.get(tier, ("全服务", "中"))
    # 用途覆盖：景区度假/长住 → 全服务；会议会展占比高 → 全服务
    if usage in ("景区度假", "长住公寓"):
        tpl = "全服务"
    if p.get("has_conference") or p.get("meeting_heavy"):
        tpl = "全服务"
    # 标准市场判定：城市线级 + 区位 + 物业类型 三者都落在常见组合，且有可比数据
    standard = bool(p.get("comp_data_available")) and ptype in ("存量改造", "租赁物业") and city in ("一线", "新一线", "二线")
    if city in ("三线", "四线及以下") and dist in ("旅游目的地", "度假带"):
        standard = False
    # 规模档
    if rooms == 0:
        scale = "未知（待补）"
    elif rooms < 100:
        scale = "小型（<100 间）"
    elif rooms < 200:
        scale = "中型（100–200 间）"
    elif rooms < 400:
        scale = "大型（200–400 间）"
    else:
        scale = "超大型（≥400 间）"
    # 非标触发项
    custom_reasons = []
    if ptype == "新建":
        custom_reasons.append("新建项目无存量基准，单房造价与爬坡须自建口径")
    if city in ("三线", "四线及以下"):
        custom_reasons.append("低线级城市 ADR 与出租率天花板须用同城实测，不得套用一二线基准")
    if dist in ("旅游目的地", "度假带", "产业园区", "新兴板块"):
        custom_reasons.append("非核心区位，季节性与可达收入须实测")
    if usage in ("景区度假", "长住公寓"):
        custom_reasons.append("非常规客群（度假/长住），ADR 系数与餐饮结构不可套商务标准")
    if p.get("fitout_deep"):
        custom_reasons.append("重装改造（含结构/机电全拆），造价口径与轻改不可比")
    return dict(template=tpl, brand_tier=tier, tier_confidence=conf, city_tier=city,
                district=dist, property_type=ptype, property_situation=sit,
                usage=usage, scale=scale, market="标准市场" if standard else "非标市场",
                custom_reasons=custom_reasons,
                params_from_preset=27, params_manual=61)


def questions_for(p, cls):
    need = []
    if cls["property_situation"] in ("租赁改造", "委托管理"):
        need += ["rent", "lease_term"]
    if cls["property_type"] in ("存量改造", "自有物业"):
        need += ["fitout", "stop_loss", "capex_split"]
    if cls["property_type"] == "新建":
        need += ["fitout", "capex_split"]
    need += ["rooms", "area", "brand", "city", "comp_set", "district", "usage", "season",
             "guestroom_split", "ota_double_count", "debt", "tax", "exit", "renew_capex",
             "opex_bench", "conflicts"]
    if cls["usage"] in ("团队会展", "混合"):
        need.append("guestroom_split")
    seen, out = set(), []
    for k in need:
        if k in seen:
            continue
        seen.add(k)
        out.append((k, Q[k]))
    return out


def render(p, cls, qs, out=None):
    L = []
    L.append("# 酒店测算补数清单（提问引擎输出）")
    L.append("")
    L.append("生成时间：2026-12-05 ｜ 项目标识：%s" % (p.get("name") or "未命名"))
    L.append("")
    L.append("## 一、分类判定")
    L.append("")
    L.append("| 维度 | 判定 |")
    L.append("|---|---|")
    for k in ("template", "market", "city_tier", "district", "property_type",
              "property_situation", "usage", "scale", "brand_tier"):
        L.append("| %s | %s |" % (k, cls.get(k)))
    L.append("| 参数来源 | 预设带出 %d 项 ／ 手工必填 %d 项 |" % (cls["params_from_preset"], cls["params_manual"]))
    L.append("")
    if cls["custom_reasons"]:
        L.append("**非标触发项（这些参数不得直接套行业基准）**：")
        for r in cls["custom_reasons"]:
            L.append("- " + r)
        L.append("")
    else:
        L.append("判定为标准市场：多数参数可取基准值，仍需覆盖校准项。")
        L.append("")
    L.append("## 二、必问 Eric 的问题（按卡结论程度排序）")
    L.append("")
    for i, (k, q) in enumerate(qs, 1):
        L.append("### %d. %s" % (i, q["q"]))
        L.append("")
        L.append("- **为什么卡结论**：%s" % q["why"])
        L.append("- **去哪取数**：%s" % q["src"])
        L.append("- **取不到怎么办**：%s" % q["fb"])
        L.append("")
    L.append("## 三、必须先解决的口径冲突")
    L.append("")
    L.append("- 改造房与未改造房分档：存量改造项目的收入不能全量按新房价算，否则收入与 NPV 虚高。")
    L.append("- OTA 挂牌价含双早时，餐饮收入不得再扣早餐成本（避免双重折让）。")
    L.append("- 多源数据打架时，先指定唯一权威源，再建模。")
    L.append("- 各项数据须标 as-of 日期；不同口径的数据时点不得用成文日代替。")
    L.append("")
    L.append("## 四、信息定版状态")
    L.append("")
    L.append("只有红头文件、公章、已签署合同、或 Eric 明确确认，才算已定版。其余一律未定版，"
             "结论须标「本结论基于未定版信息，随对应事项定版而更新」。")
    txt = "\n".join(L)
    if out:
        open(out, "w", encoding="utf-8", newline="\n").write(txt)
        print("补数清单已写: " + out)
    else:
        print(txt)
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile")
    ap.add_argument("--out")
    ap.add_argument("--demo", action="store_true")
    a = ap.parse_args()
    if a.demo or not a.profile:
        demo = dict(name="示例项目", property_situation="租赁改造", property_type="存量改造",
                    city_tier="二线", district="次核心", brand_tier="中端", rooms=168,
                    usage="商务", season="弱季节")
        cls = classify(demo)
        render(demo, cls, questions_for(demo, cls), a.out)
        return
    p = json.load(open(a.profile, encoding="utf-8"))
    cls = classify(p)
    render(p, cls, questions_for(p, cls), a.out)


if __name__ == "__main__":
    main()
