# 技能清单（能力目录）

**共 {{SKILL_COUNT}} 个技能。** 每个技能是一个目录，含 `SKILL.md`（触发条件与操作规程）与可选脚本。

## 1. 索引

见 `skills/SKILLS_INDEX.txt`（技能名 ＋ 一句话用途）。

## 2. 包内结构

```
skills/
  INDEX.md              ← 本文件
  SKILLS_INDEX.txt      ← 全部技能的一行摘要
  <skill-name>/         ← 每个技能的 SKILL.md ＋ 脚本
```

## 3. 重建时的用法

1. 装好运行时后，**按 SKILLS_INDEX.txt 逐个对照**：技能名 ＋ 触发条件 ＋ 依赖（有的技能需要 key 或本地服务，见 runtime/SECRETS_MANIFEST.md 与 toolchain/）
2. **技能是可替换的**：同名技能在别家也有同名近似的，**看 SKILL.md 的触发条件与操作规程来对齐**，不要照搬名字
3. 与记忆的分工：**技能＝怎么做，记忆＝做过什么与踩过什么坑** —— 重建时两者都要，技能包比记忆包小得多，先装技能再灌记忆
