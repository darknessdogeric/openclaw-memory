#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 信源体检 —— 每月跑一次的免费信源可达性与新鲜度体检
# 用法：
#   python toolbox/source_health_check.py --list            # 只列清单，不抓
#   python toolbox/source_health_check.py --run             # 全量体检
#   python toolbox/source_health_check.py --run --limit 12   # 抽查前 12 条
#   python toolbox/source_health_check.py --run --group 政策与政府
# 输出：
#   D:/B166ER-openclaw/workspace/output/source_health/<时间戳>.json
#   D:/B166ER-openclaw/workspace/output/source_health/最近一次体检.md
#   D:/产业发展部/数智化/信源体检/月度体检报告/<月>.md
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)
WS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PYEXE = sys.executable
FETCH = os.path.join(WS, 'toolbox', 'fetch.py')
LIST_PATHS = [
    'D:/产业发展部/数智化/信源体检/01_信源清单_v1.0.json',
    os.path.join(WS, 'anyi-ops-kb', '04_情报', '信源体检', '01_信源清单_v1.0.json'),
]
WORK = os.path.join(WS, 'output', 'source_health')
DELIVER = 'D:/产业发展部/数智化/信源体检/月度体检报告'
PAID = ('付费',)


def load_list():
    for p in LIST_PATHS:
        if os.path.exists(p):
            return json.load(open(p, encoding='utf-8')), p
    return None, None


def latest_year_month(text):
    ms = re.findall(r'(20[0-9]{2})[-/年.]([0-9]{1,2})', text)
    if not ms:
        return ''
    best = ''
    for y, mo in ms:
        cand = y + '-' + mo.zfill(2)
        if cand > best:
            best = cand
    return best


def extract_titles(text):
    out = []
    seen = set()
    for m in re.finditer(r'《[^》]{4,40}》', text):
        v = m.group(0)
        if v not in seen:
            seen.add(v)
            out.append(v)
    for m in re.finditer(r'[一-龥]{4,30}(?:通知|办法|条例|意见|决定|规划|方案|公告|细则|批复|指南|标准|通报|公示)', text):
        v = m.group(0)
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out[:60]

def check_one(src, timeout):
    url = src['url']
    t0 = datetime.datetime.now()
    rec = dict(src)
    rec['checked_at'] = t0.strftime('%Y-%m-%d %H:%M:%S')
    rec['bytes'] = 0
    rec['latest_mark'] = ''
    rec['status'] = '未检'
    rec['note'] = ''
    rec['titles'] = []
    try:
        r = subprocess.run([PYEXE, FETCH, '--url', url, '--timeout', str(timeout)],
                           capture_output=True, timeout=timeout + 30, cwd=WS)
        body = r.stdout.decode('utf-8', 'replace') + r.stderr.decode('utf-8', 'replace')
        rec['bytes'] = len(body)
        plain = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))
        rec['latest_mark'] = latest_year_month(plain)
        rec['titles'] = extract_titles(plain)
        if r.returncode == 0 and len(body) > 3000:
            rec['status'] = '可达'
        elif r.returncode == 0 and len(body) > 0:
            rec['status'] = '可达但内容少'
            rec['note'] = '长度 ' + str(len(body)) + '，建议核对是否被风控或需交互'
        else:
            m = re.search(r'HTTP (\d{3})', body)
            rec['status'] = '失败'
            if m:
                rec['note'] = 'HTTP ' + m.group(1)
            else:
                rec['note'] = body.strip()[:120]
    except subprocess.TimeoutExpired:
        rec['status'] = '超时'
        rec['note'] = '超过 ' + str(timeout) + ' 秒'
    except Exception as ex:
        rec['status'] = '异常'
        rec['note'] = str(ex)[:120]
    rec['ms'] = int((datetime.datetime.now() - t0).total_seconds() * 1000)
    return rec


def diff_with_last(cur):
    hist = []
    if os.path.isdir(WORK):
        for f in sorted(os.listdir(WORK)):
            if f.endswith('.json') and f != '最近一次.json':
                try:
                    hist.append((f, json.load(open(os.path.join(WORK, f), encoding='utf-8'))))
                except Exception:
                    pass
    if not hist:
        return [], None
    last_name, last = hist[-1]
    lastmap = {r['id']: r for r in last.get('results', [])}
    changed = []
    for r in cur:
        p = lastmap.get(r['id'])
        if p is None:
            changed.append((r['id'], '新增', '', r['status']))
        elif p.get('status') != r.get('status'):
            changed.append((r['id'], '状态变化', p.get('status'), r['status']))
    return changed, last_name


