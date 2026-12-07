# 归档说明 · 正本副本与一次性脚本（2026-12-07）

内部审计发现并处置（移动不是删除，payload 全保留，可按清单移回原位）。

## 一、正本副本（违反「正本唯一」原则）

- workspace 根 scripts/md_to_docx.py  →  真本 skills/docx-md-bridge/scripts/md_to_docx.py
- workspace 根 md2docx.py  →  真本 toolbox/md2docx.py

## 二、一次性脚本（toolbox 根目录残留）

- append_memory_2026-07-29.py
- debug_backlink.py / debug_backlink2.py / debug_mindmap.py
- selfcheck.py.bak-2026-12-07-*（本次断言改造的回滚备份）

## 三、未纳入本批（受保护或被引用）

- skills/self-check-assertions/selfcheck.py、skills/skill-registry-router/skill_router.py、
  skills/docx-md-bridge/**、skills/gongwen-docx-cn/**、toolbox/patent-disclosure-skill/**
  属技能内自带实现，不是正本副本，不动。
- skills/ 下无 SKILL.md 的目录（.archive、_archive、@wangjiaocheng、ponytail、
  wenjuan-survey-skill、wewrite）多为外部导入技能与归档目录，不是野目录；断言中已排除。
