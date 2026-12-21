# -*- coding: utf-8 -*-
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.stdout.reconfigure(encoding='utf-8', errors='replace')
BASE = os.environ.get('RUSTXNG_BASE', 'http://127.0.0.1:29483')
NL = chr(10)


def get(path, timeout=180):
    try:
        req = urllib.request.Request(BASE + path, headers={'User-Agent': 'rx-fetch/1.0'})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode('utf-8', 'replace')[:400]
    except Exception as e:
        return 0, str(e)[:300]


def main():
    ap = argparse.ArgumentParser(description='RustXNG 本地取数助手')
    ap.add_argument('--url', help='抓取该 URL 为 Markdown')
    ap.add_argument('--search', help='搜索（返回 JSON）')
    ap.add_argument('--research', help='多查询研究（带证据）')
    ap.add_argument('--depth', type=int, default=1)
    ap.add_argument('--limit', type=int, default=10)
    ap.add_argument('--links', action='store_true')
    ap.add_argument('--out', help='写入文件而非标准输出')
    a = ap.parse_args()
    if not (a.url or a.search or a.research):
        ap.print_help()
        return 1
    if a.url:
        q = urllib.parse.quote(a.url, safe='')
        fmts = 'markdown,links' if a.links else 'markdown'
        code, body = get('/scrape?url=' + q + '&formats=' + fmts + '&include_fingerprint=1', 180)
        if code != 200:
            print('[rx_fetch] HTTP ' + str(code) + ' | ' + body[:200], file=sys.stderr)
            return 2
        j = json.loads(body)
        out = j.get('markdown') or ''
        if a.links:
            for l in (j.get('links') or [])[:80]:
                out += NL + '- ' + str(l)
        hdr = '<!-- ' + str(j.get('url') or a.url) + ' | status=' + str(j.get('status'))
        hdr += ' | fingerprint=' + str(j.get('fingerprint')) + ' -->'
        out = hdr + NL + out
    elif a.search:
        q = urllib.parse.quote(a.search)
        code, body = get('/search?q=' + q + '&format=json&max_results=' + str(a.limit), 120)
        if code != 200:
            print('[rx_fetch] HTTP ' + str(code) + ' | ' + body[:200], file=sys.stderr)
            return 2
        out = body
    else:
        q = urllib.parse.quote(a.research)
        code, body = get('/research?q=' + q + '&depth=' + str(a.depth), 300)
        if code != 200:
            print('[rx_fetch] HTTP ' + str(code) + ' | ' + body[:200], file=sys.stderr)
            return 2
        out = body
    if a.out:
        with open(a.out, 'w', encoding='utf-8', newline=NL) as f:
            f.write(out)
        print('[rx_fetch] 已写入 ' + a.out + ' (' + str(len(out)) + ' 字符)', file=sys.stderr)
    else:
        sys.stdout.write(out)
    return 0


if __name__ == '__main__':
    sys.exit(main())