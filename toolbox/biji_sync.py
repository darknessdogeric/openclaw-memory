#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 得到大脑（Get笔记）会议纪要同步工具 —— 2026-12-22 重建
# 原件曾被归档至 toolbox/_archive/，而通道说明书仍承诺此处可用；本次重建并自测。
# 用法：
#   python toolbox/biji_sync.py --file <导出件.md> [--date YYYY-MM-DD] [--title 标题] [--dry-run]
#   python toolbox/biji_sync.py --link <分享链接> [--date ...] [--title ...]
# 治理口径（2026-12-15 知识库治理规则）：原始件正本在「产业发展部/酒店调研及会议纪要/」，知识库侧只放吸收内化稿。

import argparse
import datetime
import os
import re
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KB = os.path.join(WS, 'anyi-ops-kb')
LEDGER = os.path.join(KB, '00_来源台账.md')


def extract(text):
    lines = text.split(NL)
    title = date = nid = ''
    for l in lines[:14]:
        s = l.strip()
        m = re.match(r'^title:\s*(.+?)\s*$', s)
        if m:
            title = m.group(1).strip(chr(34))
        m = re.match(r'^date:\s*(.+?)\s*$', s)
        if m:
            date = m.group(1).strip(chr(34))
        m = re.match(r'^note_id:\s*(\S+)', s)
        if m:
            nid = m.group(1)

    def grab(kw, stops, n):
        out = []
        on = False
        for l in lines:
            s = l.strip()
            if not on and kw in s:
                on = True
                continue
            if on:
                if any(x in s for x in stops):
                    break
                if not s or s.startswith('!['):
                    continue
                if not (s.startswith('-') or s.startswith('*') or s.startswith('**')):
                    if out:
                        break
                    continue
                out.append(s)
                if len(out) >= n:
                    break
        return out

    summ = grab('## 录音总结', ['## 📅', '# 📅', '## 金句', '# ✨', '## 待办', '# 📋'], 40)
    todo = grab('待办事项', ['# 原文', '## 原文'], 40)
    return title, date, nid, summ, todo


def build(title, date, nid, summ, todo, orig_path, mtime):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    L = ['---', 'title: ' + chr(34) + title + '（吸收内化 v1.0）' + chr(34), 'date: ' + date, 'source: 得到大脑']
    if nid:
        L.append('note_id: ' + nid)
    L.append('成文日期: ' + date)
    L.append('文件最后修改时间: ' + mtime)
    L.append('数据截止时点: ' + date + '（会议当日口径，见正文）')
    L.append('入库时间: ' + now)
    L.append('原文正本路径: ' + orig_path)
    L.append('吸收内化版本: v1.0')
    L.append('---')
    L.append('')
    L.append('# ' + title + ' · 吸收内化 v1.0')
    L.append('')
    L.append('> 会议讨论记录，属「内部既有判断」：**不得作为「已确定」引用**。以下为原文摘录，未改写。')
    L.append('')
    L.append('## 一、录音总结（原文摘录）')
    L.append('')
    L += summ or ['- （无结构化总结段）']
    L.append('')
    L.append('## 二、待办事项（原文摘录）')
    L.append('')
    L += todo or ['- （无结构化待办段）']
    L.append('')
    L.append('## 三、引用纪律')
    L.append('')
    L.append('- 引用须带四要素（成文日期／文件最后修改时间／数据截止时点／入库时间）并标注「内部既有判断／未定版」')
    return NL.join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--file')
    ap.add_argument('--link')
    ap.add_argument('--date')
    ap.add_argument('--title')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if not a.file and not a.link:
        ap.print_help()
        return 1
    if a.link:
        mid = re.sub(r'.*/note/([0-9]+).*', lambda m: m.group(1), a.link)
        try:
            req = urllib.request.Request('https://www.biji.com/note/share_note/' + mid, headers={'User-Agent': 'Mozilla/5.0'})
            html = urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')
        except Exception as ex:
            print('[biji_sync] 分享链接抓取失败: ' + str(ex)[:120], file=sys.stderr)
            print('[biji_sync] 备选：得到大脑导出 md 放到 产业发展部/酒店调研及会议纪要/ 后用 --file 通道', file=sys.stderr)
            return 3
        print('[biji_sync] 抓到页面 ' + str(len(html)) + ' 字节；正文提取需人工确认，暂不自动入库', file=sys.stderr)
        return 4
    sp = a.file
    if not os.path.exists(sp):
        print('[biji_sync] 文件不存在: ' + sp, file=sys.stderr)
        return 2
    raw = open(sp, encoding='utf-8', errors='replace').read()
    title, date, nid, summ, todo = extract(raw)
    if a.title:
        title = a.title
    if a.date:
        date = a.date
    if not title:
        title = os.path.basename(sp).replace('.md', '')
    if not date:
        m = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', os.path.basename(sp))
        date = (m.group(1) + '-' + m.group(2).zfill(2) + '-' + m.group(3).zfill(2)) if m else datetime.date.today().isoformat()
    mtime = datetime.datetime.fromtimestamp(os.path.getmtime(sp)).strftime('%Y-%m-%d %H:%M:%S')
    outdir = os.path.join(KB, '02_项目', '安逸集团', '会议纪要_' + date[:7])
    stem = re.sub(r'-?\d{4}年\d{1,2}月\d{1,2}日.*$', '', title).strip('-来自【得到大脑】')
    dst = os.path.join(outdir, stem + '_吸收内化_v1.0.md')
    body = build(title, date, nid, summ, todo, sp.replace(chr(92), '/'), mtime)
    print('[biji_sync] 标题: ' + title)
    print('[biji_sync] 会议日期 ' + date + ' ｜ 总结 ' + str(len(summ)) + ' 条 ｜ 待办 ' + str(len(todo)) + ' 条 ｜ 原文 ' + str(len(raw)) + ' 字符')
    if a.dry_run:
        print('[biji_sync] --dry-run 未落盘，目标: ' + dst)
        return 0
    os.makedirs(outdir, exist_ok=True)
    open(dst, 'w', encoding='utf-8', newline=NL).write(body)
    row = '| ' + os.path.basename(sp) + ' | 会议纪要（来自【得到大脑】） | 会议日期 ' + date + ' ｜ 入库 ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M') + ' ｜ 数据截止见正文 | 原文正本：' + sp.replace(chr(92), '/') + ' ｜ 吸收内化稿：' + dst.replace(WS + '/anyi-ops-kb/', '') + ' |'
    if os.path.exists(LEDGER):
        with open(LEDGER, 'a', encoding='utf-8', newline=NL) as f:
            f.write('  - ' + row + NL)
    print('[biji_sync] 已落库: ' + dst)
    print('[biji_sync] 已回写来源台账')
    return 0


if __name__ == '__main__':
    sys.exit(main())
