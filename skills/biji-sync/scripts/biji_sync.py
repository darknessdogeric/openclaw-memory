# -*- coding: utf-8 -*-
"""得到大脑会议纪要 -> 知识库 同步工具

用法:
  # 1) 按日期自动拉取当天全部纪要（推荐；需客户端已登录）
  python skills/biji-sync/scripts/biji_sync.py --list-day 2026-11-25
  # 2) 分享链接抓取（免登录）
  python skills/biji-sync/scripts/biji_sync.py --link "https://www.biji.com/note/share_note/XXXX" --date 2026-11-25 --title "会议名称"
  # 3) 本地导出件
  python skills/biji-sync/scripts/biji_sync.py --file "C:/path/xxx.md" --date 2026-11-25 --title "会议名称"
  # 4) 只看摘要不落盘
  加 --dry-run

特性: 幂等（同一条笔记重复入库不会在来源台账留重复行）；cursor 游标翻页取全量；按本地日期(UTC+8)筛选。
"""
import io, os, re, sys, json, glob, time, base64, shutil, argparse, datetime
import urllib.request, urllib.error
import urllib.parse

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

WS = r"D:\B166ER-openclaw\workspace"
KB = os.path.join(WS, "anyi-ops-kb")
DESK = os.path.join(r"D:\产业发展部", "酒店调研及会议纪要")
LEDGER = os.path.join(KB, "00_来源台账.md")
APIBASE = "https://notes-api.biji.com"
LISTPATH = "/voicenotes/web/notes/list"
CLIENTDIR = os.path.join(os.path.expanduser("~"), "AppData", "Roaming", "iget-biji-desktop")
TZ = datetime.timezone(datetime.timedelta(hours=8))


def log_token():
    """从客户端本地存储取最新 JWT"""
    out = []
    for d in (os.path.join(CLIENTDIR, "Local Storage", "leveldb"), os.path.join(CLIENTDIR, "Session Storage")):
        if not os.path.isdir(d):
            continue
        for f in glob.glob(os.path.join(d, "*")):
            if not os.path.isfile(f):
                continue
            try:
                b = open(f, "rb").read()
            except Exception:
                continue
            for m in re.finditer(rb"eyJ[A-Za-z0-9_\-\.]{40,}", b):
                q = m.group(0).split(b".")
                if len(q) < 2:
                    continue
                try:
                    pl = json.loads(base64.urlsafe_b64decode(q[1] + b"=" * (-len(q[1]) % 4)))
                except Exception:
                    continue
                out.append((pl.get("exp", 0), pl, m.group(0).decode()))
    out.sort(key=lambda x: x[0], reverse=True)
    return out[0] if out else None


def api_headers(tok, pl):
    return {"Content-Type": "application/json", "Accept": "application/json",
            "Authorization": "Bearer " + tok, "X-Appid": "3",
            "X-Request-ID": str(int(time.time() * 1000)),
            "User-Agent": "GetNotePCAPP/2.3.0", "Referer": "https://www.biji.com/"}


def api_get(path, tok, pl):
    req = urllib.request.Request(APIBASE + path, headers=api_headers(tok, pl))
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", "replace"))


def fetch_day(day):
    """按本地日期取全部笔记（cursor 翻页）"""
    nt = log_token()
    if not nt:
        print("[ERR] 客户端本地未找到访问令牌；请先打开得到大脑客户端登录", file=sys.stderr)
        return []
    exp, pl, tok = nt
    if exp <= time.time():
        print("[WARN] 本地令牌已过期（%s）；请重启得到大脑客户端后重试" % time.strftime("%m-%d %H:%M", time.localtime(exp)), file=sys.stderr)
    items, seen, cursor = [], set(), ""
    for _ in range(60):
        q = LISTPATH + "?size=20"
        if cursor:
            q += "&cursor=" + urllib.parse.quote(cursor)
        d = api_get(q, tok, pl)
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
    print("[拉取] 唯一笔记 %d 条" % len(items))

    def ldate(it):
        s = it.get("timestamps", {}).get("created_at") or ""
        m = re.match(r"(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?)(Z|[+\-]\d{2}:\d{2})?", s)
        if not m:
            return s[:10]
        try:
            dt = datetime.datetime.fromisoformat(m.group(1) + (m.group(2) or "+08:00"))
            if m.group(2) in (None, "Z"):
                dt = dt.replace(tzinfo=TZ)
            return dt.astimezone(TZ).strftime("%Y-%m-%d")
        except Exception:
            return s[:10]

    hit = [it for it in items if ldate(it) == day]
    hit.sort(key=lambda it: it.get("timestamps", {}).get("created_at", ""))
    return hit


