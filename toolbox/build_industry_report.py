#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 行业版报告构建器 v3：把集团主体版预测报告转换为纯行业版（架构保留，主体内容清除）
# 处理链：章级筛选 → 段级删除 → 章节重排与重编号 → 区域卡标题修正 → 表列删除 → 引用清单中性化 → 正文行清洗 → 禁用词验收
import argparse
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)

FORBIDDEN = [

             '安逸',
             '本集团',
             '产业发展部',
             '市发展',
             '锦江饭店管理',
             '锦著',
             '总府皇冠',
             '总府酒店',
             '锦苑',
             '花园宾馆',
             '浣花溪',
             '悦榕庄',
             '索菲斯',
             '瑞熙',
             '瑞城',
             '安悦',
             '盛安',
             '临空锦江',
             '临空酒店',
             '唐家河锦江',
             '唐家河酒店',
             '竹湖锦江',
             '竹湖酒店',
             '嘉州宾馆',
             '锦江嘉州宾馆',
             '云栖酒店',
             '云栖锦江',
             '战旗酒店',
             '天府战旗',
             '国堰宾馆',
             '国堰酒店',
             '美舍',
             '星光酒店',
             '安泰印山',
             '金牛宾馆',
             '铂韵',
             '幺九',
             '美庐',
             '大邑酒店',
             '大邑锦江',
             '古尔沟华美达',
             '大景',
             '南江锦江',
             '威远锦江',
             '开江锦华',
             '安岳锦江',
             '南溪锦江',
             '峨边锦江',
             '北湖宾馆',
             '盛安酒店',
             '华美达',
             '锦著蓉城',
             '锦著太古里',
             '华龙',
             '蒙顶山假日',
             ]

WS_RULES_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), '_project_to_region.json')
PROJECT_TO_REGION = json.load(open(WS_RULES_PATH, encoding='utf-8'))

DELETE_CHAPTER_KEYS = ['十五、全量底册', '十七、2027季度路线图', '附录A｜106项摸排底册', '十一、', '十二、', '十三、', '十四、', '二十一、']
DELETE_SECTION_PATTERNS = [r'^##\s*9\.4\b', r'^##\s*8\.4\b', r'^##\s*16\.1\b', r'^##\s*16\.2\b', r'^##\s*16\.3\b',
                            r'^##\s*11\.', r'^##\s*12\.', r'^##\s*13\.', r'^##\s*14\.', r'^##\s*15\.', r'^##\s*17\.1\b', r'^##\s*17\.2\b']

CHAPTER_ORDER = [
 ('一、', 1), ('二、', 2), ('三、', 3), ('四、', 4), ('五、', 5), ('六、', 6), ('七、', 7), ('八、', 8), ('九、', 9), ('十、', 10),
 ('十六、组织、数字化、供应链、ESG与合规专项', 11), ('十八、风险、数据缺口与最终结论', 12),
 ('十八、分级分类分析', 13), ('十九、开发与建设', 14), ('二十、酒店全生命周期', 15), ('二十二、政策环境', 16),
]
NEW_TITLES = {
 '十六、组织、数字化、供应链、ESG与合规专项': '十一、能源、ESG与合规（行业能力）',
 '十八、风险、数据缺口与最终结论': '十二、风险、数据缺口与最终结论',
 '十八、分级分类分析': '十三、分级分类分析：四维分类框架与2027分化',
 '十九、开发与建设': '十四、开发与建设：投建筹开与2027新供给',
 '二十、酒店全生命周期': '十五、酒店全生命周期：七阶段框架与阶段门槛',
 '二十二、政策环境': '十六、政策环境与2027政策窗口',
}
SECTION_RENUMBER = {
 '十六、组织、数字化、供应链、ESG与合规专项': [('16.4', '11.1'), ('16.5', '11.2')],
 '十八、风险、数据缺口与最终结论': [('18.1', '12.1'), ('18.2', '12.2'), ('18.3', '12.3'), ('18.4', '12.4')],
 '十八、分级分类分析': [('18.', '13.')],
 '十九、开发与建设': [('19.', '14.')],
 '二十、酒店全生命周期': [('20.', '15.')],
 '二十二、政策环境': [('22.', '16.')],
}


