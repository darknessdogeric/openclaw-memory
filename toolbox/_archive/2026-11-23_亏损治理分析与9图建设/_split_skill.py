# -*- coding: utf-8 -*-
"""把小红书9图生成器归入独立技能层 ＋ 重建注册表 ＋ 最终自检"""
import io, os, sys, shutil, subprocess
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

WS = r'D:\B166ER-openclaw\workspace'
LGA = os.path.join(WS, 'skills', 'loss-governance-analysis')
XHS = os.path.join(WS, 'skills', 'xhs-budget-template-9')
os.makedirs(os.path.join(XHS, 'scripts'), exist_ok=True)

SKILL = """---
name: "xhs-budget-template-9"
description: "酒店经营预算模板（空白模板）小红书多图产品介绍生成器：浅色信息拓扑范式，10 张 2160x2880，含标题封面、数据流向拓扑主视觉、四层结构、痛点链、价值、给谁用、关键洞察、交付物、行动、全景。触发：小红书9图、小红书多图、预算模板产品介绍、预算模板信息图、酒店经营预算模板宣传、模板小红书图集、9图发布、3:4 海报批量出图。"
---

# 酒店经营预算模板 · 小红书多图产品介绍

> **能力定位**：把《酒店经营预算模板（空白模板）v1.0》做成一套**可发的小红书图集**，浅色信息拓扑范式，每张一张 2160×2880（3:4），共 10 张。
> **版式基座**：浅色 ＋ 层级色条 ＋ 色块 ＋ 流向箭头 ＋ 图例（参照留存参考《业务拓扑图 v1.3》取色）。

---

## 何时用

- 要把酒店经营预算模板做成小红书产品介绍图集
- 需要一张"数据流向拓扑"作为主视觉，解释模板的四层结构
- 同一套内容要出第二套比例（1:1 方版、9:16 长图）

**不适用**：面向集团董事会的正式报告（走公文正本）；面向外部投资人的推介材料（须先过法务口径）。

---

## 十张序列

| # | 段 | 核心 |
|---|---|---|
| 01 | 标题封面 | 大标题钩子 ＋ 四个数字 ＋ 四层拓扑条 |
| 02 | 信息拓扑总览 | 资产底座 → 四层结构 → 谁在用 |
| 03 | 痛点 | 四步链 ＋ 六个可见后果 ＋ 四层共同根因 |
| 04 | **信息拓扑图（主视觉）** | L1 输入层 7 → L2 部门层 45 → L3 分摊层 8 → L4 汇总层 8＋3 → L5 谁在用 5 |
| 05 | 价值 | 七个变化 ＋ 可量化收益 ＋ 三类人红利 |
| 06 | 给谁用 | 五类人 ＋ 三个场景 ＋ 三个上手难点 ＋ 十节教材 ＋ 22 列填数边界 |
| 07 | 关键洞察 | 五句金句 ＋ 洞察转动作 ＋ 三个易踩坑 |
| 08 | 交付物 | 三份交付件 ＋ 清洗六块 ＋ 三步开始 ＋ 四条注意 |
| 09 | 行动 | 三动作 ＋ 三层分工 ＋ 时间表 ＋ 四个提醒 |
| 10 | 全景 | 改前 → 改后对照 ＋ 四建议 ＋ 四提醒 |

---

## 用法

```
python skills/xhs-budget-template-9/scripts/mkxhs9v3.py     # 生成 10 份 HTML（源码，可改数据重出）
python skills/xhs-budget-template-9/scripts/renderxhs9.py    # Playwright 渲染 PNG + 质检
```

- **产出**：`产业发展部\外部相关资料\全面预算管理\小红书9图_预算模板\html\` ＋ `png\`
- **模板与 CSS**：`scripts/mkxhs9v3.py` 内置（浅色拓扑范式，砖红 CA1D39／橙 E1820D／黄 FFD90D／绿 277549／蓝 257DD4／灰 A3A3A3）

---

## 纪律

1. **结构平衡**：每张都要写满版，填充率低于 88% 视为未完成；封面可留白至 76%。
2. **标签配平**：生成时断言 `.poster` 直接子元素为 3、`.main` 高度 1240px；内联元素重叠检测用 `Range.getClientRects()` 逐行矩形，不用 `getBoundingClientRect()`（并集会假阳性）。
3. **中文 em 盒 1.32**：标题跨行时行距必须不低于 1.32，低于即真重叠。
4. **B 标**：左上 66px 大 B ＋ 右下 32px 小 B，写法 `ERIC & B166ER`。
5. **小红书合规**：不得出现微信、扫码、二维码、私域、引流等；可用"评论区扣 1""私信""收藏""关注"。

---

## 关联

| 关联件 | 关系 |
|---|---|
| `anyi-ops-kb/04_方法论/附件5. 酒店经营预算模板（空白模板）v1.0_使用说明.md` | 模版内容来源 |
| `skills/loss-governance-analysis/` | 亏损治理与经营综合分析能力（另一套模版） |
"""

open(os.path.join(XHS, 'SKILL.md'), 'w', encoding='utf-8').write(SKILL)
print('SKILL.md 已建: xhs-budget-template-9')

# 从亏损治理技能里移出（语义归属错误）
src = os.path.join(LGA, 'scripts')
if os.path.isdir(src):
    for f in os.listdir(src):
        shutil.move(os.path.join(src, f), os.path.join(XHS, 'scripts', f))
        print('  移出并归位:', f)
    shutil.rmtree(src)
    print('  亏损治理技能下 scripts 目录已清空')

# 重新注册
bld = os.path.join(WS, 'skills', 'skill-registry-builder', 'scripts', 'build_skill_registry.py')
r = subprocess.run([sys.executable, bld], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
print('注册表:', (r.stdout or '').strip()[-260:])

# 最终自检
r2 = subprocess.run([sys.executable, os.path.join(WS, 'toolbox', 'selfcheck.py')],
                    capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=WS)
print('')
print('\n'.join((r2.stdout or '').split('\n')[-6:]))

print('')
print('=== 技能层最终状态 ===')
for sk in ('loss-governance-analysis', 'xhs-budget-template-9'):
    d = os.path.join(WS, 'skills', sk)
    for root, ds, fs in os.walk(d):
        lv = root[len(d):].count(os.sep)
        print('  ' + '  ' * lv + '[' + os.path.basename(root) + '] ' + ', '.join(sorted(fs)))
