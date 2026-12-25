# PREFLIGHT · 动手前必过

> 这份是"动手前加载"的那一份（progressive disclosure）。详细规则在 `domains/`，**不要在动手前全读**。

## 0. 读三样（30 秒）
1. `memory/YYYY-MM-DD.md` + 前一天 —— **每天开工前必读**（不读＝记忆是 write-only＝白记）
2. 本任务对得上的域级文件：`~/self-improving/domains/`
3. `AGENTS.md` 的 Every Session 四条

## 1. 查轮子（防造第 N+1 个）
```
python toolbox/skill_router.py --task "<一句话任务>"
```
★ 有命中 → 先读它的 SKILL.md 再动手；确认无命中才允许自造。

## 2. 三个"已经踩过"的坑（最常复犯）
- **口径**：报数前问"分母是什么"，并**换一套口径复算一次**
- **编码**：写中文文件用 Python `open(..., encoding="utf-8")`；**禁用 PowerShell `Add-Content` 追加**
- **断言**：文件能生成 ≠ 内容完整 → 显式断言表格数/段落数/关键字段

## 3. 动手前三问
- 我要用的工具，**真的没有现成的**吗？（查过没有）
- 我**上个月**是不是在这个坑上摔过？（日记读了没有）
- 这个数我打算**怎么验**？（有断言没有）

## 4. 交付前（不可省）
```
python toolbox/selfcheck.py
```
★ 全过才交付；FAIL 必须先修，或明确写出豁免理由。
★ 另需人工确认：表格数 > 0、编码无 U+FFFD、金额与比例口径一致。

## 5. 收尾（当天做完，别攒）
- 今日新坑 → 追加 `~/self-improving/corrections.md`，并判断**是否升级为 domains 规则或 selfcheck 断言**
- 有新技能 → 写进 `skills/`，描述带关键词，保证 `skill_router` 检得到
- ★ **同一条教训 3 天内再犯 → 必须变成 selfcheck 里的一条断言**，否则等于没记

## 6. 边界
- 改 `rules.md` / `MEMORY.md` 前先做**字节级备份**；`self-improving` 另三个副本目录**只读**，正本唯一