def write_report(res, changed, prev_file, started):
    now = datetime.datetime.now()
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(DELIVER, exist_ok=True)
    ts = now.strftime('%Y%m%d-%H%M%S')
    payload = {'run_at': now.strftime('%Y-%m-%d %H:%M:%S'), 'duration_s': int((now - started).total_seconds()),
               'total': len(res), 'results': res}
    json.dump(payload, open(os.path.join(WORK, ts + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(payload, open(os.path.join(WORK, '最近一次.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ok = [r for r in res if r['status'] == '可达']
    bad = [r for r in res if r['status'] in ('失败', '超时', '异常')]
    thin = [r for r in res if r['status'] == '可达但内容少']
    L = ['# 信源体检报告 · ' + now.strftime('%Y-%m'),
         '',
'> 自动生成｜工具 `toolbox/source_health_check.py`｜本次体检 ' + str(len(res)) + ' 条，用时 ' + str(payload['duration_s']) + ' 秒',
         '> 判定口径：**可达**＝抓取成功且内容长度>3000；**可达但内容少**＝有返回但需核对是否被风控或需交互；**失败**＝HTTP 错误或空。',
         '',
         '## 一、总览',
         '',
         '| 指标 | 数量 |', '|---|---|']
    L += ['| 体检信源 | ' + str(len(res)) + ' |',
           '| ✅ 可达 | ' + str(len(ok)) + ' |',
           '| ⚠️ 可达但内容少 | ' + str(len(thin)) + ' |',
           '| ❌ 失败／超时／异常 | ' + str(len(bad)) + ' |']
    L += ['', '## 二、与上次对比', '']
    if changed:
        L += ['| 信源 | 变化 | 上次 | 本次 |', '|---|---|---|---|']
        for cid, kind, a, b in changed:
            L.append('| ' + cid + ' | ' + kind + ' | ' + (a or '—') + ' | ' + (b or '—') + ' |')
    else:
        L.append('- 本次无状态变化' + ('（对比文件：' + prev_file + '）' if prev_file else '（无历史可比）'))
    L += ['', '## 三、逐条明细', '', '| id | 名称 | 层级 | 组 | 免费 | 状态 | 字节 | 最新可见年月 | 备注 |', '|---|---|---|---|---|---|---|---|---|']
    for r in res:
        L.append('| ' + r['id'] + ' | ' + r['name'] + ' | ' + r['level'] + ' | ' + r['group'] + ' | ' + r['free'] + ' | ' + r['status'] + ' | ' + str(r['bytes']) + ' | ' + (r['latest_mark'] or '—') + ' | ' + (r['note'] or '')[:60] + ' |')
    L += ['', '## 四、本月新增政策文件标题（仅列政策类信源）', '']
    for r in res:
        ts = r.get('titles') or []
        if ts and ('政策' in r.get('group', '') or '政府' in r.get('group', '')):
            L.append('**' + r['id'] + ' ' + r['name'] + '**')
            L.append('')
            for x in ts[:25]:
                L.append('- ' + x)
            L.append('')
    L += ['', '## 五、处置要求', '',
          '1. **失败项须登记原因并给替代路径**，不允许在体系里留打不开的URL（政策信源体系的既有纪律）。',
          '2. **「可达但内容少」必须人工判一次**：多数是被风控（412）或需交互，不是没有内容。',
          '3. **最新可见年月**若明显滞后于该信源的应有节奏，说明信源仍在但更新停滞，应记为「信源失效」并找替代。',
          '4. 修复完成后请更新 01_信源清单_v1.0.json 的 status 字段，使下次体检有基线。',
          '']
    txt = NL.join(L)
    open(os.path.join(DELIVER, now.strftime('%Y-%m') + '.md'), 'w', encoding='utf-8', newline=NL).write(txt)
    open(os.path.join(WORK, '最近一次体检.md'), 'w', encoding='utf-8', newline=NL).write(txt)
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', action='store_true')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--limit', type=int, default=0)
    ap.add_argument('--group', default='')
    ap.add_argument('--timeout', type=int, default=45)
    a = ap.parse_args()
    data, path = load_list()
    if not data:
        print('[体检] 找不到信源清单', file=sys.stderr)
        return 2
    srcs = [s for s in data['sources'] if s['free'] != '付费']
    if a.group:
        srcs = [s for s in srcs if a.group in s['group'] or a.group in s['id']]
    if a.limit:
        srcs = srcs[:a.limit]
    if a.list:
        print('信源清单 ' + str(len(srcs)) + ' 条（清单文件：' + path + '）')
        for s in srcs:
            print('   ' + s['id'].ljust(7) + s['level'].ljust(4) + s['group'].ljust(12) + s['free'].ljust(6) + s['status'].ljust(14) + s['name'][:40])
        return 0
    if not a.run:
        ap.print_help()
        return 1
    started = datetime.datetime.now()
    res = []
    for i, s in enumerate(srcs, 1):
        r = check_one(s, a.timeout)
        res.append(r)
        print('[' + str(i) + '/' + str(len(srcs)) + '] ' + r['id'].ljust(7) + r['status'].ljust(12) + str(r['bytes']).rjust(8) + 'B  ' + r['name'][:34])
    changed, prev = diff_with_last(res)
    txt = write_report(res, changed, prev, started)
    ok = len([r for r in res if r['status'] == '可达'])
    print('[体检] 完成：可达 ' + str(ok) + '/' + str(len(res)) + '，状态变化 ' + str(len(changed)) + ' 项')
    print('[体检] 报告：' + os.path.join(DELIVER, datetime.datetime.now().strftime('%Y-%m') + '.md'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
