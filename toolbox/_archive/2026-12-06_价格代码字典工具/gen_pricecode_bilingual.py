# -*- coding: utf-8 -*-
"""Bilingual (CN/EN) name generator for An-ei hotel price-code dictionary.
Reusable capability. Usage:
  python gen_pricecode_bilingual.py <codes.json> <terms.json> <out.json>
codes.json: list of [sheet, code, desc, brief, row]
terms.json: {market_code: [cn_name, en_name]}
"""
import sys, json, re

CHMAP = {'R':'RAC','A':'TPA','B':'WEB','O':'COO','L':'SEL','C':'SOC','G':'CTG','I':'CTI','S':'RES'}
LV    = {'V':('银星','Silver'), 'G':('金星','Gold'), 'P':('铂星','Platinum'), 'S':('五星','Five-star')}
MEAL  = {'1B':('（含单早）',' (Single Breakfast)'),
         '2B':('（含双早）',' (Double Breakfast)'),
         'NB':('（含单或双或多人早餐）',' (Multiple Breakfasts)')}
PROMO = {'D':('提前预订促销','Advance Purchase Promotion'),
         'L':('连住促销','Length-of-Stay Promotion'),
         'A':('预付促销','Advance Payment Promotion'),
         'P':('打包产品','Package')}
MEALSUF = ('1B','2B','NB')
SPECIAL = {'HOUSE':('内用房','House Use'),
           'COMP':('免费房','Complimentary'),
           'VCHR':('公司使用兑换的免费房券','Company Redeemable Voucher')}
# 基准码（本身即'最优基准价'，不再叠加'最优卖价'）
BASECODE = {'BAR'}


