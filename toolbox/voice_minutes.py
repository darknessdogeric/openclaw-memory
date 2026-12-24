import argparse, datetime, os, re, subprocess, sys, tempfile

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

TOOLBOX = os.path.dirname(os.path.abspath(__file__))
BIJI = os.path.join(TOOLBOX, "biji_sync.py")
LOGFILE = os.path.join(TOOLBOX, "_voice_minutes_run.log")
CANON_DIR = "D:/产业发展部/酒店调研及会议纪要"
PY = sys.executable

def main():
    ap = argparse.ArgumentParser(description="语音转写 → 会议纪要：先落原文正本，再走既有纪要同步通道入库")
    ap.add_argument("--title", required=True, help="会议名称")
    ap.add_argument("--date", default=None, help="会议日期 YYYY-MM-DD（默认今天）")
    ap.add_argument("--transcript-file", required=True, help="转写全文（txt/md）")
    ap.add_argument("--body-file", required=True, help="结构化纪要正文（md，须含 录音总结 / 待办事项 两节）")
    ap.add_argument("--source", default="语音转写", help="来源标签（默认 语音转写）")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    date = a.date or datetime.date.today().isoformat()
    transcript = open(a.transcript_file, encoding="utf-8").read().strip()
    body = open(a.body_file, encoding="utf-8").read().strip()
    NL = chr(10)
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    stem = re.sub(r"[\\/:*?\"<>|]", "", a.title).strip() or "语音会议纪要"
    ymd = date[:4] + "年" + str(int(date[5:7])) + "月" + str(int(date[8:10])) + "日"
    canon = os.path.join(CANON_DIR, stem + "-" + ymd + "-来自【" + a.source + "】.md")
    L = []
    L.append("---")
    L.append("title: " + chr(34) + a.title + chr(34))
    L.append("date: " + date)
    L.append("source: " + a.source)
    L.append("转写时间: " + now)
    L.append("---")
    L.append("")
    L.append("# " + a.title)
    L.append("")
    L.append(body)
    L.append("")
    L.append("# 原文")
    L.append("")
    L.append("> 来源：" + a.source + "（本机 faster-whisper 离线转写，未经人工校对）")
    L.append("")
    L.append(transcript)
    L.append("")
    payload = NL.join(L)
    if a.dry_run:
        print("[voice_minutes] dry-run：目标正本 " + canon)
        print("[voice_minutes] 正文 " + str(len(payload)) + " 字符")
        cmd = [PY, BIJI, "--file", canon, "--date", date, "--title", a.title, "--source", a.source, "--dry-run"]
    else:
        os.makedirs(CANON_DIR, exist_ok=True)
        with open(canon, "w", encoding="utf-8", newline=NL) as f:
            f.write(payload)
        print("[voice_minutes] 正本已落: " + canon + "（" + str(len(payload)) + " 字符）")
        cmd = [PY, BIJI, "--file", canon, "--date", date, "--title", a.title, "--source", a.source]
    print("[voice_minutes] 调用: " + " ".join(cmd))
    r = subprocess.run(cmd, capture_output=True, timeout=900)
    out = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
    with open(LOGFILE, "w", encoding="utf-8") as f:
        f.write(out)
    print(out.strip()[:1500])
    print("[voice_minutes] rc=" + str(r.returncode))
    return r.returncode

if __name__ == "__main__":
    sys.exit(main())