#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 区域月度抽样与回测工具（行业版 2027 全景预测 10.19 的落地）
import argparse
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)
D = 'D:/产业发展部/数智化/区域抽样'
REC = D + '/03_采集记录_v1.0.json'
REPORT_MD = 'D:/产业发展部/项目/2027酒店行业全景分析预测/2027年酒店行业全景分析预测_行业版_v2.2.md'
REPORT_MD_FALLBACK = 'D:/产业发展部/项目/2027酒店行业全景分析预测/2027年酒店行业全景分析预测_行业版_v2.1.md'


def load(p, default=None):
    if os.path.exists(p):
        return json.load(open(p, encoding='utf-8'))
    return default


def save(p, obj):
    json.dump(obj, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def init():
    led = load(D + '/01_抽样台账_v1.0.json')
    if not led:
        print('台账缺失')
        return
    units = set(r['city'] + '/' + r['district'] for r in led['regions'])
    print('台账: ' + str(len(led['regions'])) + ' 样本 / ' + str(len(units)) + ' 区域单元')
    if not os.path.exists(REC):
        save(REC, {'version': '1.0', 'created': '2026-12-22', 'records': []})
        print('采集记录已初始化')


def list_samples():
    led = load(D + '/01_抽样台账_v1.0.json')
    for r in led['regions']:
        tag = r['hotel'] if r['hotel'] else '待选'
        print('   ' + r['sample_id'] + '  ' + r['code'] + '类  ' + r['city'] + '·' + r['district'] + '  ' + r['layer'] + '  〔' + tag + '〕')


def baseline():
    b = load(D + '/02_供给侧基线_v1.0.json')
    for k, v in b['regions'].items():
        print('### ' + k + '（' + v['type'] + ' 类）')
        for s in v.get('supply_now', []):
            print('   在营/现状：' + s)
        for s in v.get('supply_pipeline', []):
            print('   计划/在建：' + s)
        print('   价格带：' + v.get('price_band', ''))
        print('   数据缺口：' + v.get('data_gap', ''))
        print('   来源：' + v.get('source', ''))
        print('')


def record(month, fpath):
    rec = load(REC, {'records': []})
    data = json.load(open(fpath, encoding='utf-8'))
    items = data if isinstance(data, list) else data.get('records', [])
    n = 0
    for it in items:
        it = dict(it)
        it['month'] = month
        it['recorded'] = '2026-12-22'
        if 'occ' not in it and it.get('avail') and it.get('sold'):
            it['occ'] = round(it['sold'] / it['avail'] * 100, 2)
        if 'revpar' not in it and it.get('adr') and it.get('occ'):
            it['revpar'] = round(it['adr'] * it['occ'] / 100, 2)
        rec['records'].append(it)
        n += 1
    save(REC, rec)
    print('录入 ' + str(n) + ' 条 → ' + month)
    warn = []
    for it in rec['records']:
        if it.get('month') == month:
            if not it.get('avail') or not it.get('sold'):
                warn.append(it.get('sample_id', '?') + ' 缺在售/已售')
            if it.get('occ') is not None and (it['occ'] > 100 or it['occ'] < 0):
                warn.append(it.get('sample_id', '?') + ' OCC 越界')
            if it.get('revpar') is not None and it.get('adr') and it.get('occ'):
                calc = round(it['adr'] * it['occ'] / 100, 2)
                if abs(calc - it['revpar']) > 1:
                    warn.append(it.get('sample_id', '?') + ' RevPAR 复算不符')
    if warn:
        print('校验提示：' + '；'.join(warn[:8]))


def parse_report_bands():
    global REPORT_MD
    if not os.path.exists(REPORT_MD):
        REPORT_MD = REPORT_MD_FALLBACK
    if not os.path.exists(REPORT_MD):
        return {}
    t = open(REPORT_MD, encoding='utf-8').read()
    lines = t.split(NL)
    out = {}
    cur = None
    for l in lines:
        s = l.strip()
        m = re.match(r'^## (\d+\.\d+)\s+(.*)$', s)
        if m:
            cur = m.group(2).strip()
            out.setdefault(cur, {})
            continue
        if not cur:
            continue
        if s.startswith('|'):
            cells = [c.strip() for c in s.strip('|').split('|')]
            if len(cells) < 2:
                continue
            nums = re.findall(r'([+-]?\d+(?:\.\d+)?)%', cells[1])
            if len(nums) < 2:
                continue
            key = None
            if s.startswith('| **基准'):
                key = 'base'
            elif s.startswith('| 压力'):
                key = 'stress'
            elif s.startswith('| 进取'):
                key = 'up'
            if key:
                out[cur][key + '_lo'] = float(nums[0])
                out[cur][key + '_hi'] = float(nums[1])
                out[cur][key + '_raw'] = cells[1][:80]
        else:
            # 散文式区间（如第九章城市级基准区间）
            if '基准区间' in s or '基准工作区间' in s:
                nums = re.findall(r'([+-]?\d+(?:\.\d+)?)%', s)
                if len(nums) >= 2 and 'base_lo' not in out.get(cur, {}):
                    out.setdefault(cur, {})
                    out[cur]['base_lo'] = float(nums[0])
                    out[cur]['base_hi'] = float(nums[1])
                    out[cur]['base_raw'] = re.sub(r'\*+', '', s)[:80]
    for k, v in parse_type_table(lines).items():
        out.setdefault(k, {}).update(v)
    for k, v in parse_micro_table(lines).items():
        out.setdefault(k, {}).update(v)
    return out


ALIAS = {}


def parse_type_table(lines):
    """解析第七章 7.6「区域类型 × 三情景」表，得到 A—F 六类市场的区间"""
    out = {}
    in76 = False
    for l in lines:
        s = l.strip()
        if s.startswith('## '):
            in76 = s.startswith('## 7.6')
            continue
        if not in76 or not s.startswith('|'):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if len(cells) < 4:
            continue
        name = cells[0]
        m = re.match(r'^([A-F])\s*([^（(]*)', name)
        if not m:
            continue
        key = m.group(1) + ' ' + m.group(2).strip()
        for label, k in [('stress', 1), ('base', 2), ('up', 3)]:
            nums = re.findall(r'([+-]?\d+(?:\.\d+)?)%', cells[k])
            if len(nums) >= 2:
                out.setdefault(key, {})[label + '_lo'] = float(nums[0])
                out.setdefault(key, {})[label + '_hi'] = float(nums[1])
                out[key][label + '_raw'] = re.sub(r'\*+', '', cells[k])[:60]
    return out


MICRO = {
 '成都市/锦江区': '锦江区',
 '成都市/青羊区': '青羊区',
 '成都市/武侯区': '武侯区',
 '成都市/金牛区': '金牛区',
 '成都市/高新区': '高新区',
 '成都市/双流区': '双流区',
 '成都市/成华区': '成华区',
 '成都市/郫都区唐昌镇': '郫都区唐昌镇',
 '成都市/都江堰市': '都江堰市',
}


def parse_micro_table(lines):
    """解析 9.5 微市场级区间表（8 列：微市场 | 供给 | 需求 | 压力判定 | 压力 | 基准 | 进取 | 置信度）"""
    out = {}
    in95 = False
    for l in lines:
        s = l.strip()
        if s.startswith('## '):
            in95 = s.startswith('## 9.5')
            continue
        if not in95 or not s.startswith('|'):
            continue
        cells = [c.strip() for c in s.strip('|').split('|')]
        if len(cells) < 8:
            continue
        m = re.match(r'^\*\*(.+?)\*\*', cells[0])
        if not m:
            continue
        name = m.group(1).strip()
        for label, idx in [('stress', 4), ('base', 5), ('up', 6)]:
            nums = re.findall(r'([+-]?\d+(?:\.\d+)?)%', cells[idx])
            if len(nums) >= 2:
                out.setdefault(name, {})[label + '_lo'] = float(nums[0])
                out.setdefault(name, {})[label + '_hi'] = float(nums[1])
                out[name][label + '_raw'] = re.sub(r'\*+', '', cells[idx])[:40]
    return out


def match_band(key, bands):
    if key in bands:
        return bands[key]
    mk = MICRO.get(key)
    if mk:
        if mk in bands:
            return bands[mk]
        for bk, bv in bands.items():
            if bk.startswith(mk):
                return bv
        for bk, bv in bands.items():
            if bk.startswith('A '):
                return bv
    if key.startswith('成都市/'):
        for bk, bv in bands.items():
            if bk.startswith('A '):
                return bv
    for bk, bv in bands.items():
        base_k = bk.split('（')[0].split('(')[0].strip()
        if base_k and base_k in key:
            return bv
        if key.split('/')[-1] and key.split('/')[-1] in bk:
            return bv
    city = key.split('/')[0]
    for bk, bv in bands.items():
        if city and city in bk:
            return bv
    return None


def backtest():
    bands = parse_report_bands()
    led = load(D + '/01_抽样台账_v1.0.json')
    rec = load(REC, {'records': []})
    meta = {}
    for r in led['regions']:
        meta[r['sample_id']] = r['city'] + '/' + r['district']
    months = sorted(set(r.get('month', '') for r in rec['records'] if r.get('month')))
    print('行业版 v2.0 区域区间解析: ' + str(len(bands)) + ' 个区域')
    if not months:
        print('尚无采集记录 → 无法回测')
        return
    print('已采集月份: ' + '、'.join(months))
    byreg = {}
    for r in rec['records']:
        key = meta.get(r.get('sample_id'), r.get('region_key', '未标注'))
        byreg.setdefault(key, []).append(r)
    print('')
    print('区域 | 样本 | 实测RevPAR同比 | 报告基准区间 | 判定')
    for key, rows in sorted(byreg.items()):
        rows = [x for x in rows if x.get('revpar')]
        if not rows:
            continue
        cur = [x for x in rows if x['month'] == months[-1]]
        prev = [x for x in rows if len(months) > 1 and x['month'] == months[-2]]
        if not cur:
            continue
        cur_avg = sum(x['revpar'] for x in cur) / len(cur)
        yoy = None
        yoy_s = '待满两期'
        if prev:
            prev_avg = sum(x['revpar'] for x in prev) / len(prev)
            if prev_avg:
                yoy = (cur_avg / prev_avg - 1) * 100
                yoy_s = ('%+.1f%%' % yoy)
        b = match_band(key, bands)
        if b and 'base_lo' in b:
            band = ('%+.0f%% ~ %+.0f%%' % (b['base_lo'], b['base_hi']))
            if yoy is None:
                verdict = '待判定'
            elif yoy < b['base_lo'] - 1 or yoy > b['base_hi'] + 1:
                verdict = '★超出区间→复核区间或数据'
            else:
                verdict = '区间内'
        else:
            band = '未匹配'
            verdict = '—'
        print('   ' + key.ljust(22) + str(len(cur)).rjust(3) + ' | ' + yoy_s.ljust(13) + ' | ' + band.ljust(16) + ' | ' + verdict)

def report():
    b = load(D + '/02_供给侧基线_v1.0.json')
    led = load(D + '/01_抽样台账_v1.0.json')
    rec = load(REC, {'records': []})
    bands = parse_report_bands()
    out = []
    out.append('# 区域数据基线报告 · 首期（2026-12-22）')
    out.append('')
    out.append('> 目的：把行业版 2027 全景预测的区域判断从「方向与机制」升级为「可回测」。')
    out.append('> 首期交付**供给侧基线**（公开可核事实）＋**成交口径采集机制**（次月起填）。')
    out.append('> 纪律：严格区分「在营供给」与「计划/在建」；挂牌价不冒充成交价；事件接待量不等于间夜。')
    out.append('')
    out.append('## 一、覆盖范围')
    out.append('')
    units = set(r['city'] + '/' + r['district'] for r in led['regions'])
    out.append('- 区域单元 **' + str(len(b['regions'])) + '** 个（对应 15 个城市/区域、25 个区县级单元）')
    out.append('- 抽样样本 **' + str(len(led['regions'])) + '** 个（每区域 3—5 个，按档次与区位分层，不按品牌）')
    out.append('- 覆盖城市/区县组合 **' + str(len(units)) + '** 个')
    out.append('- 成交口径采集记录 **' + str(len(rec['records'])) + '** 条')
    out.append('')
    out.append('## 二、供给侧基线（逐区域）')
    out.append('')
    for k, v in b['regions'].items():
        out.append('### ' + k + '　（' + v['type'] + ' 类）')
        out.append('')
        out.append('**在营与现状**')
        for s in v.get('supply_now', []):
            out.append('- ' + s)
        out.append('')
        out.append('**计划与在建（不得计入当期供给）**')
        for s in v.get('supply_pipeline', []):
            out.append('- ' + s)
        out.append('')
        out.append('**价格带**：' + v.get('price_band', ''))
        out.append('')
        out.append('**数据缺口**：' + v.get('data_gap', ''))
        out.append('')
        out.append('**来源**：' + v.get('source', ''))
        out.append('')
        bv = match_band(k, bands)
        br = bv.get('base_raw', '') if bv else ''
        out.append('**行业版 v2.0 基准区间**：' + (br if br else '未匹配'))
        out.append('')
    out.append('## 三、成交口径采集机制（次月起）')
    out.append('')
    out.append('| 项 | 规则 |')
    out.append('|---|---|')
    out.append('| 采集日 | 每月 25 日固定，避免节假日与工作日波动 |')
    out.append('| 字段 | 在售房数、已售房数、ADR、OCC（可复算）、RevPAR（可复算）、渠道结构、异常说明 |')
    out.append('| 主口径 | 成交口径；平台挂牌价仅作校验并标「挂牌口径」 |')
    out.append('| 复算 | OCC 与 RevPAR 由脚本从在售/已售与 ADR 复算，录入值与复算值不一致即报警 |')
    out.append('| 回测 | 每季度与行业版 v2.0 区域基准区间对照，超出 ±1pct 即判定「需复核区间或数据」 |')
    out.append('')
    out.append('## 四、本期结论')
    out.append('')
    out.append('1. **供给侧基线已覆盖全部 ' + str(len(b['regions'])) + ' 个区域单元**，每条都区分「在营」与「计划/在建」—— 这一层是行业公共品，不含任何特定主体信息。')
    out.append('2. **成交口径尚无数据，这是诚实状态而非缺口**：全部区域仍缺连续 12 个月可复核的全市场序列。')
    out.append('3. **回测机制已可运行**（`--backtest`），需至少两期采集记录才产出判定。')
    out.append('4. **首期即暴露三处「分母陷阱」**：青川民宿户数、名山民宿户数、康养床位口径 —— 用错分母会让后续全部判断出错。')
    out.append('')
    open(D + '/月度报告/2026-12.md', 'w', encoding='utf-8', newline=NL).write(NL.join(out))
    print('报告已生成: ' + D + '/月度报告/2026-12.md')


def check_match():
    bands = parse_report_bands()
    led = load(D + '/01_抽样台账_v1.0.json')
    base = load(D + '/02_供给侧基线_v1.0.json')
    print('报告区间条目: ' + str(len(bands)))
    units = sorted(set(r['city'] + '/' + r['district'] for r in led['regions']))
    hit = 0
    print('')
    for u in units:
        bv = match_band(u, bands)
        if bv and 'base_raw' in bv:
            hit += 1
        else:
            print('   未匹配: ' + u)
    print('   台账区域键匹配 ' + str(hit) + '/' + str(len(units)))
    hit2 = 0
    print('')
    for k in base['regions']:
        bv = match_band(k, bands)
        if bv and 'base_raw' in bv:
            hit2 += 1
        else:
            print('   未匹配: ' + k)
    print('   供给侧基线匹配 ' + str(hit2) + '/' + str(len(base['regions'])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--init', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--baseline', action='store_true')
    ap.add_argument('--record', action='store_true')
    ap.add_argument('--month', default='')
    ap.add_argument('--file', default='')
    ap.add_argument('--backtest', action='store_true')
    ap.add_argument('--check-match', action='store_true')
    ap.add_argument('--report', action='store_true')
    a = ap.parse_args()
    os.makedirs(D + '/月度报告', exist_ok=True)
    if a.init:
        init()
    if a.list:
        list_samples()
    if a.baseline:
        baseline()
    if a.record:
        if not a.month or not a.file:
            print('--record 需要 --month YYYY-MM 与 --file <json>')
            return 1
        record(a.month, a.file)
    if a.check_match:
        check_match()
    if a.backtest:
        backtest()
    if a.report:
        report()
    return 0


if __name__ == '__main__':
    sys.exit(main())