class Gen:
    def __init__(self, terms):
        self.terms = terms

    def cn_base(self, sh):
        t = self.terms.get(sh)
        return t[0] if t else sh

    def en_base(self, sh):
        t = self.terms.get(sh)
        return t[1] if t else sh

    def corp_cn(self, num, lra):
        if num == '1': return 'A类协议价单早'
        if num == '2': return 'A类协议价双早'
        if num == '3': return 'B类协议价单早'
        if num == '4': return 'B类协议价双早'
        if lra: return 'LRA公司协议价 %s' % num
        return 'NLA公司协议价 %s' % num

    def gen(self, code, sheet, desc):
        # 显式映射：餐型后缀与渠道字母存在歧义的少数代码
        SPECIAL2 = {
            'HRPBV2B': ('银星官网会员最优公众价（含双早）', 'Silver Member Best Public Rate (Double Breakfast)'),
            'HRPBVNB': ('银星官网会员最优公众价（含单或双或多人早餐）', 'Silver Member Best Public Rate (Multiple Breakfasts)'),
        }
        if code in SPECIAL2:
            return SPECIAL2[code]
        d = (desc or '').strip()
        if code.startswith('HPR'):
            rest = code[3:]
            meal = ''
            if rest.endswith('NB'):
                meal = 'NB'
                rest = rest[:-2]
            elif rest.endswith('1B') or rest.endswith('2B'):
                meal = rest[-2:]
                rest = rest[:-2]
            if len(rest) == 1 and rest in LV:
                lvl = rest; chsh = sheet
            elif len(rest) == 2 and rest[0] in CHMAP and rest[1] in LV:
                lvl = rest[1]; chsh = CHMAP[rest[0]]
            else:
                return None, None
            lvcn, lven = LV[lvl]
            mcn, men = MEAL.get(meal, ('', ''))
            chcn = self.cn_base(chsh)
            if '会员' in chcn:
                cn = '%s%s最优公众价%s' % (lvcn, chcn, mcn)
            else:
                cn = '%s%s会员最优公众价%s' % (lvcn, chcn, mcn)
            return (cn,
                    '%s Member Best Public Rate%s' % (lven, men))
        if code in SPECIAL:
            return SPECIAL[code]
        if code.startswith('CWSR'):
            m2 = re.match(r'^CWSR(1B|2B|NB)$', code)
            if m2:
                mcn, men = MEAL[m2.group(1)]
                return ('集团用批发商价格' + mcn, 'Group Wholesale Rate' + men)
        m = re.match(r'^(WEM)(P?)(1B|2B|NB)$', code)
        if m and d:
            mcn, men = MEAL[m.group(3)]
            return (d, '%s %s%s' % (m.group(1), m.group(2), men))
        m = re.match(r'^(C?)PRO(\d+)$', code)
        if m:
            num = m.group(2)
            if m.group(1) == 'C':
                return ('季节性定向大促产品（集团统一大促产品专用code）%s' % num,
                        'Targeted Seasonal Promotion Product (Group Code) %s' % num)
            return ('季节定向大促产品（酒店统一大促产品专用code）%s' % num,
                    'Targeted Seasonal Promotion Product (Hotel Code) %s' % num)
        m = re.match(r'^(C?)(?:ORL|LRA)(\d+)$', code)
        if m:
            pre, num = m.group(1), m.group(2)
            cn = self.corp_cn(num, True)
            if pre == 'C':
                return ('集团用' + cn, 'Group Corporate Rate (LRA) %s' % num)
            return (cn, 'Corporate Rate (LRA) %s' % num)
        m = re.match(r'^(C?)NLA(\d+)$', code)
        if m:
            pre, num = m.group(1), m.group(2)
            cn = self.corp_cn(num, False)
            if pre == 'C':
                return ('集团用' + cn, 'Group Corporate Rate (NLA) %s' % num)
            return (cn, 'Corporate Rate (NLA) %s' % num)
        m = re.match(r'^(.*?)([DLAP])(\d+)$', code)
        if m:
            ch, pk, num = m.group(1), m.group(2), m.group(3)
            grp = None
            if ch in self.terms:
                grp = 'hotel'
            elif code.startswith('C'):
                m2 = re.match(r'^(.*?)([DLAP])(\d+)$', code[1:])
                if m2 and m2.group(1) in self.terms:
                    ch = m2.group(1); pk = m2.group(2); num = m2.group(3); grp = 'group'
            if grp is None:
                return None, None
            pcn, pen = PROMO[pk]
            pcn2 = pcn[:-2] if pcn.endswith('产品') else pcn
            if grp == 'group':
                return ('%s%s（集团专用）%s%s' % (self.cn_base(ch), pcn2, '产品', num),
                        '%s %s (Group Code) Product %s' % (self.en_base(ch), pen, num))
            return ('%s%s产品%s' % (self.cn_base(ch), pcn2, num),
                    '%s %s Product %s' % (self.en_base(ch), pen, num))
        m = re.match(r'^([A-Z]{2,4})(1B|2B|NB)$', code)
        if m:
            ch, meal = m.group(1), m.group(2)
            if ch not in self.terms:
                return None, None
            mcn, men = MEAL[meal]
            if ch in BASECODE:
                return ('%s%s' % (self.cn_base(ch), mcn),
                        '%s%s' % (self.en_base(ch), men))
            return ('%s最优卖价%s' % (self.cn_base(ch), mcn),
                    '%s Best Rate%s' % (self.en_base(ch), men))
        m = re.match(r'^([A-Z]{2,4})$', code)
        if m:
            ch = m.group(1)
            if ch not in self.terms:
                return None, None
            if ch in BASECODE:
                cn1 = '%s（不含早）' % self.cn_base(ch)
                en1 = '%s (Room Only)' % self.en_base(ch)
                return (cn1, en1)
            return ('%s最优卖价（不含早）' % self.cn_base(ch),
                    '%s Best Rate (Room Only)' % self.en_base(ch))
        m = re.match(r'^(C?)([A-Z]+?)(\d+)$', code)
        if m:
            pre, fam, num = m.group(1), m.group(2), m.group(3)
            if fam not in self.terms:
                return None, None
            base_cn = d
            if base_cn:
                b = re.sub(r'\s*\d+\s*$', '', base_cn).strip()
                base_cn = b if b else base_cn
            if not base_cn:
                base_cn = '%s专用价%s' % (fam, num)
            if pre == 'C':
                if base_cn.startswith('集团用'):
                    return (base_cn, 'Group %s %s' % (self.en_base(fam), num))
                return ('集团用' + base_cn, 'Group %s %s' % (self.en_base(fam), num))
            return (base_cn, '%s %s' % (self.en_base(fam), num))
        return None, None


def main():
    rows = json.load(open(sys.argv[1], encoding='utf-8'))
    terms = json.load(open(sys.argv[2], encoding='utf-8'))
    g = Gen(terms)
    unres = []
    res = {}
    for row in rows:
        s = row[0]; code = row[1]; desc = row[2]
        cn, en = g.gen(code, s, desc)
        if cn is None:
            unres.append((s, code, desc))
        else:
            res.setdefault(code, (cn, en))
    total = len(set(r[1] for r in rows))
    print('resolved %d / %d distinct codes; unresolved rows %d' % (len(res), total, len(unres)))
    for s, c, d in unres[:20]:
        print('   %-6s %-10s %s' % (s, c, (d or '')[:44]))
    json.dump(res, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return 0


if __name__ == '__main__':
    sys.exit(main())