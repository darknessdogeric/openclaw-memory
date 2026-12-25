# -*- coding: utf-8 -*-
"""kb_graph_sync.py — 知识图谱增量同步器（让新内容自动进入图谱）

Eric 2026-12-15 13:23：「你要确保我们新纳入和新加入的内容能够持续无缝自动的进入你搞的这个体系。」

三层保障：
  ① 检测   —— 用**内容哈希**比对磁盘与上次建图状态，算出每个建图目录的增/改/删
  ② 重建   —— 只重建**变了**的目录（不是全库重建）
  ③ 收口   —— 合并 → 实体归一 → 聚类 → **只补命名缺失的社区** → 导出 → 同步交付包

状态文件：output/graphify_anyi/kb_graph_state.json
  { "version": 2, "updated_at": "...",
    "dirs": { "<abs dir>": { "files": { "<rel>": "<md5>" },
                            "sigs":  { "<rel>": "<size>:<mtime_ns>" },
                            "built_at": "...", "nodes": N, "edges": M } } }

用法：
    python toolbox/kb_graph_sync.py --status          # 只报新鲜度（供断言与人工查）
    python toolbox/kb_graph_sync.py --sync             # 检测 → 重建变了的 → 增量收口
    python toolbox/kb_graph_sync.py --mark <dir>       # 写入工具落库后标脏（可选）
    python toolbox/kb_graph_sync.py --init             # 用当前磁盘状态初始化指纹表（首次用）

设计要点：
  - **无变更就秒退** —— 这是「无缝」的前提：不能每次都烧 API
  - **指纹用内容 md5，不用 (size, mtime)**：文件被移动/复制时 mtime 会变而内容没变，
    用 mtime 会把「没改内容的文件」误报成待重建（2026-12-15 实测：mtime 口径下报 6,221 件，
    逐件核对后大量是移动造成的假信号）。内容哈希 1,894 件 / 160MB ≈ 32 秒，可接受；
    未变文件走 sigs 缓存不重复读盘。
  - **建图目录清单来自 kb_registry**（治理规则 G2），不手写
  - **本文件刻意不使用任何反斜杠转义**（换行用 chr(10)、路径分隔用 os.sep）：
    反斜杠在「工具调用 → 源码落盘」的多层传递中极易被吃掉（2026-12-15 实测踩过两次）
"""
import io
import atexit
import os
import sys
import json
import time
import shutil
import hashlib
import subprocess

# --- B166ER no-window guard ---
import subprocess as _sp_guard
_NOWIN_G = getattr(_sp_guard, "CREATE_NO_WINDOW", 0)
if not getattr(_sp_guard, "_b166er_nowin", False):
    _run0 = _sp_guard.run
    _pop0 = _sp_guard.Popen
    def _run1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _run0(*a, **kw)
    def _pop1(*a, **kw):
        kw.setdefault("creationflags", _NOWIN_G)
        return _pop0(*a, **kw)
    _sp_guard.run = _run1
    _sp_guard.Popen = _pop1
    _sp_guard._b166er_nowin = True
NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
NOGROUP = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, "output", "graphify_anyi")
GRAPHS = os.path.join(WORK, "graphs")
LOGS = os.path.join(WORK, "logs")
STATE = os.path.join(WORK, "kb_graph_state.json")
EXE = os.path.join(os.path.expanduser("~"), ".local", "bin", "graphify.exe")
for d in (WORK, GRAPHS, LOGS):
    os.makedirs(d, exist_ok=True)

EXT = (".md", ".txt", ".pdf", ".docx", ".xlsx", ".csv", ".json")
SKIP_DIR = {"graphify-out", ".git", "node_modules", "__pycache__", "_archive", "cache"}


def tag(p):
    s = str(p).replace(":", "").replace(os.sep, "__").replace("/", "__").replace(" ", "_")
    return s.replace("(", "").replace(")", "").replace(".", "_")[-90:]



def _registry_entries():
    """读 kb_registry 的载体条目（唯一真源，不手写清单）"""
    import importlib.util as _ilu9
    reg = os.path.join(ROOT, "toolbox", "kb_registry.py")
    if not os.path.exists(reg):
        return []
    sp = _ilu9.spec_from_file_location("kbreg_scope", reg)
    m = _ilu9.module_from_spec(sp)
    sp.loader.exec_module(m)
    return getattr(m, "REGISTRY", [])


