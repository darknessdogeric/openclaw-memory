# -*- coding: utf-8 -*-
"""asset_manifest.py - 为图片/CAD 等非文本资产生成「资产清单」文本，使其可被图谱关联
不做 OCR：只承载 资产名/归属目录/体量/时间 + 同目录说明文档中的引用
"""
import io, os, sys, re, json, time, hashlib
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
IMG = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".tiff"}
CAD = {".dwg", ".dxf", ".skp", ".rvt"}
MEDIA = {".mp4", ".mov", ".avi", ".mp3", ".wav", ".m4a", ".pptx"}

def scan(root, out_dir, label):
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for b, ds, fs in os.walk(root):
        for f in fs:
            e = os.path.splitext(f)[1].lower()
            if e not in (IMG | CAD | MEDIA):
                continue
            p = os.path.join(b, f)
            try:
                st = os.stat(p)
            except Exception:
                continue
            rows.append((os.path.relpath(p, root), st.st_size, time.strftime("%Y-%m-%d", time.localtime(st.st_mtime))))
    if not rows:
        return None
    rows.sort()
    byext = {}
    for rel, size, mt in rows:
        e = os.path.splitext(rel)[1].lower()
        byext.setdefault(e, []).append((rel, size, mt))
    lines = ["# 资产清单 · " + label, "",
             "原目录：" + root, "生成时间：2026-12-09", "",
             "说明：图片/CAD/音视频为非文本资产，未做 OCR 或几何解析；",
             "本清单承载其存在、归属与体量，用于在图谱中建立「资产—主题—文档」的关联线索。", "",
             "统计：共 %d 个" % len(rows)]
    for e, items in sorted(byext.items(), key=lambda x: -len(x[1])):
        lines.append("· %s：%d 个" % (e, len(items)))
    lines.append("")
    lines.append("## 清单明细")
    for e, items in sorted(byext.items(), key=lambda x: -len(x[1])):
        lines.append("")
        lines.append("### %s（%d）" % (e, len(items)))
        for rel, size, mt in items:
            lines.append("- %s ｜ %.1f MB ｜ %s" % (rel, size / 1024 / 1024, mt))
    # 大清单自动分片：单文件过长会被 LLM 端 max_completion_tokens 截断（实测 7/41 失败），
    # 导致最重要的目录反而缺失 → 每片最多 CHUNK 行
    CHUNK = 260
    head = lines[:lines.index("## 清单明细")] if "## 清单明细" in lines else lines[:12]
    body = lines[lines.index("## 清单明细"):] if "## 清单明细" in lines else []
    outs = []
    chunks = [body[i:i + CHUNK] for i in range(0, len(body), CHUNK)] or [body]
    for idx, ch in enumerate(chunks, 1):
        name = "资产清单_%s.txt" % label if len(chunks) == 1 else "资产清单_%s_片%d.txt" % (label, idx)
        out = os.path.join(out_dir, name)
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(head + ch) + "\n")
        outs.append(out)
    return {"file": outs[0], "files": outs, "count": len(rows)}

if __name__ == "__main__":
    root, out_dir, label = sys.argv[1], sys.argv[2], sys.argv[3]
    r = scan(root, out_dir, label)
    print(json.dumps(r, ensure_ascii=False) if r else "无资产")