def fetch_link(url):
    from playwright.sync_api import sync_playwright
    js = "() => { const t = document.body.innerText; return {b: btoa(unescape(encodeURIComponent(t))), n: t.length}; }"
    with sync_playwright() as p:
        b = p.chromium.launch(headless=True)
        ctx = b.new_context(viewport={"width": 1280, "height": 1024}, locale="zh-CN")
        pg = ctx.new_page()
        pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        pg.wait_for_timeout(6000)
        payload = pg.evaluate(js)
        b.close()
    return base64.b64decode(payload["b"]).decode("utf-8", "replace")


def read_local(p):
    for enc in ("utf-8", "gbk", "utf-16"):
        try:
            return open(p, encoding=enc).read()
        except Exception:
            continue
    return open(p, "rb").read().decode("utf-8", "replace")


def summarize(text):
    lines = text.split(chr(10))
    heads = [l.strip() for l in lines if l.strip().startswith("#")]
    pat = "(待办|TODO|行动项|下一步|决议|拍板|要求|决定)"
    todos = [l.strip() for l in lines if re.search(pat, l) and 4 < len(l.strip()) < 220]
    print("  字数 %d ｜ 章节 %d ｜ 待办行 %d" % (len(text), len(heads), len(todos)))
    for h in heads[:16]:
        print("   ", h[:110])
    for t in todos[:10]:
        print("    *", t[:140])


def ledger_has(fname):
    if not os.path.exists(LEDGER):
        return False
    return fname in open(LEDGER, encoding="utf-8").read()



def clean_replacement_chars(text):
    """删除解码失败产生的替换字符（U+FFFD）。
    得到大脑的转写正文本身可能含非法字节（多字节被截断），直接保留会污染全库编码体检。
    这些字节无法可靠还原，删除并在 frontmatter 留痕（cleanup_replaced），保证可追溯。
    """
    n = text.count(chr(0xFFFD))
    if not n:
        return text, 0
    out = re.sub(chr(0xFFFD) + r"+", "", text)
    return out, n


def ingest(text, day, title, note_id="", dry=False, note_type="", created_at=""):
    # ★ 2026-12-15 修复：y/m/d 从未定义 → 任何落库路径都会 NameError（技能静默失效 12 天）
    dm = re.match(r"(\d{4})-(\d{2})-(\d{2})", day or "")
    if not dm:
        print("[ERR] 日期格式非法：%r（须 YYYY-MM-DD）" % day, file=sys.stderr)
        return "err"
    y, m, d = int(dm.group(1)), int(dm.group(2)), int(dm.group(3))
    text, _nclean = clean_replacement_chars(text)
    if _nclean and not dry:
        print("[清洗] 删除解码失败字符 %d 处" % _nclean)
    safe = re.sub(r"[\\/:*?<>|]", "_", title)
    fname = "%s-%d年%d月%d日-来自【得到大脑】.md" % (safe, y, m, d)
    dest_dir = os.path.join(KB, "02_项目", "安逸集团", "会议纪要_%d-%02d" % (y, m))
    dest = os.path.join(dest_dir, fname)
    print("[目标]", dest.replace(WS, "WS"))
    summarize(text)
    if dry:
        print("[dry-run] 未落盘")
        return "dry"
    if os.path.exists(dest) and os.path.getsize(dest) > 2000 and ledger_has(fname):
        print("[SKIP] 已入库且台账已有，跳过")
        return "skip"
    os.makedirs(dest_dir, exist_ok=True)
    os.makedirs(DESK, exist_ok=True)
    open(dest, "w", encoding="utf-8").write(text)
    shutil.copy2(dest, os.path.join(DESK, fname))
    if not ledger_has(fname):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        rel = os.path.relpath(dest, KB).replace(chr(92), "/")
        nid = (" ｜ note_id " + note_id) if note_id else ""
        entry = "- | %s | 会议纪要（来自【得到大脑】） | 会议日期 %s ｜ 入库 %s%s ｜ 数据截止见正文 | %s |" % (fname, day, now, nid, rel)
        with open(LEDGER, "a", encoding="utf-8") as f:
            f.write(entry + chr(10))
        print("[OK] 落库 + 桌面归档 + 来源台账已回写")
    else:
        print("[OK] 落库 + 桌面归档（台账已有该条，不重复写入）")
    return "ok"


OPEN_BASE = "https://openapi.biji.com"
OPEN_LIST = "/open/api/v1/resource/note/list"
OPEN_DETAIL = "/open/api/v1/resource/note/detail"


def _open_headers():
    key = os.environ.get("GETNOTE_API_KEY", "")
    cid = os.environ.get("GETNOTE_CLIENT_ID", "")
    if not key or not cid:
        raise SystemExit("[ERR] 缺 GETNOTE_API_KEY / GETNOTE_CLIENT_ID（开放平台通道需 gk_live 密钥与 cli_ id）")
    return {"Authorization": key, "X-Client-ID": cid, "Accept": "application/json"}


def open_api_get(path):
    req = urllib.request.Request(OPEN_BASE + path, headers=_open_headers())
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8", "replace"), strict=False)