def chapters_of(text):
    lines = text.split(NL)
    out = []
    cur = []
    for l in lines:
        if l.startswith('# ') and not l.startswith('## '):
            if cur:
                out.append(cur)
            cur = [l]
        else:
            cur.append(l)
    if cur:
        out.append(cur)
    return out


def title_of(ch):
    for l in ch:
        if l.strip():
            return l.strip('# ').strip()
    return ''


def strip_sections(text):
    lines = text.split(NL)
    out = []
    skipping = False
    removed = 0
    for l in lines:
        if l.startswith('## '):
            skipping = any(re.match(p, l.strip()) for p in DELETE_SECTION_PATTERNS)
            if skipping:
                removed += 1
                continue
        if skipping:
            continue
        out.append(l)
    return NL.join(out), removed


def renumber_sections(text, chap_key):
    m = SECTION_RENUMBER.get(chap_key)
    if not m:
        return text
    lines = text.split(NL)
    for i, l in enumerate(lines):
        if l.startswith('## '):
            for a, b in m:
                if a in l[:12]:
                    lines[i] = l.replace(a, b, 1)
                    break
    return NL.join(lines)


def fix_region_titles(text):
    out = []
    n = 0
    for l in text.split(NL):
        s = l.strip()
        m = re.match(r'^##\s*10\.(\d+)\s*(.+?)｜(.+)$', s)
        if m:
            l = '## 10.' + m.group(1) + ' ' + m.group(2).strip()
            n += 1
        out.append(l)
    return NL.join(out), n


def drop_group_columns(text):
    lines = text.split(NL)
    out = []
    i = 0
    dropped = 0
    while i < len(lines):
        s = lines[i].strip()
        nxt = lines[i+1].strip() if i + 1 < len(lines) else ''
        if s.startswith('|') and nxt.startswith('|') and re.match(r'^[\s\|:\-]+$', nxt):
            block = []
            j = i
            while j < len(lines) and lines[j].strip().startswith('|'):
                block.append(lines[j])
                j += 1
            header = [c.strip() for c in block[0].strip().strip('|').split('|')]
            drop = set()
            for k, h in enumerate(header):
                if any(w in h for w in ['安逸', '本集团', '产业发展部', '市发展']):
                    drop.add(k)
            if drop:
                dropped += 1
                for row in block:
                    cells = [c.strip() for c in row.strip().strip('|').split('|')]
                    kept = [c for k, c in enumerate(cells) if k not in drop]
                    out.append('| ' + ' | '.join(kept) + ' |')
            else:
                out.extend(block)
            i = j
            continue
        out.append(lines[i])
        i += 1
    return NL.join(out), dropped


def neutralize_cite_rows(text):
    out = []
    n = 0
    for l in text.split(NL):
        s = l.strip()
        if s.startswith('|') and '[cite:' in s:
            hits = [w for w in FORBIDDEN if w in l]
            if hits:
                m = re.search(r'\[cite:(\d+)\]', s)
                if m:
                    l = '| [cite:' + m.group(1) + '] | 来源条目（行业版未采用） | — | — | — |'
                    n += 1
        out.append(l)
    return NL.join(out), n


def scrub_lines(text):
    out = []
    dropped = []
    neutralized = 0
    for l in text.split(NL):
        s = l.strip()
        hits = [w for w in FORBIDDEN if w in l]
        if not hits:
            out.append(l)
            continue
        # 信源定义行（以 [cite:N] 开头）必须中性化而非删除：删除会造成引用断链
        if s.startswith('[cite:'):
            t = l
            for w in hits:
                t = t.replace(w, '（已脱敏）')
            out.append(t)
            neutralized += 1
            continue
        if s.startswith('#'):
            t = l
            for w in hits:
                t = t.replace(w, '')
            out.append(re.sub(r'[｜|]{2,}', '', t))
            continue
        if s.startswith('|'):
            t = l
            for w in hits:
                t = t.replace(w, '')
            out.append(t)
            continue
        dropped.append((hits, l[:70]))
    return NL.join(out), dropped, neutralized


