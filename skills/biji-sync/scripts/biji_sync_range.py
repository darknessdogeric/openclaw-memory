# -*- coding: utf-8 -*-
"""biji_sync_range.py - 得到大脑纪要「区间增量同步」
一次 cursor 翻页取全量，按本地日期区间(UTC+8)筛选后逐条入库。
复用 bidi_sync 的令牌读取、鉴权头与 ingest（不重复实现，避免两套逻辑漂移）。

用法:
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-11-26 --to 2026-12-01
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-12-01 --to 2026-12-01 --dry-run
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-11-29 --to 2026-12-01 --min-len 800
"""
import io, sys, os, re, json, time, datetime, urllib.parse
import importlib.util as _ilu

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

_HERE = os.path.dirname(os.path.abspath(__file__))
_SRC = os.path.join(_HERE, "biji_sync.py")
_spec = _ilu.spec_from_file_location("biji_sync", _SRC)
B = _ilu.module_from_spec(_spec)
_spec.loader.exec_module(B)


def fetch_all():
    nt = B.log_token()
    if not nt:
        print("[ERR] 客户端本地未找到访问令牌；请打开得到大脑客户端登录", file=sys.stderr)
        return []
    exp, pl, tok = nt
    if exp <= time.time():
        print("[WARN] 本地令牌已过期（%s）；需重启得到大脑客户端" % time.strftime("%m-%d %H:%M", time.localtime(exp)), file=sys.stderr)
    else:
        print("[令牌] 有效，剩余 %d 分钟" % ((exp - time.time()) // 60))
    items, seen, cursor = [], set(), ""
    for _ in range(200):
        q = B.LISTPATH + "?size=50"
        if cursor:
            q += "&cursor=" + urllib.parse.quote(cursor)
        d = B.api_get(q, tok, pl)
        c = d.get("c", {})
        lst = c.get("list", [])
        for it in lst:
            i = str(it.get("id"))
            if i not in seen:
                seen.add(i)
                items.append(it)
        if not c.get("has_more") or not lst:
            break
        nc = c.get("next_cursor")
        if not nc or nc == cursor:
            break
        cursor = nc
    print("[拉取] 唯一笔记 %d 条（全量）" % len(items))
    return items


def ldate(it):
    s = it.get("timestamps", {}).get("created_at") or ""
    m = re.match(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?)(Z|[+\-]\d{2}:\d{2})?", s)
    if not m:
        return s[:10]
    try:
        dt = datetime.datetime.fromisoformat(m.group(1) + (m.group(2) or "+08:00"))
        if m.group(2) in (None, "Z"):
            dt = dt.replace(tzinfo=B.TZ)
        return dt.astimezone(B.TZ).strftime("%Y-%m-%d")
    except Exception:
        return s[:10]


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="d1", required=True)
    ap.add_argument("--to", dest="d2", required=True)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list-only", action="store_true")
    ap.add_argument("--min-len", type=int, default=800, help="正文短于此字数则跳过（剔除测试片段）")
    a = ap.parse_args()
    items = fetch_all()
    if not items:
        return 2
    hit = [it for it in items if a.d1 <= ldate(it) <= a.d2]
    hit.sort(key=lambda it: it.get("timestamps", {}).get("created_at", ""))
    print("[区间 %s..%s] 命中 %d 条" % (a.d1, a.d2, len(hit)))
    for it in hit:
        print("   %s | %s | %d 字 | id=%s" % (
            ldate(it), (it.get("title") or "")[:58], len(it.get("content") or ""), it.get("id")))
    if a.list_only:
        return 0
    n, skip = 0, []
    for it in hit:
        day = ldate(it)
        title = (it.get("title") or "未命名").strip()
        body = it.get("content") or ""
        ts = it.get("timestamps", {}).get("created_at", "")
        fid = str(it.get("id"))
        if len(body.strip()) < a.min_len:
            skip.append((day, title, len(body.strip())))
            print("[SKIP-短] %s %s (%d 字)" % (day, title[:40], len(body.strip())))
            continue
        head = ("---\ntitle: \"%s\"\ndate: %s\nsource: 得到大脑\nnote_id: %s\ncreated_at: %s\n---\n\n"
                % (title, day, fid, ts))
        r = B.ingest(head + body, day, title, fid, a.dry_run)
        if r == "ok":
            n += 1
    print("")
    print("[完成] 新入库 %d 条 ｜ 跳过短文 %d 条" % (n, len(skip)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
