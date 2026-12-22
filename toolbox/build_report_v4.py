#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 行业版报告构建器 v4（研报标准）：
#   以 v2.5 清洗所得为数据底座，嵌入研报级分析层
#   嵌入：第一章（研究方法）｜核心判断层｜第九章（成都微市场）｜第十章（18 区域画像）｜第七章（情景与敏感性）｜第十二章（风险与反证）
#   处理：章节重排重编号 → 清洗器替换同名章 → 引用清单中性化 → 禁用词验收 → 引用完整性校验
import argparse
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)
WS = 'D:/B166ER-openclaw/workspace'
DRAFTS = WS + '/output/2027预测/region_drafts/written'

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

NEW_CHAPTERS = [
 ('一、研究范围、方法与数据纪律', ['ch01_research_method.md', 'ch01_6_class.md']),
 ('七、中国酒店业2027三情景预测', 'ch07_scenarios.md'),
 ('九、成都市及所在微市场', ['ch09_chengdu.md', 'ch09_5_micro.md']),
 ('十、覆盖区域市场分析', ''),
 ('十二、风险、数据缺口与最终结论', 'ch12_risk.md'),
]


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


NEUTRALIZE = {
 '安逸': '某集团', '本集团': '该集团', '锦著': '某品牌', '锦苑': '某品牌',
 '花园宾馆': '某品牌', '美庐': '某品牌', '华美达': '某品牌', '总府': '某品牌',
 '锦著蓉城': '某品牌', '锦著太古里': '某品牌', '华龙': '存量物业', '蒙顶山假日': '某茶旅度假酒店', '星云酒店': '某品牌', '颐悦': '某品牌',
}


def neutralize_cite_rows(text):
    out = []
    n = 0
    for l in text.split(NL):
        s = l.strip()
        if s.startswith('|') and '[cite:' in s:
            hits = [w for w in FORBIDDEN if w in l]
            if hits:
                t = l
                for w in sorted(hits, key=len, reverse=True):
                    if w in NEUTRALIZE:
                        t = t.replace(w, NEUTRALIZE[w])
                    else:
                        t = t.replace(w, '（已脱敏）')
                l = t
                n += 1
        out.append(l)
    return NL.join(out), n


def scrub(text):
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
            for w in sorted(hits, key=len, reverse=True):
                t = t.replace(w, NEUTRALIZE.get(w, '（已脱敏）'))
            out.append(t)
            neutralized += 1
            continue
        if s.startswith('#') or s.startswith('|'):
            t = l
            for w in hits:
                t = t.replace(w, '')
            out.append(re.sub(r'[｜|]{2,}', '', t))
            continue
        dropped.append((hits, l[:70]))
    return NL.join(out), dropped, neutralized


SECTION_REPLACE = {
 '## 13.6 ': 'ch13_6_regions.md',
 '## 15.3 ': 'ch15_3_stages.md',
 '## 9.5 ': 'ch09_5_micro.md',
}


