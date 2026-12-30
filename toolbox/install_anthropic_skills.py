# -*- coding: utf-8 -*-
"""从 anthropics/skills 安装选定的技能到 workspace/skills/，并追加 B166ER 适配说明与来源标注。

用法: python toolbox/install_anthropic_skills.py <src_root> <dst_skills_dir>
"""
import io, json, os, shutil, sys, datetime

SRC = sys.argv[1]
DST = sys.argv[2]
DATE = "2026-12-30"

SELECT = [
    ("docx", "Word 文档任意读写（创建/解包改 XML/读取/批注/修订/校验）",
     "读 docx 走 markitdown（本机已装）；本机无 pandoc，无 soffice（LibreOffice）→ scripts/office/soffice.py 与 recalc/validate 不可用，我方文档一律走自有 md2docx.py 排版器"),
    ("xlsx", "Excel/CSV 表格读写（公式、格式化、图表、清洗）",
     "openpyxl / pandas / markitdown 本机全有；无 soffice → recalc.py（LibreOffice 重算公式）不可用，需自己算值或标注'公式未重算'"),
    ("pdf", "PDF 读写（抽取文本与表格、合并拆分、加水印、表单、OCR、加密）",
     "pypdf 与 PyMuPDF 本机全有；pdf 技能自带 OCR 脚本需 tesseract，本机未装 → 扫描件 OCR 仍走我的 pymupdf 路径并人工复核"),
    ("canvas-design", "视觉设计方法论 → 画布（PNG/PDF）出图",
     "字体资源自带（OFL）；中文出图仍须用系统中文字体，勿用自带英文字体；本技能治我'审美靠感觉'的短板"),
    ("theme-factory", "可复用主题套件（配色/字体/版式）套用于幻灯片·文档·HTML",
     "可作为我信息图主题化的候选来源；采用前须先过'浅底·中文可读·B 标'三条硬约束"),
    ("frontend-design", "UI/排版美学方向（字体层级、视觉意图）",
     "直接回应 2026-12-28 Eric 批评的'字体太胆小'；但本机信息图走 render_info_generic.py + typography_audit.py 管线，本技能取其方法论，不改管线"),
    ("skill-creator", "技能创建/改进/度量（含 eval 与描述触发优化）",
     "用于治理我 130+ 自建技能；其 eval 框架可接我的 selfcheck 断言体系（评测集与语料必须隔离）"),
    ("mcp-builder", "MCP 服务器构建规范（FastMCP / MCP SDK）",
     "我已挂 4 个 MCP（chrome-user / agent-desktop / rustxng / trendradar），自建 MCP（如把知识图谱开放）时用"),
    ("webapp-testing", "Playwright 本地 Web 应用测试与截图断言",
     "我已有 browser 工具与自写渲染体检；本技能作补充手法库，不替换现有管线"),
]

ADAPT = """
---

## ★ B166ER 适配说明（安装于 {date}）

- **来源**：Anthropic 官方 Agent Skills 参考库 `github.com/anthropics/skills`（skills/{name}）｜许可 **Apache-2.0**（LICENSE.txt 随目录保留）｜上游原始内容未改动，本节为本地追加
- **用途**：{purpose}
- **本机依赖与限制**：{deps}
- **落位纪律**：产物默认落 `D:\\产业发展部\\<项目>\\`；**不得向桌面投放副本**（Eric 2026-12-27 指令）
- **引用纪律**：引用本技能产出时须标来源为 Anthropic 官方技能，不冒充自研
- **红线**：① 输出文件一律先落临时目录、校验后再归档 ② 不得覆盖既有现行版（同名冲突加版本后缀）③ 不得把未核验数据写成定版事实
"""


def main():
    os.makedirs(DST, exist_ok=True)
    report = []
    for name, purpose, deps in SELECT:
        src = os.path.join(SRC, "skills", name)
        dst = os.path.join(DST, name)
        if not os.path.isdir(src):
            report.append((name, "SKIP 源不存在"))
            continue
        if os.path.isdir(dst):
            report.append((name, "SKIP 已存在（不覆盖）"))
            continue
        shutil.copytree(src, dst)
        sk = os.path.join(dst, "SKILL.md")
        txt = io.open(sk, encoding="utf-8").read()
        if "B166ER 适配说明" not in txt:
            txt = txt.rstrip() + "\n" + ADAPT.format(date=DATE, name=name, purpose=purpose, deps=deps)
            io.open(sk, "w", encoding="utf-8", newline="").write(txt)
        files = sum(len(fs) for _, _, fs in os.walk(dst))
        size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(dst) for f in fs)
        origin = {
            "source_repo": "https://github.com/anthropics/skills",
            "source_path": "skills/%s" % name,
            "license": "Apache-2.0",
            "installed_at": DATE,
            "adapted": True,
            "note": "上游原文未改，仅在 SKILL.md 末尾追加 B166ER 适配说明",
        }
        io.open(os.path.join(dst, ".origin.json"), "w", encoding="utf-8").write(
            json.dumps(origin, ensure_ascii=False, indent=1))
        report.append((name, "OK  files=%d  %.1fKB" % (files, size / 1024.0)))

    # 规范与模板（放 skills/_spec 下，不算技能）
    spec_dst = os.path.join(DST, "_agent_skills_spec")
    os.makedirs(spec_dst, exist_ok=True)
    for sub in ("spec", "template"):
        s = os.path.join(SRC, sub)
        if os.path.isdir(s):
            d = os.path.join(spec_dst, sub)
            if not os.path.isdir(d):
                shutil.copytree(s, d)
    io.open(os.path.join(spec_dst, "README_B166ER.md"), "w", encoding="utf-8").write(
        "# Agent Skills 规范与模板（来自 Anthropic 官方）\n\n"
        "- 来源：https://github.com/anthropics/skills （spec/ 与 template/）\n"
        "- 许可：Apache-2.0\n"
        "- 用途：作为**我自建技能的写法与格式基准**（我的技能同样遵守 SKILL.md + name/description 前置元数据 + 目录式资源）\n"
        "- 安装于 %s\n" % DATE)

    for n, s in report:
        print("%-18s %s" % (n, s))
    print("spec/template ->", spec_dst)


if __name__ == "__main__":
    main()