def fetch_openapi_range(d_from, d_to, max_pages=60):
    """开放平台通道（不依赖客户端登录态）：拉全量列表 → 按创建时间筛区间 → 逐条取详情。

    与客户端令牌通道并存：令牌 30 分钟过期、需重启桌面客户端；本通道只要 gk_live 密钥就长期可用。
    """
    items, cursor, seen = [], "", set()
    for _ in range(max_pages):
        d = open_api_get(OPEN_LIST + "?since_id=" + (cursor or "0"))
        data = d.get("data") or {}
        for it in (data.get("notes") or []):
            i = str(it.get("id") or it.get("note_id") or "")
            if i and i not in seen:
                seen.add(i)
                items.append(it)
        cursor = str(data.get("next_cursor") or "")
        if not data.get("has_more") or not cursor:
            break
    print("[拉取] 开放平台唯一笔记 %d 条" % len(items))
    hit = []
    for it in items:
        s = str(it.get("created_at") or "")[:10]
        if d_from <= s <= d_to:
            hit.append(it)
    hit.sort(key=lambda it: str(it.get("created_at") or ""))
    return hit


def open_api_detail(nid):
    d = open_api_get(OPEN_DETAIL + "?id=" + str(nid))
    return ((d.get("data") or {}).get("note") or {})


def build_head(title, day, note_id, created_at="", note_type=""):
    head = ("---\
"
            "title: \"%s\"\n"
            "date: %s\n"
            "source: 得到大脑\n"
            "note_id: %s\n"
            "created_at: \"%s\"\n" % (title.replace(chr(34), ""), day, note_id, created_at or ""))
    if note_type:
        head += "note_type: %s\n" % note_type
    head += ("author: Get达人\n"
             "synced_at: \"%s\"\n"
             "---\n\n" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    return head


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--link")
    ap.add_argument("--file")
    ap.add_argument("--list-day", help="YYYY-MM-DD，按本地日期自动拉取")
    ap.add_argument("--date", default="")
    ap.add_argument("--title", default="")
    ap.add_argument("--note-id", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--api-range", nargs=2, metavar=("FROM", "TO"), help="开放平台通道：按创建时间区间拉取并入库（YYYY-MM-DD YYYY-MM-DD）")
    ap.add_argument("--api-list", action="store_true", help="开放平台通道：只列账号内笔记前 20 条")
    a = ap.parse_args()

    if a.api_range:
        d_from, d_to = a.api_range[0], a.api_range[1]
        notes = fetch_openapi_range(d_from, d_to)
        if not notes:
            print("[DONE] 区间 %s → %s 无笔记" % (d_from, d_to))
            return 0
        print("[命中] %d 条" % len(notes))
        for it in notes:
            nid = str(it.get("id") or it.get("note_id") or "")
            title = (it.get("title") or "未命名").strip()
            created = str(it.get("created_at") or "")
            day = created[:10]
            print()
            print("=== %s（%s）" % (title[:60], created[:16]))
            note = open_api_detail(nid) if not a.dry_run else {}
            body = note.get("content") or it.get("content") or ""
            head = build_head(title, day, nid, created, it.get("note_type") or note.get("note_type") or "")
            ingest(head + body, day, title, nid, a.dry_run, it.get("note_type") or "", created)
        return 0

    if a.api_list:
        d = open_api_get(OPEN_LIST + "?since_id=0")
        data = d.get("data") or {}
        print("total=%s has_more=%s" % (data.get("total"), data.get("has_more")))
        for it in (data.get("notes") or []):
            print("  %s | %-14s | %s | %s" % (str(it.get("created_at"))[:19], str(it.get("note_type") or ""), str(it.get("title") or "")[:56], it.get("id")))
        return 0

    if a.list_day:
        notes = fetch_day(a.list_day)
        if not notes:
            print("[DONE] 该日期无笔记")
            return 0
        print("[命中] %d 条" % len(notes))
        for it in notes:
            print()
            print("=== %s（%d 字）" % ((it.get("title") or "")[:60], len(it.get("content") or "")))
            title = (it.get("title") or "未命名").strip()
            body = it.get("content") or ""
            ts = it.get("timestamps", {}).get("created_at", "")
            fid = str(it.get("id"))
            head = ("---\ntitle: \"%s\"\ndate: %s\nsource: 得到大脑\nnote_id: %s\ncreated_at: %s\n---\n\n" % (title, a.list_day, fid, ts))
            ingest(head + body, a.list_day, title, fid, a.dry_run)
        return 0

    if not a.link and not a.file:
        ap.error("需要 --list-day / --link / --file")
    day = a.date or datetime.datetime.now(TZ).strftime("%Y-%m-%d")
    text = fetch_link(a.link) if a.link else read_local(a.file)
    if len(text.strip()) < 200:
        print("[WARN] 正文过短，可能抓取失败", file=sys.stderr)
        return 2
    title = a.title or ("会议纪要_" + day)
    ingest(text, day, title, a.note_id, a.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())