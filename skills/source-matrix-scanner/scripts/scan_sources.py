import io, os, sys, json, re, time, argparse, datetime, urllib.request, urllib.parse, ssl
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
TSV = os.path.join(HERE, '..', 'data', 'sources.tsv')
sys.path.insert(0, HERE)
import probe_core as PC
def load_sources(path):
    out = []
    for line in open(path, encoding='utf-8'):
        line = line.strip()
        if not line or line.startswith('#') or line.startswith('---'):
            continue
        parts = line.split('|')
        if len(parts) < 6:
            continue
        sid, cls, name, queries, evid = parts[0], parts[1], parts[2], parts[3], parts[4]
        if len(parts) < 6:
            continue
        pref = []
        direct = ''
        fallback = ''
        if len(parts) > 5:
            raw = parts[5].strip()
            if raw.startswith('http'):
                direct = raw
            else:
                pref = [x.strip() for x in raw.split(';') if x.strip()]
        if len(parts) > 6:
            fallback = parts[6].strip()
        fallback = ''
        if len(parts) > 6:
            fallback = parts[6].strip()
        out.append({'id': sid, 'cls': cls, 'name': name, 'prefer': pref, 'direct': direct, 'fallback': fallback,
                    'queries': [q.strip() for q in queries.split(';') if q.strip()],
                    'evid': [e.strip() for e in evid.split(';') if e.strip()]})
    return out
def grade(src, results, fetched):
    ev = src['evid']
    score = 0
    evidence = []
    for item in results:
        blob = (item.get('title', '') + ' ' + item.get('snippet', ''))
        hit = [e for e in ev if re.search(e, blob, re.I)]
        if hit:
            score += 1
            evidence.append({'title': item.get('title', '')[:110], 'url': item.get('url', '')[:160], 'via': 'snippet', 'hit': hit})
    for item in fetched:
        if not item.get('ok'):
            continue
        txt = PC.strip_html(item.get('text', ''))
        hit = [e for e in ev if re.search(e, txt, re.I)]
        if hit:
            score += 2
            for m in re.finditer('|'.join(re.escape(e) for e in hit), txt, re.I):
                s = max(0, m.start() - 90)
                evidence.append({'title': item.get('title', '')[:110], 'url': item.get('url', '')[:160], 'via': 'fulltext', 'hit': hit,
                                 'snippet': txt[s:m.end() + 150].replace(chr(10), ' ')[:300]})
                break
    if score >= 6:
        tier = 'G2'
    elif score >= 2:
        tier = 'Y2'
    elif evidence:
        tier = 'O2'
    else:
        tier = 'R2'
    return tier, evidence
def probe(src, max_fetch=2):
    allres = []
    direct_items = []
    if src.get('direct'):
        urls = [src['direct']]
        for x in (src.get('fallback') or '').split(','):
            x = x.strip()
            if x and x not in urls:
                urls.append(x)
        urls = urls[:5]
        for u in urls:
            try:
                r = PC.get(u, timeout=18)
            except Exception:
                r = {'ok': False, 'text': '', 'status': 0}
            txt = PC.strip_html(r.get('text', '')) if r.get('ok') else ''
            direct_items.append({'url': u, 'title': src['name'], 'snippet': txt[:3000],
                                 'ok': r.get('ok', False), 'fulltext': txt,
                                 'status': r.get('status', 0)})
            if r.get('ok') and len(txt) > 1200:
                break
    for q in src['queries'][:2]:
        try:
            rs = PC.search(q, 6, src.get('prefer'))
        except Exception as e:
            rs = []
        for x in rs:
            x['q'] = q
        allres.extend(rs)
        if len([x for x in allres if x.get('title')]) >= 6:
            break
    fetched = []
    seen = set()
    for x in allres:
        if len(fetched) >= max_fetch:
            break
        u = x['url']
        if u in seen:
            continue
        seen.add(u)
        try:
            r = PC.get(u, timeout=18)
        except Exception as e:
            r = {'ok': False, 'text': '', 'status': 0, 'url': u, 'err': str(e)[:80]}
        r['title'] = x.get('title', '')
        fetched.append(r)
    for di in direct_items:
        if not di.get('ok'):
            continue
        hit = [e for e in src['evid'] if re.search(e, di.get('fulltext', ''), re.I)]
        if hit:
            for m in re.finditer('|'.join(re.escape(e) for e in hit), di['fulltext'], re.I):
                s = max(0, m.start() - 90)
                allres.append({'title': src['name'], 'url': di['url'],
                               'snippet': di['fulltext'][s:m.end() + 150].replace(chr(10), ' ')[:300],
                               'direct': True})
                break
    tier, ev = grade(src, allres, fetched)
    return {'id': src['id'], 'cls': src['cls'], 'name': src['name'], 'tier': tier,
            'results': len(allres), 'fetched': sum(1 for f in fetched if f.get('ok')),
            'direct_ok': any(d.get('ok') and len(d.get('fulltext', '')) > 1200 for d in direct_items),
            'direct_url': src.get('direct', ''),
            'direct_paths_tried': len(direct_items),
            'direct_path_used': next((d['url'] for d in direct_items if d.get('ok') and len(d.get('fulltext', '')) > 1200), ''),
            'evidence': ev[:3]}
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'output', 'source_scan'))
    ap.add_argument('--only', default=None)
    ap.add_argument('--limit', type=int, default=0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    srcs = load_sources(TSV)
    if a.only:
        keep = set(a.only.split(','))
        srcs = [s for s in srcs if s['cls'] in keep or s['id'] in keep]
    if a.limit:
        srcs = srcs[:a.limit]
    rows = []
    t0 = time.time()
    for i, s in enumerate(srcs, 1):
        try:
            r = probe(s)
        except Exception as e:
            r = {'id': s['id'], 'cls': s['cls'], 'name': s['name'], 'tier': 'E2', 'results': 0, 'fetched': 0,
                 'evidence': [], 'err': str(e)[:100]}
        rows.append(r)
        print('[%s] %3d/%d %-4s %-4s %-40s res=%d ev=%d' % (time.strftime('%H:%M:%S'), i, len(srcs),
              r['id'], r['tier'], r['name'][:38], r['results'], len(r['evidence'])), flush=True)
        with open(os.path.join(a.out, 'scan_result.json'), 'w', encoding='utf-8') as f:
            json.dump({'scanned_at': datetime.datetime.now().isoformat(timespec='seconds'),
                       'elapsed_sec': int(time.time() - t0), 'rows': rows}, f, ensure_ascii=False, indent=1)
    print('DONE %d 源 用时 %ds' % (len(rows), time.time() - t0))
if __name__ == '__main__':
    main()