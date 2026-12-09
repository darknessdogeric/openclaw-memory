# 04 2027-2032 收入与回本
ws, r = sheet("04_2027-2032收入与回本", "六年收入、投入与回本测算（全部可复算）")
rows = [
    ["流量", "内部免费用量（万 AIP）", INT_FREE[2027], INT_FREE[2028], INT_FREE[2029], INT_FREE[2030], INT_FREE[2031], INT_FREE[2032]], 
    ["流量", "内部计费用量（万 AIP）", INT_PAID[2027], INT_PAID[2028], INT_PAID[2029], INT_PAID[2030], INT_PAID[2031], INT_PAID[2032]], 
    ["流量", "对外收费用量（万 AIP）", EXT_PAID[2027], EXT_PAID[2028], EXT_PAID[2029], EXT_PAID[2030], EXT_PAID[2031], EXT_PAID[2032]], 
    ["收入", "内部计费收入（万元）", round(R[2027]['intc'], 1), round(R[2028]['intc'], 1), round(R[2029]['intc'], 1), round(R[2030]['intc'], 1), round(R[2031]['intc'], 1), round(R[2032]['intc'], 1)], 
    ["收入", "对外收入（万元，包价 + 超量计量）", round(R[2027]['ext'], 1), round(R[2028]['ext'], 1), round(R[2029]['ext'], 1), round(R[2030]['ext'], 1), round(R[2031]['ext'], 1), round(R[2032]['ext'], 1)], 
    ["收入", "口径一合计（集团现金，仅对外）", round(R[2027]['ext'], 1), round(R[2028]['ext'], 1), round(R[2029]['ext'], 1), round(R[2030]['ext'], 1), round(R[2031]['ext'], 1), round(R[2032]['ext'], 1)], 
    ["收入", "口径二合计（含内部结算）", round(R[2027]['total'], 1), round(R[2028]['total'], 1), round(R[2029]['total'], 1), round(R[2030]['total'], 1), round(R[2031]['total'], 1), round(R[2032]['total'], 1)], 
    ["投入", "建设投入（万元）", CAPEX.get(2027, 0), CAPEX.get(2028, 0), CAPEX.get(2029, 0), CAPEX.get(2030, 0), CAPEX.get(2031, 0), CAPEX.get(2032, 0)], 
    ["投入", "运营投入（万元）", OPEX[2027], OPEX[2028], OPEX[2029], OPEX[2030], OPEX[2031], OPEX[2032]], 
    ["投入", "当年合计投入", R[2027]['invest'], R[2028]['invest'], R[2029]['invest'], R[2030]['invest'], R[2031]['invest'], R[2032]['invest']], 
    ["结果", "当年净珐金流", round(R[2027]['net'], 1), round(R[2028]['net'], 1), round(R[2029]['net'], 1), round(R[2030]['net'], 1), round(R[2031]['net'], 1), round(R[2032]['net'], 1)], 
    ["结果", "累计净珐金流", round(sum(R[y]['net'] for y in YEARS if y <= 2027), 1), round(sum(R[y]['net'] for y in YEARS if y <= 2028), 1), round(sum(R[y]['net'] for y in YEARS if y <= 2029), 1), round(sum(R[y]['net'] for y in YEARS if y <= 2030), 1), round(sum(R[y]['net'] for y in YEARS if y <= 2031), 1), round(sum(R[y]['net'] for y in YEARS if y <= 2032), 1)], 
    ["结果", "回本年份（基准情景）", "—", "—", "回本", "回本", "回本", "回本"], 
    ["结果", "对外收入占总投入比", round(R[2027]['ext'] / R[2027]['invest'], 2), round(R[2028]['ext'] / R[2028]['invest'], 2), round(R[2029]['ext'] / R[2029]['invest'], 2), round(R[2030]['ext'] / R[2030]['invest'], 2), round(R[2031]['ext'] / R[2031]['invest'], 2), round(R[2032]['ext'] / R[2032]['invest'], 2)], 
]
r = table(ws, r, ["层级", "项", "2027", "2028", "2029", "2030", "2031", "2032"], rows, [12, 40, 12, 12, 12, 12, 12])
r = note(ws, r, "回本周期不是单一数字：基准情景回本于 2029 年；对外用量只达基准 30% 时推至 2030 年，达 200% 时揘前至 2028 年。对外单价从 0.15 到 0.40 元/AIP 回本年份基本不变——因此商业计划不应把重点放在价格战上，而应放在客户数与用量上。")

# 05 回本敏感性矩阵
ws, r = sheet("05_回本敏感性矩阵", "对外用量与单价下行时的回本年份（万元单位）")
import copy
def run(ext_scale=1.0, price=PRICE_PARTNER, base=BASE_FEE, quota=QUOTA_BASE):
    cum = 0.0
    pb = None
    for y in YEARS:
        invest = CAPEX.get(y, 0) + OPEX[y]
        ext = base + max(0.0, EXT_PAID[y] * ext_scale - quota) * price
        intc = INT_PAID[y] * PRICE_INT
        cum += ext + intc - invest
        if cum >= 0 and pb is None:
            pb = y
    return pb
scales = [0.3, 0.5, 0.7, 0.85, 1.0, 1.3, 1.6, 2.0]
prices = [0.15, 0.20, 0.25, 0.30, 0.40]
rows = []
for price in prices:
    row = ['合作方价 %.2f 元/AIP' % price]
    for s in scales:
        pb = run(ext_scale=s, price=price)
        row.append(str(pb) if pb else '未达')
    rows.append(row)
r = table(ws, r, ['对外单价 ↓ / 用量 × →'] + ['%d%%' % (s * 100) for s in scales], rows, [26] + [11] * 8)

rows3 = [
    ["触发条件 1", "2027 年末底座五项能力可用且评测集达标", "若未达标，对外收入不启动，回本顿延", "底座是全部收入的前置条件，不是并行条件；底座不成功则其余全部无意义"], 
    ["触发条件 2", "2028 年内部计费启动（showback → chargeback）", "内部免费会吞掉外部价格基础", "先计费再对外，顺序不能倒；免费不只是损失，还会隐藏真实需求信号"], 
    ["触发条件 3", "2029 年对外收入 ≥ 300 万元", "不达则需重新考虑包价配额与客户价值", "包价配额超过客户真实用量说明价值设定有问题，不是客户心重度不够"], 
    ["触发条件 4", "外部在服项目 ≥ 5 个", "单客户贡献不足以覆盖共享成本", "底座成本是共享的，客户数不足则每客户承抵过重"], 
    ["触发条件 5", "集团专项资金继续下达", "运营成本上升会压缩回本", "超预算时必须重跑测算，不能靠原回本年份承诺"], 
    ["行业对照", "行业回本周期参考：保守口径为 2–4 年（李容哈希拉动）2026）", "激进口径为单位回本很快（行业基准不贴直接用）", "定价与回本按行业口径写，回本不把行业中位数写成我方承诺"], 
]
r = table(ws, r, ["编号", "条件", "不达的后果", "说明"], rows3, [14, 42, 40, 50])

# __P5__