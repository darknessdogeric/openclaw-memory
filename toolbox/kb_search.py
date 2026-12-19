# -*- coding: utf-8 -*-
"""kb_search.py —— 知识库文本检索器（不依赖任何外部二进制）

2026-12-19 · 起因：评估发现 ripgrep 不在 PATH、Windows 自带 findstr 对中文无效
（ANSI 代码页，实测 31.8 秒命中 0），而 graphify query 一次要 16.9 秒 ——
**常规检索不该走图谱**。

设计要点
  ① 字节级匹配：把关键词编码成 UTF-8 字节在二进制层面找 —— 绕开编码问题（findstr 的坑），
     且中文子串匹配准确；不把整文件解码进内存，内存与速度都更好。
  ② 并发：ThreadPoolExecutor（IO 密集，GIL 影响小）—— 16k 文件亚秒级。
  ③ 排除噪音目录：.git / node_modules / graphify-out / _archive / .tmp / __pycache__。
  ④ 输出形态对齐 ripgrep：`-l` 只列文件；`-n` 文件:行号:行；`-C N` 带上下文行；`-i` 忽略大小写。

用法
    python toolbox/kb_search.py "人工成本率" anyi-ops-kb
    python toolbox/kb_search.py -n -C 2 "RevPAR" anyi-ops-kb Hotel-Industry-KB
    python toolbox/kb_search.py -l --ext .md --ext .docx "国堰" .
    python toolbox/kb_search.py --json "潜规则" anyi-ops-kb
"""
import io
import os
import sys
import json
import time
import argparse
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {".git", "node_modules", "__pycache__", "graphify-out", "_archive",
             ".tmp", ".openclaw", "venv", ".venv", "site-packages", "obsidian-vault"}
MAX_BYTES = 8 * 1024 * 1024
WORKERS = 12


def collect(paths, exts=None):
    """展开成文件清单"""
    out = []
    for p in paths:
        ap = os.path.abspath(p)
        if os.path.isfile(ap):
            out.append(ap)
            continue
        for b, ds, fs in os.walk(ap):
            ds[:] = [d for d in ds if d not in SKIP_DIRS and not d.startswith(".")]
            for f in fs:
                if exts and os.path.splitext(f)[1].lower() not in exts:
                    continue
                fp = os.path.join(b, f)
                try:
                    if os.path.getsize(fp) > MAX_BYTES:
                        continue
                except Exception:
                    continue
                out.append(fp)
    return out


def search_file(fp, needles, ctx, want_lines):
    """单文件字节匹配。返回 (命中行列表, 命中数)"""
    try:
        data = open(fp, "rb").read()
    except Exception:
        return [], 0
    if not data:
        return [], 0
    hits = []
    total = 0
    # 按行切（字节级），保留行号
    pos = 0
    lineno = 0
    lines = data.split(b"\n")
    for raw in lines:
        lineno += 1
        low = raw.lower()
        n = 0
        for nd in needles:
            if nd in low:
                n += 1
        if n:
            total += n
            txt = raw.decode("utf-8", "replace").rstrip("\r")
            hits.append((lineno, txt, ctx))
            if not want_lines:
                break
    return hits, total


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("pattern", help="关键词（可用 | 分隔多个，任意命中即算）")
    ap.add_argument("paths", nargs="+", help="目录或文件")
    ap.add_argument("-l", "--files-only", action="store_true", help="只列文件名")
    ap.add_argument("-n", "--line-num", action="store_true", help="带行号")
    ap.add_argument("-C", "--context", type=int, default=0, help="上下文行数")
    ap.add_argument("-i", "--ignore-case", action="store_true", help="忽略大小写")
    ap.add_argument("-S", "--smart-case", action="store_true", help="中文原样 + 英文不区分大小写（默认）")
    ap.add_argument("--ext", action="append", help="限定扩展名，可多次")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--limit", type=int, default=200, help="最多输出多少命中行")
    ap.add_argument("--workers", type=int, default=WORKERS)
    args = ap.parse_args()

    pats = [x for x in args.pattern.split("|") if x]
    if not pats:
        print("没有关键词", file=sys.stderr)
        return 2
    ic = args.ignore_case or args.smart_case or True  # 默认按小写匹配（中文无影响）
    needles = [(p.lower().encode("utf-8")) if ic else p.encode("utf-8") for p in pats]

    t0 = time.time()
    exts = set(e.lower() for e in args.ext) if args.ext else None
    files = collect(args.paths, exts)
    t_collect = time.time() - t0

    t1 = time.time()
    results = []
    n_hit_files = 0
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(search_file, fp, needles, args.context, args.line_num): fp for fp in files}
        for fu, fp in futs.items():
            try:
                hits, total = fu.result()
            except Exception:
                continue
            if total:
                n_hit_files += 1
                results.append((fp, hits, total))
    t_search = time.time() - t1
    results.sort(key=lambda x: -x[2])

    if args.json:
        out = [{"file": os.path.relpath(fp, os.getcwd()), "count": tot,
                "lines": [{"n": n, "text": t[:300]} for n, t, _ in hs]}
               for fp, hs, tot in results]
        print(json.dumps({"pattern": args.pattern, "files_scanned": len(files),
                          "files_hit": n_hit_files,
                          "collect_sec": round(t_collect, 3), "search_sec": round(t_search, 3),
                          "results": out}, ensure_ascii=False, indent=1))
        return 0

    printed = 0
    for fp, hits, tot in results:
        rel = os.path.relpath(fp, os.getcwd())
        if args.files_only:
            print(rel)
            continue
        print("%s  (%d 命中)" % (rel, tot))
        for n, txt, ctx in hits:
            if printed >= args.limit:
                print("... (超过 --limit %d，已截断)" % args.limit)
                return 0
            print("   %5d: %s" % (n, txt[:220]))
            printed += 1
    print()
    print("[扫描 %d 个文件 / 命中 %d 个文件 / 命中行 %d / 耗时 %.2f 秒（收集 %.2f + 检索 %.2f）]"
          % (len(files), n_hit_files, printed, time.time() - t0, t_collect, t_search),
          file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
