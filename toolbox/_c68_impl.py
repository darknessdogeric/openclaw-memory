# -*- coding: utf-8 -*-
"""C68 实现：.tmp 一次性脚本删除须登记

背景（2026-12-06 教训）：
清理 .tmp 时对顶层 *.py 执行整批删除，1112 个一次性脚本消失。
其中 23 个被 KB 或记忆正文引用（如 build_guoyan_model_xlsx.py、
scan_quote_bug.py、md2docx_cn.py 等），且 .tmp 被 .gitignore 排除、
备份快照不含 .tmp，无法从任何备份回滚。
已确认：toolbox/ 与 skills/ 下的活代码无 .tmp/*.py 依赖，
已交付成果物（国堰测算表、分阶段方案等）本身完好。

规则：
1) 清理 .tmp 只能移动到 .tmp/_archive，不得删除；
2) 删除任何被 KB/记忆引用的脚本，必须先登记到
   .tmp/_archive_脚本删除登记.md；
3) 本断言据此检查：被引用但不在位、且未登记的脚本即为失败。
"""
import os
import re
import io
import time

TITLE = ".tmp 脚本被引用即须在位，删除须登记"

RULE = (
    "2026-12-06：清理 .tmp 时整批删除顶层 *.py，1112 个一次性脚本消失，"
    "其中 23 个被 KB/记忆正文引用；.tmp 被 .gitignore 排除、备份快照不含 .tmp，"
    "无法回滚。规则：清理只移动到 .tmp/_archive；"
    "删除被引用脚本必须先登记到 .tmp/_archive_脚本删除登记.md"
)

REF = re.compile(r"[.\\]tmp[\\/]+([A-Za-z0-9_\u4e00-\u9fff\-]+\.py)")
REG_NAME = "_archive_脚本删除登记.md"


def check(ROOT):
    tmp = os.path.join(ROOT, ".tmp")
    reg = os.path.join(tmp, REG_NAME)
    reg_txt = ""
    if os.path.exists(reg):
        reg_txt = io.open(reg, encoding="utf-8", errors="replace").read()

    refs = {}
    t0 = time.time()
    for base in (os.path.join(ROOT, "anyi-ops-kb"), os.path.join(ROOT, "memory")):
        if not os.path.isdir(base):
            continue
        for dp, ds, fs in os.walk(base):
            ds[:] = [d for d in ds if d not in (".git", "__pycache__")]
            for f in fs:
                if not f.lower().endswith((".md", ".txt")):
                    continue
                fp = os.path.join(dp, f)
                try:
                    if os.path.getsize(fp) > 3 * 1024 * 1024:
                        continue
                    t = io.open(fp, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                for m in REF.findall(t):
                    refs[m] = refs.get(m, 0) + 1
            if time.time() - t0 > 40:
                break
        if time.time() - t0 > 40:
            break

    missing = []
    for n in sorted(refs):
        if os.path.exists(os.path.join(tmp, n)):
            continue
        if n in reg_txt:
            continue
        missing.append(n)

    if missing:
        return (False,
                "被引用但已消失且未登记的 .tmp 脚本 %d 个: %s"
                % (len(missing), ", ".join(missing[:4])),
                missing[:6])
    return (True,
            "被引用的 .tmp 脚本 %d 个，全部在位或已在删除登记中" % len(refs),
            [])