def apply_project_to_region(text):
    hits = []
    cfg = PROJECT_TO_REGION
    for old, new in cfg.get('literal', []):
        if old in text:
            text = text.replace(old, new)
            hits.append(old[:34])
    for pat, rep in cfg.get('regex', []):
        try:
            n = len(re.findall(pat, text))
        except Exception:
            continue
        if n:
            text = re.sub(pat, rep, text)
            hits.append('[regex] ' + pat[:22] + ' x' + str(n))
    for old, new in cfg.get('simple_replace', []):
        if old in text:
            text = text.replace(old, new)
            hits.append(old[:34])
    return text, hits

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--in', dest='src', required=True)
    ap.add_argument('--out', dest='dst', required=True)
    ap.add_argument('--exec', dest='execf', default='')
    a = ap.parse_args()
    t = open(a.src, encoding='utf-8').read()
    chs = chapters_of(t)
    bykey = {}
    other = []
    for ch in chs:
        ti = title_of(ch)
        body = NL.join(ch)
        if any(ti.startswith(k) for k in DELETE_CHAPTER_KEYS):
            continue
        key = None
        for k, n in CHAPTER_ORDER:
            if ti.startswith(k):
                key = k
                break
        if key:
            body, rm = strip_sections(body)
            body = renumber_sections(body, key)
            nt = NEW_TITLES.get(key)
            if nt:
                body = re.sub(r'^#\s+.*$', lambda mm: '# ' + nt, body, count=1, flags=re.M)
            bykey.setdefault(key, body)
        else:
            other.append((ti, body))
    parts = []
    for k, n in CHAPTER_ORDER:
        if k in bykey:
            parts.append(bykey[k])
    for ti, body in other:
        parts.append(body)
    out = NL.join(parts)
    out, p2r = apply_project_to_region(out)
    print('项目级→区域级改写 ' + str(len(p2r)) + ' 处')
    out, nfix = fix_region_titles(out)
    out, ncol = drop_group_columns(out)
    out, ncite = neutralize_cite_rows(out)
    out, dropped, nneu = scrub_lines(out)
    print('信源定义行中性化 ' + str(nneu) + ' 条（防引用断链）')
    out = out.replace('# 十、其他酒店所在城市与区域证据卡', '# 十、覆盖区域市场分析（区域证据卡）')
    out = out.replace('本章按知识库台账覆盖范围', '本章按知识库台账覆盖范围')
    out = out.replace('区域游客、项目接待量、机场和铁路客流均不等于酒店间夜；所有2027判断为基准研判，门店实绩仍以经营平台为准。',
                      '**区域游客、项目接待量、机场和铁路客流均不等于酒店间夜**；所有2027判断为区域层面的基准研判。')
    if a.execf and os.path.exists(a.execf):
        ex = open(a.execf, encoding='utf-8').read()
        i0 = out.find('# 执行摘要')
        i1 = out.find(NL + '# ', i0 + 1)
        if i0 >= 0 and i1 > i0:
            out = out[:i0] + ex.strip() + out[i1:]
    open(a.dst, 'w', encoding='utf-8', newline=NL).write(out)
    print('章节保留 ' + str(len([k for k, n in CHAPTER_ORDER if k in bykey])) + ' ｜ 删列表格 ' + str(ncol) + ' 张 ｜ 中性化引用行 ' + str(ncite) + ' ｜ 区域卡标题 ' + str(nfix) + ' ｜ 删除正文行 ' + str(len(dropped)))
    for h, l in dropped[:10]:
        print('   删除: ' + ','.join(h) + ' ｜ ' + l)
    print('输出 ' + a.dst + ' (' + str(len(out)) + ' 字符)')
    hits = {}
    for w in FORBIDDEN:
        c = out.count(w)
        if c:
            hits[w] = c
    print('禁用词: ' + (json.dumps(hits, ensure_ascii=False) if hits else '0（通过）'))
    return 0


def body_title_for(key):
    return ''


if __name__ == '__main__':
    sys.exit(main())