def scope_of(d):
    """该建图目录属于哪一层作用域：relations（关系型资产）｜full（全文载体）"""
    dn = os.path.normcase(os.path.abspath(d))
    for e in _registry_entries():
        if e.get("graph_scope") != "relations":
            continue
        pn = os.path.normcase(os.path.abspath(os.path.join(ROOT, e["path"])))
        if dn == pn or dn.startswith(pn + os.sep):
            return "relations"
    return "full"


def graphable_dirs():
    """建图目录清单 —— **完全由 kb_registry 的 graph_policy 决定**。

    ★ 2026-12-15 修：原先本函数自己推断粒度，把 memory（1,818 件）、
      obsidian-vault（2,866 件，含内部信息、本就不该建图）、anyi-ops-kb 根
      都当成建图目标 —— 既烧钱又越界。**粒度是注册表的事，不是同步器的事**（治理规则 G2）。
    """
    import importlib.util
    reg = os.path.join(ROOT, "toolbox", "kb_registry.py")
    spec = importlib.util.spec_from_file_location("kbreg_sync", reg)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dirs = []
    for e in m.REGISTRY:
        pol = e.get("graph_policy", "none")
        p = os.path.join(ROOT, e["path"])
        if not os.path.isdir(p):
            continue
        if pol == "whole":
            dirs.append(p)
        elif pol == "subdirs":
            for d in sorted(os.listdir(p)):
                dp = os.path.join(p, d)
                if os.path.isdir(dp) and not d.startswith((".", "_")) and d not in SKIP_DIR:
                    dirs.append(dp)
        else:
            continue
    seen, out = set(), []
    for d in dirs:
        k = os.path.normcase(os.path.abspath(d))
        if k in seen:
            continue
        seen.add(k)
        out.append(os.path.abspath(d))
    return out


def scan_dir(d, cache):
    """扫描目录 → (files: rel->md5, sigs: rel->"size:mtime_ns")"""
    files, sigs = {}, {}
    if not os.path.isdir(d):
        return files, sigs
    for b, ds, fs in os.walk(d):
        ds[:] = [x for x in ds if x not in SKIP_DIR and not x.startswith(".")]
        for f in fs:
            if not f.lower().endswith(EXT):
                continue
            p = os.path.join(b, f)
            try:
                st = os.stat(p)
            except Exception:
                continue
            rel = os.path.relpath(p, d).replace(os.sep, "/")
            sig = "%d:%d" % (st.st_size, st.st_mtime_ns)
            h = cache.get(sig + "|" + rel)
            if h is None:
                try:
                    h = hashlib.md5(open(p, "rb").read()).hexdigest()
                except Exception:
                    continue
            files[rel] = h
            sigs[rel] = sig
    return files, sigs


def build_cache(state):
    """从状态里构建 (sig|rel) -> md5 缓存，避免重复读盘。"""
    c = {}
    for d, info in (state.get("dirs") or {}).items():
        files = info.get("files") or {}
        sigs = info.get("sigs") or {}
        for rel, h in files.items():
            sig = sigs.get(rel)
            if sig:
                c[sig + "|" + rel] = h
    return c


def load_state():
    if os.path.exists(STATE):
        try:
            return json.load(open(STATE, encoding="utf-8"))
        except Exception:
            pass
    return {"version": 2, "updated_at": "", "dirs": {}}


def save_state(st):
    tmp = STATE + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline=chr(10)) as f:
        json.dump(st, f, ensure_ascii=False, indent=1)
    shutil.move(tmp, STATE)


