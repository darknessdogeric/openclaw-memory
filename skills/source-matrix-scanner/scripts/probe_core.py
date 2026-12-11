import io, os, sys, json, re, time, urllib.request, urllib.parse, ssl, datetime, random
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, HERE)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
_LAST = [0.0]


def throttle(min_gap=2.2):
    """搜索引擎限流会返回与 query 无关的缓存页 —— 必须节流。"""
    import time as _t
    import random as _r
    now = _t.time()
    gap = now - _LAST[0]
    if gap < min_gap:
        _t.sleep(min_gap - gap + _r.uniform(0.2, 1.1))
    _LAST[0] = _t.time()


def get(url, timeout=20):
    h = {'User-Agent': UA, 'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
         'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
         'Cache-Control': 'no-cache', 'Pragma': 'no-cache',
         'Sec-Fetch-Dest': 'document', 'Sec-Fetch-Mode': 'navigate',
         'Sec-Fetch-Site': 'none', 'Upgrade-Insecure-Requests': '1'}
    req = urllib.request.Request(url, headers=h)
    t0 = time.time()
    try:
        resp = urllib.request.urlopen(req, timeout=timeout, context=CTX)
        raw = resp.read()
        txt = None
        for enc in ('utf-8', 'gb18030'):
            try:
                txt = raw.decode(enc); break
            except Exception:
                continue
        if txt is None:
            txt = raw.decode('utf-8', 'replace')
        return {'ok': True, 'status': resp.status, 'text': txt, 'ms': int((time.time() - t0) * 1000), 'url': resp.geturl()}
    except Exception as e:
        return {'ok': False, 'status': 0, 'text': '', 'ms': int((time.time() - t0) * 1000), 'err': str(e)[:110]}
def strip_html(h):
    h = re.sub(r'(?is)<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>|<!--.*?-->', ' ', h or '')
    h = re.sub(r'(?s)<[^>]+>', ' ', h)
    h = re.sub(r'&nbsp;?|&#160;?', ' ', h)
    h = re.sub(r'&amp;', '&', h)
    h = re.sub(r'[ \t\xa0\u3000]+', ' ', h)
    return h.strip()
JUNK = ('wenku.so.com', 'wenku.baidu.com', 'doc88.com', 'docin.com', 'book118.com', 'renrendoc.com',
        'max.book118.com', 'www.jianshu.com', 'zhuanlan.zhihu.com', 'sohu.com/a/', 'baijiahao.baidu.com',
        'wenku.', 'weizhi.', 'taodocs.com', 'mbalib.com', 'qianfan.', '360doc.com', 'docsou.com')
TRUST = ['chinahotel.org.cn', 'ctaweb.org.cn', 'mct.gov.cn', 'stats.gov.cn', 'mofcom.gov.cn',
         'chinatax.gov.cn', 'mot.gov.cn', 'sse.com.cn', 'szse.cn', 'cninfo.com.cn', 'meadin.com',
         'traveldaily.cn', 'china.com.cn', 'cctv.com', 'people.com.cn', 'xinhuanet.com', 'chinanews.com.cn',
         'yicai.com', 'jiemian.com', '36kr.com', 'huxiu.com', 'yicai.com', 'nbd.com.cn', 'stcn.com',
         'cs.com.cn', 'cnstock.com', 'eastmoney.com', 'sina.com.cn', 'qq.com', 'sohu.com', '163.com',
         'cbird.com', 'jll.com', 'cbre.com', 'cushmanwakefield.com', 'horwathhtl.com', 'str.com',
         'costar.com', 'coStar', 'hvs.com', 'pwc.com', 'deloitte.com', 'kpmg.com', 'ey.com',
         'trepp.com', 'crittendencapital.com', 'amac.org.cn', 'sse.com.cn', 'szse.cn', 'cqn.com.cn',
         'ggzy.gov.cn', 'ccgp.gov.cn', 'zfcg.gov.cn', 'chinabidding.cn', 'bidcenter.com.cn', 'zhaobiao.cn',
         'zhipin.com', 'liepin.com', 'boss', '51job', 'chinahr.com', 'chinairn.com', 'qcc.com', 'tianyancha.com',
         'jll.cn', 'cbre.com.cn', 'trip.com', 'ctrip.com', 'meituan.com', 'qunar.com', 'fliggy.com',
         'chinastock.com.cn', 'hkexnews.hk', 'sec.gov', 'annualreports.com', 'gov.cn', 'stats.gov.cn',
         'ningbo', 'sc.gov.cn', 'ctnews.com.cn', 'cditv.cn', 'sichuan.gov.cn', 'chengdu.gov.cn', 'cdct.gov.cn']
