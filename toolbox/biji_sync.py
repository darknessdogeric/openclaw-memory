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


SHARE_PAGE_HEADERS = [
    ('summ', ['录音总结', '智能总结', '内容总结', '摘要']),
    ('todo', ['待办事项', '待办', '行动项']),
    ('quote', ['金句', '精彩观点', '要点回顾']),
    ('full', ['文稿', '原文', '全文', '逐字稿']),
]


def fetch_share_text(url, wait_ms=5000):
    """抓得到大脑分享页正文（无头浏览器渲染；页面标题/日期可能来自 og 与页面文本）。"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={'width': 1280, 'height': 1024},
                                  locale='zh-CN',
                                  user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        page = ctx.new_page()
        page.goto(url, wait_until='networkidle', timeout=45000)
        page.wait_for_timeout(wait_ms)
        text = page.evaluate('() => document.body.innerText')
        title = page.evaluate('() => document.title') or ''
        try:
            og = page.evaluate('() => (document.querySelector(\'meta[property="og:title"]\')||{}).content || \'\'')
        except Exception:
            og = ''
        browser.close()
    return text, title, og


def parse_share(text, page_title, url):
    """从分享页正文切出标题/日期/各段内容。返回 (title, date, note_id, {段名: [行]})。"""
    lines = [l.strip() for l in text.split(NL)]
    lines = [l for l in lines if l]
    nid = ''
    m = re.search(r'/note/([A-Za-z0-9_\-]+)', url)
    if m:
        nid = m.group(1)
    title = ''
    for cand in (page_title,):
        if cand and cand.strip() and cand.strip() not in ('Get笔记', '得到大脑', 'Get'):
            title = cand.strip()
            break
    if not title:
        for l in lines:
            if len(l) > 4 and l not in ('智能总结', '文稿', '待办事项', '金句', '保存笔记') and 'Get达人分享' not in l:
                title = l
                break
    title = re.sub(r'\s*[-–|]\s*(Get笔记|得到大脑)\s*$', '', title).strip()
    date = ''
    md = re.search(r'(20\d{2})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日', text)
    if md:
        date = md.group(1) + '-' + md.group(2).zfill(2) + '-' + md.group(3).zfill(2)
    else:
        md2 = re.search(r'(20\d{2})-(\d{1,2})-(\d{1,2})', text)
        if md2:
            date = md2.group(1) + '-' + md2.group(2).zfill(2) + '-' + md2.group(3).zfill(2)
    # 按标题切段
    segs = {'summ': [], 'todo': [], 'quote': [], 'full': []}
    cur = None
    stop = {'保存笔记', '来自分享的对话', 'Get达人分享给你一条智能笔记'}
    for l in lines:
        if l in stop:
            continue
        matched = None
        for key, names in SHARE_PAGE_HEADERS:
            if l in names or (len(l) <= 12 and any(l.startswith(n) for n in names)):
                matched = key
                break
        if matched:
            cur = matched
            continue
        if cur:
            segs[cur].append(l)
    if not segs['summ'] and segs['full']:
        segs['summ'] = segs['full'][:40]
    return title, date, nid, segs


def build(title, date, nid, summ, todo, orig_path, mtime, source="得到大脑"):
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    L = ['---', 'title: ' + chr(34) + title + '（吸收内化 v1.0）' + chr(34), 'date: ' + date, 'source: ' + source]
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
    ap.add_argument('--source', default='得到大脑')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()
    if not a.file and not a.link:
        ap.print_help()
        return 1
    if a.link:
        url = a.link
        if not url.startswith('http'):
            url = 'https://www.biji.com/note/share_note/' + url
        try:
            text, page_title, og = fetch_share_text(url)
        except Exception as ex:
            print('[biji_sync] 分享链接抓取失败: ' + str(ex)[:160], file=sys.stderr)
            print('[biji_sync] 备选：得到大脑导出 md 放到 产业发展部/酒店调研及会议纪要/ 后用 --file 通道', file=sys.stderr)
            return 3
        title, date, nid, segs = parse_share(text, page_title, url)
        if a.title:
            title = a.title
        if a.date:
            date = a.date
        if not title:
            title = '得到大脑分享笔记_' + (date or datetime.date.today().isoformat())
        if not date:
            date = datetime.date.today().isoformat()
        summ, todo = segs['summ'], segs['todo']
        if not summ and not todo:
            print('[biji_sync] 页面未识别出总结/待办段，人工确认后用 --file 通道入库', file=sys.stderr)
            return 4
        # 先落正本（产业发展部/酒店调研及会议纪要/），再生成 KB 吸收内化稿
        canon_dir = r'D:/产业发展部/酒店调研及会议纪要'
        stem = re.sub(r'[\\/:*?"<>|]', '', title).strip() or '得到大脑笔记'
        ymd = date[:4] + '年' + str(int(date[5:7])) + '月' + str(int(date[8:10])) + '日'
        canon = os.path.join(canon_dir, stem + '-' + ymd + '-来自【' + a.source + '】.md')
        os.makedirs(canon_dir, exist_ok=True)
        with open(canon, 'w', encoding='utf-8', newline=NL) as f:
            f.write('---' + NL)
            f.write('title: "' + title + '"' + NL)
            f.write('date: ' + date + NL)
            if nid:
                f.write('note_id: ' + nid + NL)
            f.write('source: ' + a.source + ('（分享链接抓取）' if a.source == '得到大脑' else '') + NL)
            f.write('原始链接: ' + url + NL)
            f.write('抓取时间: ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M') + NL)
            f.write('---' + NL + NL)
            for key, name in (('summ', '录音总结'), ('todo', '待办事项'), ('quote', '金句'), ('full', '原文文稿')):
                if segs[key]:
                    f.write('## ' + name + NL + NL)
                    for l in segs[key]:
                        f.write(l + NL)
                    f.write(NL)
        print('[biji_sync] 正本已落: ' + canon)
        sp = canon
        orig_path = canon
        mtime = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        outdir = os.path.join(KB, '02_项目', '安逸集团', '会议纪要_' + date[:7])
        dst = os.path.join(outdir, re.sub(r'-?\d{4}年\d{1,2}月\d{1,2}日.*$', '', title).strip('-来自【' + a.source + '】') + '_吸收内化_v1.0.md')
        body = build(title, date, nid, summ, todo, orig_path.replace(chr(92), '/'), mtime, a.source)
        if a.dry_run:
            print('[biji_sync] --dry-run 未落库，目标: ' + dst)
            return 0
        os.makedirs(outdir, exist_ok=True)
        open(dst, 'w', encoding='utf-8', newline=NL).write(body)
        row = '| ' + os.path.basename(sp) + ' | 会议纪要（来自【' + a.source + '】，链接抓取） | 会议日期 ' + date + ' ｜ 入库 ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M') + ' ｜ 数据截止见正文 | 原文正本：' + sp.replace(chr(92), '/') + ' ｜ 吸收内化稿：' + dst.replace(WS + '/anyi-ops-kb/', '') + ' |'
        if os.path.exists(LEDGER):
            with open(LEDGER, 'a', encoding='utf-8', newline=NL) as f:
                f.write('  - ' + row + NL)
        print('[biji_sync] 已落库: ' + dst)
        print('[biji_sync] 已回写来源台账')
        return 0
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
    stem = re.sub(r'-?\d{4}年\d{1,2}月\d{1,2}日.*$', '', title).strip('-来自【' + a.source + '】')
    dst = os.path.join(outdir, stem + '_吸收内化_v1.0.md')
    body = build(title, date, nid, summ, todo, sp.replace(chr(92), '/'), mtime, a.source)
    print('[biji_sync] 标题: ' + title)
    print('[biji_sync] 会议日期 ' + date + ' ｜ 总结 ' + str(len(summ)) + ' 条 ｜ 待办 ' + str(len(todo)) + ' 条 ｜ 原文 ' + str(len(raw)) + ' 字符')
    if a.dry_run:
        print('[biji_sync] --dry-run 未落盘，目标: ' + dst)
        return 0
    os.makedirs(outdir, exist_ok=True)
    open(dst, 'w', encoding='utf-8', newline=NL).write(body)
    row = '| ' + os.path.basename(sp) + ' | 会议纪要（来自【' + a.source + '】） | 会议日期 ' + date + ' ｜ 入库 ' + datetime.datetime.now().strftime('%Y-%m-%d %H:%M') + ' ｜ 数据截止见正文 | 原文正本：' + sp.replace(chr(92), '/') + ' ｜ 吸收内化稿：' + dst.replace(WS + '/anyi-ops-kb/', '') + ' |'
    if os.path.exists(LEDGER):
        with open(LEDGER, 'a', encoding='utf-8', newline=NL) as f:
            f.write('  - ' + row + NL)
    print('[biji_sync] 已落库: ' + dst)
    print('[biji_sync] 已回写来源台账')
    return 0


if __name__ == '__main__':
    sys.exit(main())