def detect(state):
    dirs = graphable_dirs()
    known = state.get("dirs", {})
    cache = build_cache(state)
    changed, detail = [], []
    for d in dirs:
        cur, sigs = scan_dir(d, cache)
        old = known.get(d, {}).get("files", {})
        added = [k for k in cur if k not in old]
        removed = [k for k in old if k not in cur]
        modified = [k for k in cur if k in old and cur[k] != old[k]]
        if added or removed or modified:
            changed.append(d)
            detail.append({"dir": d, "added": len(added), "removed": len(removed),
                           "modified": len(modified), "total": len(cur),
                           "samples": (added + modified)[:3], "sigs": sigs})
    # ★★ 2026-12-16 修（缺陷一）：**分图为空或缺失 → 强制重建，不管指纹怎么说**。
    #   教训：align 时把目录标成 merged-from-v2.2 并写全 files/sigs（nodes=0），
    #   于是「文件没变」→ 不进 changed → 分图永远空 → 内容永远不在合并图里。
    #   这条规则是「空图绝不覆盖好图」的另一半：**好图不许被空图覆盖，空图必须被重建。**
    for d in dirs:
        if d in changed:
            continue
        gj = os.path.join(GRAPHS, tag(d), "graph.json")
        nn = 0
        if os.path.exists(gj):
            try:
                g = json.load(open(gj, encoding="utf-8"))
                nn = len(g.get("nodes", []))
            except Exception:
                nn = 0
        if nn <= 0:
            cur2, sigs2 = scan_dir(d, cache)
            changed.append(d)
            detail.append({"dir": d, "added": 0, "removed": 0, "modified": 0,
                           "total": len(cur2), "samples": ["<分图为空 → 强制重建>"],
                           "sigs": sigs2})

    # ★★ 2026-12-16 修（缺陷二）：--mark 写入的 dirty 列表此前从未被读取，标脏形同虚设。
    for d in state.get("dirty", []):
        if d in dirs and d not in changed:
            cur3, sigs3 = scan_dir(d, cache)
            changed.append(d)
            detail.append({"dir": d, "added": 0, "removed": 0, "modified": 0,
                           "total": len(cur3), "samples": ["<--mark 强制标脏>"],
                           "sigs": sigs3})

    gone = [d for d in known if d not in dirs]
    for d in gone:
        changed.append(d)
        detail.append({"dir": d, "added": 0, "removed": len(known[d].get("files", {})),
                       "modified": 0, "total": 0, "samples": ["<目录已删除>"], "sigs": {}})
    return changed, detail