def _so(q, n):
    u = 'https://www.so.com/s?q=' + urllib.parse.quote(q)
    r = get(u)
    if not r['ok']: return []
    h = r['text']; out = []
    for m in re.finditer(r'<h3[^>]*class="res-title"[^>]*>(.*?)</h3>', h, re.S):
        blk = m.group(1); lm = re.search(r'href="(https?://[^"]+)"', blk)
        if not lm: continue
        out.append({'url': lm.group(1), 'title': strip_html(blk)[:130], 'engine': 'so'})
        if len(out) >= n: break
    if not out:
        for m in re.finditer(r'<h3[^>]*>(.*?)</h3>', h, re.S):
            blk = m.group(1); lm = re.search(r'href="(https?://[^"]+)"', blk)
            if lm:
                out.append({'url': lm.group(1), 'title': strip_html(blk)[:130], 'engine': 'so'})
                if len(out) >= n: break
    return out
def _ddg(q, n):
    u = 'https://html.duckduckgo.com/html/?q=' + urllib.parse.quote(q)
    r = get(u)
    if not r['ok']: return []
    h = r['text']; out = []
    for m in re.finditer(r'result__a" href="([^"]+)"[^>]*>(.*?)</a>', h, re.S):
        url = m.group(1)
        if 'uddg=' in url:
            mm = re.search(r'uddg=([^&]+)', url)
            if mm: url = urllib.parse.unquote(mm.group(1))
        out.append({'url': url, 'title': strip_html(m.group(2))[:130], 'engine': 'ddg'})
        if len(out) >= n: break
    return out
def _bing(q, n):
    u = 'https://cn.bing.com/search?q=' + urllib.parse.quote(q) + '&ensearch=0'
    r = get(u)
    if not r['ok']: return []
    h = r['text']; out = []
    for m in re.finditer(r'<li class="b_algo".*?</li>', h, re.S):
        blk = m.group(0)
        lm = re.search(r'<h2>.*?<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', blk, re.S)
        if not lm: continue
        out.append({'url': lm.group(1), 'title': strip_html(lm.group(2))[:130], 'engine': 'bing'})
        if len(out) >= n: break
    return out
def _score(url):
    u = url.lower()
    for j in JUNK:
        if j in u: return -100
    for t in TRUST:
        if t.lower() in u: return 60
    return 10
def _relevant(x, q):
    """结果与 query 无关 = 被限流或缓存污染，直接丢弃。"""
    blob = (x.get('title', '') + ' ' + x.get('url', '')).lower()
    toks = [t for t in re.split(r'[\s,，、]+', q) if len(t) >= 2]
    hit = sum(1 for t in toks if t.lower() in blob)
    return hit >= max(1, min(2, len(toks))) or (len(toks) == 1 and toks[0].lower() in blob)


def search(q, n=8, prefer=None):
    seen = set(); out = []
    for fn in (_so, _ddg, _bing):
        throttle()
        try: rs = fn(q, n)
        except Exception: rs = []
        for x in rs:
            if x['url'] in seen: continue
            seen.add(x['url']); out.append(x)
    for x in out:
        x['score'] = _score(x['url'])
        if prefer:
            for p in prefer:
                if p.lower() in x['url'].lower():
                    x['score'] += 40
    rel = [x for x in out if _relevant(x, q)]
    if rel:
        out = rel
    out.sort(key=lambda z: -z['score'])
    return out[:n]
if __name__ == '__main__':
    for q, pref in [('2026 酒店业经营走势分析 报告 CHART', ['chinahotel', 'ctaweb']),
                    ('锦江酒店 2026 三季度 归母净利润', ['sse', 'cninfo', 'eastmoney'])]:
        print('==', q)
        for x in search(q, 6, pref):
            print('   %4d %-9s %-58s %s' % (x['score'], x['engine'], x['title'][:56], x['url'][:70]))