def replace_sections(lines, mapping):
    out = []
    i = 0
    n = 0
    while i < len(lines):
        l = lines[i]
        key = None
        for k in mapping:
            if l.startswith(k):
                key = k
                break
        if key:
            fp = DRAFTS + '/' + mapping[key]
            if os.path.exists(fp):
                j = i + 1
                while j < len(lines) and not (lines[j].startswith('## ') or lines[j].startswith('# ')):
                    j += 1
                body = open(fp, encoding='utf-8').read()
                out.extend(body.rstrip(NL).split(NL))
                i = j
                n += 1
                continue
        out.append(l)
        i += 1
    print('段内替换 ' + str(n) + ' 处')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--src', required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--exec', required=True)
    ap.add_argument('--judgments', required=True)
    a = ap.parse_args()
    t = open(a.src, encoding='utf-8').read()
    chs = chapters_of(t)
    parts = []
    used = []
    for ch in chs:
        ti = title_of(ch)
        body = NL.join(ch)
        rep = None
        for key, fn in NEW_CHAPTERS:
            if ti.startswith(key):
                rep = fn
                break
        if rep is not None:
            if rep == '':
                ch10 = [open(DRAFTS + '/ch10_head.md', encoding='utf-8').read()]
                for n in ['10.%d' % i for i in range(1, 19)]:
                    fp = DRAFTS + '/' + n + '.md'
                    if os.path.exists(fp):
                        b = open(fp, encoding='utf-8').read()
                        b = re.sub(r'^# (10\.\d+ )', r'## \1', b, flags=re.M)
                        ch10.append(b)
                ch10.append(open(DRAFTS + '/ch10_tail.md', encoding='utf-8').read())
                body = NL.join(ch10)
            else:
                if isinstance(rep, list):
                    file_parts = []
                    for fn in rep:
                        b = open(DRAFTS + '/' + fn, encoding='utf-8').read()
                        b = re.sub(r'^# (10\.\d+ )', r'## \1', b, flags=re.M)
                        file_parts.append(b.rstrip(NL))
                    body = NL.join(file_parts) + NL + NL
                else:
                    body = open(DRAFTS + '/' + rep, encoding='utf-8').read()
            used.append(ti[:40])
        parts.append(body)
    out = NL.join(parts)
    # Sources 章移到文末（附录之后）
    ms = re.search(r'^# Sources.*$', out, re.M)
    if ms:
        seg_start = ms.start()
        nxt = out.find(NL + '# ', seg_start + 1)
        if nxt > 0:
            src_seg = out[seg_start:nxt]
            out = out[:seg_start] + out[nxt + 1:]
            out = out.rstrip(NL) + NL + NL + src_seg.strip() + NL
    # 1) 抽出 v2.5 主标题，改写为行业版标题，置于文首
    doc_title = '# 2027年酒店行业全景分析预测（行业版）'
    m = re.search(r'^# 2027年酒店行业全景分析预测与.*$', out, re.M)
    if m:
        out = out[:m.start()] + out[m.end():]
    # 2) 抽出执行摘要
    ex = open(a.exec, encoding='utf-8').read()
    i0 = out.find('# 执行摘要')
    i1 = out.find(NL + '# ', i0 + 1)
    if i0 >= 0 and i1 > i0:
        out = out[:i0] + out[i1 + 1:]
    # 3) 核心判断层
    jg = open(a.judgments, encoding='utf-8').read()
    head = doc_title + NL + NL + ex.strip() + NL + NL + jg.strip() + NL + NL
    # 4) 去掉正文中残留的执行摘要标题行
    out = re.sub(r'^# 执行摘要\s*$', '', out, flags=re.M)
    out = head + out.lstrip(NL)
    out, ncite = neutralize_cite_rows(out)
    out, dropped, nneu = scrub(out)
    print('信源定义行中性化 ' + str(nneu) + ' 条（防引用断链）')
    out = out.replace('# 十、其他酒店所在城市与区域证据卡', '# 十、覆盖区域市场分析')
    out = out.replace('## 9.4 成都微市场格局（行业视角）', '## 9.4 九个微市场的格局（行业视角）')
    # 章节内段落替换（研报级重写的两级章节）
    if SECTION_REPLACE:
        out = NL.join(replace_sections(out.split(NL), SECTION_REPLACE))
    # 个案条款行级清洗：按区域层边界移除单个项目的投资条款
    def _clean_case_terms(txt):
        pats = []
        pats.append((re.compile('兜底[^、）]*?以上[、，]?'), ''))
        pats.append((re.compile('轻改单房[^、）]*?元[、，]?'), ''))
        pats.append((re.compile('大改[0-9]+间单房[^、）]*?以上[、，]?'), ''))
        pats.append((re.compile('（不得单独设运营主体、流水须走国资对公账户、[）]*'), '（不得单独设运营主体、流水须走国资对公账户）'))
        for pa, pb in pats:
            txt = pa.sub(pb, txt)
        return txt
    out = _clean_case_terms(out)
    # 格式修复：空表格行删除；缺前导管道的表头补齐
    fixed = []
    for l in out.split(NL):
        s = l.strip()
        if s in ('||', '| |', '|  |', '|'):
            continue
        fixed.append(l)
    out = NL.join(fixed)
    out = re.sub(r'^(\S[^\n|]*\|\s*\S[^\n|]*)$', r'| \1 |', out, flags=re.M)
    open(a.out, 'w', encoding='utf-8', newline=NL).write(out)
    print('替换章: ' + '、'.join(used))
    print('中性化引用行 ' + str(ncite) + ' ｜ 删除正文行 ' + str(len(dropped)))
    for h, l in dropped[:8]:
        print('   删除: ' + ','.join(h) + ' ｜ ' + l)
    print('输出 ' + a.out + ' (' + str(len(out)) + ' 字符)')
    hits = {}
    for w in FORBIDDEN:
        c = out.count(w)
        if c:
            hits[w] = c
    print('禁用词: ' + (json.dumps(hits, ensure_ascii=False) if hits else '0（通过）'))
    cited = set(int(x.group(1)) for x in re.finditer(r'\[cite:(\d+)\]', out))
    defined = set(int(x.group(1)) for x in re.finditer(r'^\|?\s*\[cite:(\d+)\]', out, re.M))
    print('引用: 用 ' + str(len(cited)) + ' ｜ 定义 ' + str(len(defined)) + ' ｜ 断链 ' + str(len(cited - defined)) + ' ' + str(sorted(cited - defined)[:15]))
    heads = [l for l in out.split(NL) if l.startswith('# ') and not l.startswith('## ')]
    print('顶级章节 ' + str(len(heads)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