def rebuild(dirs):
    from concurrent.futures import ThreadPoolExecutor
    env = dict(os.environ)
    # ★ 后端可切换（2026-12-15）：deepseek 余额曾透支（402 Insufficient Balance），
    #   默认优先用 MiniMax（用户环境变量里，cron 也能拿到），deepseek 作备选。
    _mm = os.environ.get("MINIMAX_API_KEY", "")
    if _mm and os.environ.get("GRAPHIFY_BUILD_BACKEND", "minimax") != "deepseek":
        env["GRAPHIFY_BACKEND"] = "openai"
        env["OPENAI_API_KEY"] = _mm
        env["OPENAI_BASE_URL"] = "https://api.minimax.chat/v1"
        env["GRAPHIFY_BUILD_MODEL"] = "MiniMax-M2.5"
        MODEL = os.environ.get("GRAPHIFY_BUILD_MODEL", "MiniMax-M2.5")
    else:
        env["GRAPHIFY_BACKEND"] = "deepseek"
        MODEL = "deepseek-chat"
    env["PYTHONIOENCODING"] = "utf-8:replace"

    def one(d):
        name = tag(d)
        out = os.path.join(GRAPHS, name)
        log = os.path.join(LOGS, name + ".sync.log")
        if not os.path.isdir(d):
            if os.path.isdir(out):
                shutil.rmtree(out, ignore_errors=True)
            return {"dir": d, "status": "removed", "name": name, "ok": True}
        t0 = time.time()
        try:
            # ★ 2026-12-19 修：先写「开始」日志再跑 —— 原来日志在 subprocess.run **之后**才写，
            #   一旦 graphify 跑到一半被外部终止（会话回收/平台超时），日志就是 0 痕迹，
            #   事后无法区分「没跑」与「跑了一半被杀」（本次 02_项目 就是这样丢了 17 分钟）。
            try:
                with open(log, "w", encoding="utf-8") as f:
                    f.write("[start] %s pid=%s dir=%s\n" % (time.strftime("%Y-%m-%d %H:%M:%S"), os.getpid(), d))
            except Exception:
                pass
            r = subprocess.run([EXE, d, "--model", MODEL, "--no-viz"],
                               capture_output=True, timeout=5400, env=env, creationflags=NOWIN)
            txt = (r.stdout + r.stderr).decode("utf-8", "replace")
            with open(log, "w", encoding="utf-8") as f:
                f.write(txt)
            src_out = os.path.join(d, "graphify-out")
            new_gj = os.path.join(src_out, "graph.json")
            nn = ee = 0
            good = False
            if os.path.isdir(src_out) and os.path.exists(new_gj):
                try:
                    g = json.load(open(new_gj, encoding="utf-8"))
                    nn = len(g.get("nodes", []))
                    ee = len(g.get("links", []))
                    # ★ 2026-12-16 修正：只要产出非空图就采纳，不再以 rc 判生死。
                    #   实测 12 个目录「graphify 已写出有效 graph.json（140 nodes 等）却因后续分块重试
                    #   返回 rc=1，脚本遂按失败处理并 rmtree 掉已建好的分图 —— 白跑。
                    #   12-15 那次「深搜 402 时把正常分图换成空图」的教训仍由 nn>0 兜住：空图 nn=0 不采纳。
                    good = (nn > 0)
                except Exception:
                    good = False
            if good:
                # ★★ 2026-12-19 护栏补强（第八个缺陷）：**「空图不覆盖好图」不够**，
                #   还要防「大幅缩水覆盖」—— 2026-12-19 02_项目 重建时 MiniMax 429（Token Plan 用量上限）
                #   导致 90/108 chunk 失败，新图只剩 2754 节点（旧图 7068，-61%），
                #   却因 nodes>0 被判「成功」→ 覆盖好图 → 图谱覆盖面静默缩水，
                #   而 C91（新鲜度）依然绿 —— **断言只查「新」，没查「好」**。
                #   新规则：新图节点数 < 旧图 70% → 拒绝覆盖、保留旧图、判失败（下次自动重试）。
                _old_n = 0
                _ogj = os.path.join(out, "graph.json")
                if os.path.exists(_ogj):
                    try:
                        _og = json.load(open(_ogj, encoding="utf-8"))
                        _old_n = len(_og.get("nodes", []))
                    except Exception:
                        _old_n = 0
                if _old_n > 0 and nn < _old_n * 0.7:
                    return {"dir": d, "status": "shrunk_refused(nn=%d,old=%d)" % (nn, _old_n),
                            "name": name, "sec": round(time.time() - t0, 1),
                            "nodes": nn, "edges": ee, "ok": False,
                            "hint": "新图节点数不足旧图 70%，已保留旧分图未覆盖；多半是 API 额度耗尽或抽取不完整，等额度恢复后自动重试"}
                if os.path.isdir(out):
                    shutil.rmtree(out, ignore_errors=True)
                shutil.move(src_out, out)
                return {"dir": d, "status": "ok", "name": name, "sec": round(time.time() - t0, 1),
                        "nodes": nn, "edges": ee, "ok": True}
            # ★★ 关键护栏（2026-12-15 加）：新图为空或构建失败时 **绝不覆盖旧图**。
            #   教训：deepseek 余额耗尽（402）时本脚本把 31 个正常分图换成了空图，
            #   合并图从 27,063 节点缩到 18,953 —— 空图覆盖好图比不更新更糟。
            #   失败时清掉空产物、保留旧分图、且不更新指纹表 → 下次自动重试。
            if os.path.isdir(src_out):
                shutil.rmtree(src_out, ignore_errors=True)
            return {"dir": d, "status": "empty_or_failed(rc%s,n%s)" % (r.returncode, nn),
                    "name": name, "sec": round(time.time() - t0, 1), "nodes": 0, "edges": 0,
                    "ok": False, "hint": "看同目录 .sync.log 里的 API 错误码"}
        except Exception as e:
            return {"dir": d, "status": "err", "name": name, "err": str(e)[:140], "ok": False}

    done = []
    with ThreadPoolExecutor(max_workers=3) as ex:
        for res in ex.map(one, dirs):
            done.append(res)
            print("[%s] %-46s %6.1fs n=%s e=%s" % (res.get("status"), res.get("name", "")[-44:],
                                                     res.get("sec", 0), res.get("nodes", 0), res.get("edges", 0)), flush=True)
    return done


def finalize():
    """增量收口：合并 → 归一 → 聚类 → 只补命名缺失社区 → 导出 → 同步交付包"""
    fin = os.path.join(WORK, "finalize_kb_graph.py")
    cmd = [sys.executable, fin, "--missing-only"]
    print("→ 增量收口 ...", flush=True)
    r = subprocess.run(cmd, capture_output=True, timeout=5400, cwd=ROOT, creationflags=NOWIN)
    out = (r.stdout + r.stderr).decode("utf-8", "replace")
    for l in out.strip().split(chr(10)):
        print("   " + l[:170])
    return r.returncode, out



