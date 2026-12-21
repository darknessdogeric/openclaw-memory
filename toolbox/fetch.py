# -*- coding: utf-8 -*-
"""fetch.py - 统一外部取数入口（把 R-FETCH-01 落成代码路径）

降级链：① RustXNG 本地通道（/scrape /search /research）→ ② 直连 HTTPS（用 certifi 的 CA 包）
每次取数都记一条台账（用了哪一路／成功否／耗时／字节数）→ output/fetch/ledger.jsonl

用法：
  python toolbox/fetch.py --url https://example.com/ --links
  python toolbox/fetch.py --search "酒店 RevPAR 2026" --limit 3
  python toolbox/fetch.py --research "问题" --depth 2
  python toolbox/fetch.py --stats
"""
import argparse
import json
import os
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
NL = chr(10)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RX_BASE = os.environ.get('RUSTXNG_BASE', 'http://127.0.0.1:29483')
LEDGER = os.path.join(ROOT, 'output', 'fetch', 'ledger.jsonl')


def ca_context():
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


CTX = ca_context()


def record(mode, target, path, ok, ms, nbytes, err):
    try:
        os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
        with open(LEDGER, 'a', encoding='utf-8', newline=NL) as f:
            f.write(json.dumps({'ts': time.strftime('%Y-%m-%d %H:%M:%S'), 'mode': mode,
                                'target': target[:300], 'path': path, 'ok': bool(ok),
                                'ms': ms, 'bytes': nbytes, 'err': (err or '')[:200]},
                               ensure_ascii=False) + NL)
    except Exception:
        pass


def rx_get(path, timeout=120):
    t0 = time.time()
    try:
        req = urllib.request.Request(RX_BASE + path, headers={'User-Agent': 'fetch/1.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read().decode('utf-8', 'replace')
            return r.status, body, int((time.time() - t0) * 1000), ''
    except urllib.error.HTTPError as e:
        return e.code, '', int((time.time() - t0) * 1000), 'HTTP ' + str(e.code)
    except Exception as e:
        return 0, '', int((time.time() - t0) * 1000), str(e)[:160]


def direct_get(url, timeout=120):
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; B166ER-fetch/1.0)'})
        with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
            raw = r.read()
            return r.status, raw.decode('utf-8', 'replace'), int((time.time() - t0) * 1000), ''
    except urllib.error.HTTPError as e:
        return e.code, '', int((time.time() - t0) * 1000), 'HTTP ' + str(e.code)
    except Exception as e:
        return 0, '', int((time.time() - t0) * 1000), str(e)[:160]


def fetch_url(url, links=False, timeout=120):
    q = urllib.parse.quote(url, safe='')
    fmts = 'markdown,links' if links else 'markdown'
    code, body, ms, err = rx_get('/scrape?url=' + q + '&formats=' + fmts + '&include_fingerprint=1', timeout)
    if code == 200:
        try:
            j = json.loads(body)
            md = j.get('markdown') or ''
            out = '<!-- ' + str(j.get('url') or url) + ' | status=' + str(j.get('status')) + ' | fingerprint=' + str(j.get('fingerprint')) + ' -->' + NL + md
            if links:
                for l in (j.get('links') or [])[:120]:
                    out += NL + '- ' + str(l)
            record('url', url, 'rustxng', True, ms, len(out), '')
            return out
        except Exception as ex:
            err = 'parse: ' + str(ex)[:80]
    record('url', url, 'rustxng', False, ms, 0, err or 'HTTP ' + str(code))
    code2, body2, ms2, err2 = direct_get(url, timeout)
    if code2 == 200:
        record('url', url, 'direct', True, ms2, len(body2), '')
        return body2
    record('url', url, 'direct', False, ms2, 0, err2)
    print('[fetch] 两条路都失败: rustxng=' + (err or str(code)) + ' | direct=' + (err2 or str(code2)), file=sys.stderr)
    return ''


def fetch_json(mode, path, target, timeout=240):
    code, body, ms, err = rx_get(path, timeout)
    if code == 200 and body:
        record(mode, target, 'rustxng', True, ms, len(body), '')
        return body
    record(mode, target, 'rustxng', False, ms, 0, err or str(code))
    print('[fetch] ' + mode + ' 失败: ' + (err or str(code)), file=sys.stderr)
    return ''


def stats():
    if not os.path.exists(LEDGER):
        print('[fetch] 台账尚无记录: ' + LEDGER)
        return 0
    rows = []
    for l in open(LEDGER, encoding='utf-8', errors='replace'):
        try:
            rows.append(json.loads(l))
        except Exception:
            pass
    agg = {}
    for r in rows:
        k = str(r.get('mode')) + '/' + str(r.get('path'))
        a = agg.setdefault(k, {'n': 0, 'ok': 0, 'ms': 0})
        a['n'] += 1
        a['ms'] += int(r.get('ms') or 0)
        if r.get('ok'):
            a['ok'] += 1
    print('[fetch] 台账: ' + LEDGER + '  共 ' + str(len(rows)) + ' 条')
    for k in sorted(agg):
        a = agg[k]
        print('   ' + k.ljust(18) + ' 次数 ' + str(a['n']).rjust(4) + ' ｜ 成功 ' + str(a['ok']).rjust(4) + ' ｜ 平均 ' + str(int(a['ms'] / max(1, a['n']))).rjust(6) + ' ms')
    return 0


def main():
    ap = argparse.ArgumentParser(description='统一外部取数入口（RustXNG 优先 → 直连降级）')
    ap.add_argument('--url')
    ap.add_argument('--search')
    ap.add_argument('--research')
    ap.add_argument('--depth', type=int, default=1)
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--links', action='store_true')
    ap.add_argument('--out')
    ap.add_argument('--stats', action='store_true')
    ap.add_argument('--timeout', type=int, default=120)
    a = ap.parse_args()
    if a.stats:
        return stats()
    if a.url:
        out = fetch_url(a.url, a.links, a.timeout)
    elif a.search:
        q = urllib.parse.quote(a.search)
        out = fetch_json('search', '/search?q=' + q + '&format=json&max_results=' + str(a.limit), a.search, a.timeout)
    elif a.research:
        q = urllib.parse.quote(a.research)
        out = fetch_json('research', '/research?q=' + q + '&depth=' + str(a.depth), a.research, 300)
    else:
        ap.print_help()
        return 1
    if not out:
        return 2
    if a.out:
        with open(a.out, 'w', encoding='utf-8', newline=NL) as f:
            f.write(out)
        print('[fetch] 已写入 ' + a.out + ' (' + str(len(out)) + ' 字符)', file=sys.stderr)
    else:
        sys.stdout.write(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())