# -*- coding: utf-8 -*-
"""magic-scraper 安装健康体检（幂等，只读）

检查四件事：
1. venv 与 CLI 存在
2. Windows 补丁在位（否则每次 scrape 都会 rc=3）
3. CLI 可运行并报版本号
4. 状态目录位置提示（提醒别把登录态放进去）

用法：python toolbox/magic_scraper_check.py
退出码：0=全绿；1=有红项
"""
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASE = r"D:\B166ER-openclaw\tools\magic-scraper"
VENV = os.path.join(BASE, "venv")
CLI = os.path.join(VENV, "Scripts", "magic-scraper.exe")
PY = os.path.join(VENV, "Scripts", "python.exe")
PATCHED_FILES = [
    os.path.join(VENV, "Lib", "site-packages", "magic_scraper", "keychain_results.py"),
    os.path.join(BASE, "src", "magic_scraper", "keychain_results.py"),
    os.path.join(BASE, "src", "build", "lib", "magic_scraper", "keychain_results.py"),
]

fails = []


def ok(msg):
    print("[OK]   " + msg)


def bad(msg):
    fails.append(msg)
    print("[FAIL] " + msg)


def warn(msg):
    print("[WARN] " + msg)


if os.path.exists(CLI):
    ok("CLI: " + CLI)
else:
    bad("CLI 不存在: " + CLI)

for p in PATCHED_FILES:
    if not os.path.exists(p):
        warn("补丁目标缺失（跳过）: " + p)
        continue
    src = open(p, encoding="utf-8", errors="replace").read()
    if "Windows patch: st_ctime" in src:
        ok("补丁在位: " + p)
    else:
        bad("补丁缺失（scrape 会 rc=3）: " + p + "  → 跑 "
            + os.path.join(BASE, "apply_windows_fix.py"))

if os.path.exists(CLI):
    try:
        r = subprocess.run([CLI, "--version"], capture_output=True, timeout=90)
        out = (r.stdout + r.stderr).decode("utf-8", "replace").strip()
        ok("版本: " + (out.splitlines()[-1] if out else "?"))
    except Exception as exc:  # noqa: BLE001
        bad("CLI 无法执行: " + str(exc))

state = os.environ.get("MAGIC_SCRAPER_DATA_DIR") or os.path.join(
    os.environ.get("LOCALAPPDATA", ""), "magic-scraper"
)
warn("状态目录（含 cookie/会话/凭证，勿放登录态）: " + state)

print("")
print("结果: " + ("全部通过" if not fails else "有 %d 项失败" % len(fails)))
sys.exit(0 if not fails else 1)