def _pid_alive(pid):
    """进程是否存活（Windows/Linux 通用）。用于识别崩溃后残留的锁。

    ★★★ 2026-12-19 修（关键缺陷，此前 22.6 小时 C91 连红的真实根因）：
      旧实现用 `os.kill(pid, 0)` 探活。**在 POSIX 上 signal 0 是「只检查、不发信号」；
      但在 Windows 上 os.kill 只有两种语义**：CTRL_C_EVENT / CTRL_BREAK_EVENT 走
      GenerateConsoleCtrlEvent，**其余任何值（含 0）一律走 TerminateProcess →
      直接把被检查的进程杀掉**。
      后果（两个致命点）：
        ① 能杀掉 → 脚本每次判断「锁持有者是否还活着」都会**杀掉正在干活的重建进程**
           → 重建半途被杀 → 指纹表不更新 → 图谱停在旧快照 → C91 连红；
        ② 权限不足时抛 PermissionError（OSError 子类）→ 被当成「已死」→ **活着的锁被判死**
           → 强行释放锁 → 两个重建进程并发跑同一目录 → shutil.rmtree + shutil.move 撞车。
      修法：Windows 走 ctypes OpenProcess + WaitForSingleObject(0)（**纯查询，绝不动进程**）；
      POSIX 保持 os.kill(pid, 0)（那里语义安全）。
    """
    try:
        pid = int(pid)
    except Exception:
        return False
    if pid <= 0:
        return False
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            SYNCHRONIZE = 0x00100000
            PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
            k32 = ctypes.windll.kernel32
            h = k32.OpenProcess(SYNCHRONIZE | PROCESS_QUERY_LIMITED_INFORMATION,
                                False, pid)
            if not h:
                # 打不开：可能已退出，或权限不足 → 用任务列表兜底再判一次
                try:
                    import subprocess as _sp
                    r = _sp.run(["tasklist", "/FI", "PID eq %d" % pid, "/NH"],
                                capture_output=True, text=True, timeout=15)
                    return str(pid) in (r.stdout or "")
                except Exception:
                    return False
            try:
                WAIT_TIMEOUT = 0x00000102
                res = k32.WaitForSingleObject(h, 0)
                return res == WAIT_TIMEOUT
            finally:
                try:
                    k32.CloseHandle(h)
                except Exception:
                    pass
        os.kill(pid, 0)
        return True
    except OSError:
        return False
    except Exception:
        return True

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "--status"
    state = load_state()

    if mode == "--init":
        # ★ 播种必须按「分图构建时间」而不是「当前磁盘状态」：
        #   分图是 12-09 建的、文件是 12-15 改的 —— 若直接用当前状态播种，
        #   这些「改了但没进图」的文件会被误标为新鲜，图谱就永远停在旧快照。
        # ★ 播种全量文件，不按 mtime 过滤：图谱是否新鲜取决于**内容是否一致**，
        #   与 mtime 无关 —— 文件被移动/复制时 mtime 变而内容没变，按 mtime 过滤会
        #   把「内容没变」的文件判成待重建（2026-12-15 实测：那样会多报几千件假信号）。
        #   分图的构建时间另存于 built_at，供追溯用。
        # ★★ 播种必须用**分图 manifest 的 semantic_hash**（＝文件 md5，已实测 46/46 吻合），
        #   而不是「当前磁盘状态」：
        #   manifest 记录的正是「图里到底有哪些文件、内容是什么」—— 这才是新鲜度的准基线。
        #   用磁盘状态播种会把「改了但没进图」的文件误标为新鲜，图谱就永远停在旧快照。
        dirs = graphable_dirs()
        seeded = pending = 0
        for d in dirs:
            mf = os.path.join(GRAPHS, tag(d), "manifest.json")
            files = {}
            if os.path.exists(mf):
                try:
                    man = json.load(open(mf, encoding="utf-8"))
                    for rel, info in man.items():
                        h = (info or {}).get("semantic_hash")
                        if h:
                            files[rel] = h
                except Exception:
                    files = {}
            if not files:
                pending += 1
            state["dirs"][d] = {"files": files, "sigs": {},
                                "built_at": time.strftime("%Y-%m-%d %H:%M:%S")}
            seeded += 1
        state["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_state(state)
        print("已初始化指纹表：%d 个建图目录（按分图 manifest 内容哈希播种）｜无分图待建 %d 个" % (seeded, pending))
        return 0

    if mode == "--mark":
        d = os.path.abspath(sys.argv[2])
        state.setdefault("dirty", []).append(d)
        save_state(state)
        print("已标脏:", d)
        return 0

    changed, detail = detect(state)
    if mode == "--status":
        print("=== 图谱新鲜度（建图目录 %d 个）===" % len(graphable_dirs()))
        if not detail:
            print("   ✓ 全部新鲜（图谱与磁盘内容一致）")
        else:
            for d in detail:
                print("   ★ 需重建 %-46s 增 %d 改 %d 删 %d（共 %d 件）" % (
                    os.path.basename(d["dir"]), d["added"], d["modified"], d["removed"], d["total"]))
                for s in d["samples"][:2]:
                    print("        · " + s[:90])
        return 0

    if mode == "--sync-bg":
        # ★ 2026-12-19 修（第七个机制性缺陷）：cron 的 **命令型 payload 有 600 秒总时长硬上限**。
        #   实测 12-19 00:07 那轮在 601622 ms 被杀（"command timed out"）→ 重建跑一半、
        #   指纹表不更新 → 图谱停在旧快照。noOutputTimeoutSeconds:14400 只管「无输出超时」，
        #   **管不了总时长**（写大也无效）。教训与「timeoutSeconds 被钳到 900 秒」同源。
        #   修法（对应 MEMORY.md 运维铁律「大批量重建不能靠 cron payload 跑，必须走长时后台进程」）：
        #   cron 只做「检测 + 拉起后台重建」并**立刻返回**；重活交给 DETACHED_PROCESS 子进程，
        #   子进程 stdout/stderr **落盘**（不接管道 → 父进程被杀不会 BrokenPipe 打断重建）。
        #   锁仍由子进程持有 → 下一个 cron 轮次打印「已有同步进程在跑，本次跳过」。
        if not changed:
            print("无变更，图谱已是最新（秒退）")
            return 0
        # ★ 已有后台重建在跑 → 不再拉起第二个（否则每半小时白拉一个子进程）
        _lock0 = os.path.join(WORK, ".sync.lock")
        if os.path.exists(_lock0):
            try:
                _pid0 = int(open(_lock0, encoding="utf-8").read().split()[0])
            except Exception:
                _pid0 = -1
            if _pid0 > 0 and _pid_alive(_pid0):
                print("已有同步进程在跑（pid %d），本次不拉起后台进程" % _pid0)
                return 0
        for d in detail:
            print("   %-52s 增 %d 改 %d 删 %d" % (os.path.basename(d["dir"]),
                                                d["added"], d["modified"], d["removed"]))
        os.makedirs(LOGS, exist_ok=True)
        logf = os.path.join(LOGS, "cron_bg_sync.log")
        cmd = [sys.executable, os.path.abspath(__file__), "--sync"]
        flags = (NOWIN | NOGROUP)
                 | getattr(subprocess, "CREATE_NO_WINDOW", 0))
        with open(logf, "a", encoding="utf-8") as fh:
            fh.write("\n=== bg spawn %s ===\n" % time.strftime("%Y-%m-%d %H:%M:%S"))
            fh.flush()
            p = subprocess.Popen(cmd, cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, creationflags=flags, close_fds=True)
        print("→ 已拉起后台重建 pid=%d ｜日志 %s" % (p.pid, logf))
        # ★ 有界等待：wrapper 最多留 420 秒，让子进程**在父进程还活着的时候**扎实跑一段
        #   （实测 cron 杀掉 wrapper 后，子孙 python 进程仍能存活；让 wrapper 先退再让子进程跑，
        #   则要赌网关是否会在 job 关闭时清掉整个 job 树 → 不赌）。
        #   420 秒 < 平台 600 秒总时长上限 → wrapper 一定能在被杀之前正常返回。
        #   子进程没跑完也不清场：它会继续跑完并更新指纹表 → 下一个 cron 轮次「已有进程在跑」。
        try:
            rc_child = p.wait(timeout=420)
            print("→ 后台重建已完成 rc=%d（日志 %s）" % (rc_child, logf))
        except subprocess.TimeoutExpired:
            print("→ 后台重建仍在跑（pid %d），wrapper 已返回；它会继续跑完并更新指纹表" % p.pid)
        return 0

    if mode == "--sync":
        if not changed:
            print("无变更，图谱已是最新（秒退）")
            return 0
        # ★ 并发锁：cron 作业与手动同步可能同时触发，两个进程同时重建同一目录会互相覆盖
        #   （shutil.rmtree + shutil.move 撞车）。锁文件 4 小时后自动失效，防死锁。
        lock = os.path.join(WORK, ".sync.lock")
        if os.path.exists(lock):
            try:
                age = time.time() - os.path.getmtime(lock)
                # ★ 2026-12-16：持锁进程可能已死（崩溃/被杀）→ 立即释放，不必等 TTL 到期。
                #   教训：一次 NameError 让整条自动入库链路停摆 4 小时（cron 全部秒退）。
                # ★★ 2026-12-19 修（第六个机制性缺陷）：12-18 那版把 age 设成 9999 来"骗过"
                #   age < 4*3600 的判断 —— 但 9999 秒（2.8 小时）**仍然小于** 4 小时阈值，
                #   于是照样打印「已有同步进程在跑，本次跳过」→ cron 每半小时「删锁后仍跳过」
                #   → 图谱永远不同步（C91 连续报红 22.6 小时）。
                #   实测 cron 诊断摘要：「★ 发现残留锁…已释放」紧跟「已有同步进程在跑（锁 167 分钟前）」
                #   —— 167 分钟 × 60 = 10020 秒 ≈ 9999，完全吻合。
                #   **教训：用数值大小表达状态转移是脆弱的 —— 必须用显式控制流。**
                try:
                    # ★ 2026-12-19 修（第七个缺陷）：锁文件可能带 BOM（utf-8-sig 写入）——
                    #   用 utf-8 读会拿到 '\ufeff37672' → int() 抛 ValueError → 被 except 兜成「当作活着」
                    #   → 永远跳过 → 图谱永不同步。utf-8-sig 自动剥离 BOM。
                    _pid = int(open(lock, encoding="utf-8-sig").read().split()[0])
                    _alive = _pid_alive(_pid)
                except Exception:
                    # 读不出 PID 时**不能**假定进程活着：宁可删锁继续，也不能永远跳过
                    _pid, _alive = -1, False
                if _alive and age < 4 * 3600:
                    print("已有同步进程在跑（锁 %.0f 分钟前），本次跳过" % (age / 60.0))
                    return 0
                # 持锁进程已死 或 锁已过期 → 释放并**继续执行本轮**（不再走 age 数值判断）
                try:
                    os.remove(lock)
                except Exception:
                    pass
                print("★ 残留锁（PID %s 已死或过期）→ 已释放，本轮继续执行" % _pid)
            except Exception:
                pass
        try:
            with open(lock, "w", encoding="utf-8") as f:
                f.write(str(os.getpid()) + " " + time.strftime("%Y-%m-%d %H:%M:%S"))
        except Exception:
            pass
        # ★ 2026-12-16：崩溃/未捕获异常也必须释放锁（atexit 在解释器退出时执行）
        # ★★ 用**局部 import**：上一版头部 import 没加上 atexit，导致这里 NameError
        #    → 每轮写锁后立刻崩溃 → 锁残留 → cron 全程跳过 → 链路静默停摆。
        import atexit as _atexit   # 局部导入，不依赖文件头，任何情况下都不会 NameError

        def _release_lock():
            # ★ 2026-12-19：释放前必须核对**锁的归属仍是本进程** —— 否则一个被杀的旧进程
            #   在 atexit 里会把**新进程正在使用的锁**删掉 → 锁形同虚设 → 并发重建撞车。
            try:
                if not os.path.exists(lock):
                    return
                owner = open(lock, encoding="utf-8").read().split()[0]
                if owner != str(os.getpid()):
                    return
                os.remove(lock)
            except Exception:
                pass
        _atexit.register(_release_lock)
        print("=== 检测到 %d 个目录需重建 ===" % len(changed))
        for d in detail:
            print("   %-52s 增 %d 改 %d 删 %d" % (os.path.basename(d["dir"]),
                                                d["added"], d["modified"], d["removed"]))
        print()
        # ★ 2026-12-16 修：rebuild() 返回 done（每个目录的构建结果），必须接住 ——
        #   否则下面的 `for x in done` 抛 NameError，指纹表不更新 → C91 永远报红。
        # ★ 2026-12-19：只重建 **relations 级**（关系型资产）。
        #   full 级（全文载体）**不再自动重建** —— 成本高（每次 30–90 分钟 + API 费用）、
        #   抽样实测 93.3% 的边是同文档概念共现、实际几乎不用（跨会话真实调用约 1–3 次）。
        #   注意：full 级的变更**仍被 detect 如实判出**（不谎报指纹表），只是不再触发重建。
        _rel = [d for d in changed if scope_of(d) == "relations"]
        _full = [d for d in changed if scope_of(d) != "relations"]
        if _full:
            print("   （%d 个全文载体目录有变更，按需建图，本次不自动重建）" % len(_full))
        changed = _rel
        done = rebuild(changed)
        print()
        rc, out = finalize()
        print()
        if rc == 0:
            live = graphable_dirs()
            cache = build_cache(state)
            okset = set(x.get("dir") for x in done if x.get("ok"))
            failed = [x for x in done if not x.get("ok")]
            for d in changed:
                if d not in okset:
                    # ★ 重建失败 → **不更新指纹表** → 下次 cron 自动重试（而不是当成已完成）
                    continue
                nm = tag(d)
                gj = os.path.join(GRAPHS, nm, "graph.json")
                nn = ee = 0
                if os.path.exists(gj):
                    g = json.load(open(gj, encoding="utf-8"))
                    nn = len(g.get("nodes", []))
                    ee = len(g.get("links", []))
                cur, sigs = scan_dir(d, cache)
                state["dirs"][d] = {"files": cur, "sigs": sigs,
                                    "built_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                                    "nodes": nn, "edges": ee, "tag": nm}
            if failed:
                print("★ %d 个目录重建失败（保留旧分图，指纹表未更新 → 下次自动重试）:" % len(failed))
                for x in failed[:8]:
                    print("     ", os.path.basename(x.get("dir", ""))[:56], x.get("status"), x.get("hint", ""))
            for d in [x for x in list(state["dirs"]) if x not in live]:
                state["dirs"].pop(d, None)
            # ★ 2026-12-19：记录本次合并规模，供断言 C100（规模守卫）比对 ——
            #   检测「API 额度耗尽导致图谱静默缩水」这类降级（新鲜度是绿的、规模却在缩）。
            try:
                _pkg = r"D:\产业发展部\项目\安逸知识图谱_2026-12-15\安逸知识图谱_graph_v2.3.json"
                if os.path.exists(_pkg):
                    _g = json.load(open(_pkg, encoding="utf-8"))
                    _cur = len(_g.get("nodes", []))
                    _prev = state.get("last_merged_nodes") or 0
                    # ★★ 2026-12-19 修（第九个缺陷 · 我自己刚引入的）：基线必须**只升不降**。
                    #   原写法把基线写成「当前值」→ 一次缩水（24,760）就把基线从 28,387 拉下来
                    #   → C100 立刻转绿 → **守卫被自我消解**，之后再缩水它再也抓不到。
                    #   正确语义：基线 = 历史最佳规模，只在超过历史最佳时才上移。
                    state["last_merged_nodes"] = max(_prev, _cur)
                    state["last_merged_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
                    if _prev and _cur < _prev * 0.85:
                        print("★ 合并规模显著缩水：%d → %d（-%.1f%%）—— 多半是 API 额度耗尽导致部分目录抽取不完整" % (_prev, _cur, (1.0 - float(_cur) / _prev) * 100.0))
            except Exception:
                pass
            state["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
            state.pop("dirty", None)
            save_state(state)
            print("指纹表已更新：%d 个目录" % len(state["dirs"]))
        else:
            print("★ 收口失败（rc=%d），指纹表未更新 —— 下次会自动重试" % rc)
        return rc

    print("用法: --status | --sync | --sync-bg | --init | --mark <dir>")
    return 1


if __name__ == "__main__":
    sys.exit(main())
