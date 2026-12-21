---
title: Trae 成果同步机制 v1.0
date: 2026-12-21
author: B166ER
trigger: Eric 2026-12-21 11:16「我在trae做了很多工作，你需要建立同步工作机制，那边的工作成果你需要吸收」
scope: Trae IDE 工作区（D:/treaworkspace）→ B166ER 知识层的单向同步管线：检测 → 分类 → 吸收 → 守门 → 反向镜像
status: v1.0（已跑通首次吸收）
---

# Trae 成果同步机制 v1.0

> **一句话**：**Trae 在 `D:/treaworkspace` 独立产出，而我此前完全看不见 —— 不是它没干，是我缺一条管道。**
> **机制**：把 Trae 的工作区当成一个**外部产出源**，用「指纹检测 → 分类分流 → 吸收入库 → 断言守门 → 反向镜像」五段式把它接进我的知识层，**且全程不移动、不删除 Trae 的任何文件**。

---

## 〇、为什么必须建（根因，不是流程洁癖）

| 事实 | 含义 |
|---|---|
| Trae 工作区 `D:/treaworkspace` ＝ 61 个顶层项，**不是 git 仓** | 我原有的 git 同步链路对它**完全失效** |
| Trae 近几天产出：二销第52周运营图、安逸商城 SKU 明细＋分析报告 v2.0、3 页信息图 PDF/PPTX、临空锦江 v2 报告、NOCA 代码项目 | **全部落在我的检索与记忆之外** |
| `~/.trae-cn/memory/openclaw-mirror/` ＝ Trae 2026-12-06 建的**我的记忆只读副本**，且它自己写了刷新用的 robocopy 命令 | **双向同步本就是双方都想要的，只是没人自动执行** |
| 远端 master 与本地一致，git 作者 100% 是 B166ER | **Trae 从不走 git** —— 所以「靠 git 同步」这条路对 Trae 不成立 |

**结论**：同步机制不能建立在 git 上，**必须建立在「文件系统 ＋ 内容指纹」上**。

---

## 一、五段式

```
① 检测层   内容指纹表 output/trae_sync/trae_sync_state.json
          text 用 md5 ／ binary 用 size+mtime（避免重扫全量）
          无变更秒退
② 分类层   noise / knowledge / deliverable / data / code / project
③ 吸收层   knowledge → trae-outputs/knowledge/（带 source·as_of·未定版 front-matter）
          deliverable → 只出归档建议，**不自动搬**
          data/code/project → 只登记
④ 守门层   断言 C103：48 小时内须完成一次扫描＋吸收，且无「已检测未吸收」积压
⑤ 反向镜像 --mirror：把 MEMORY/日记/self-improving 刷新到 Trae 侧副本（首刷 1,788 个文件）
```

---

## 二、分类规则（含两次自我修正）

| kind | 判定 | 处置 |
|---|---|---|
| `noise` | vendor 目录／LICENSE／NOTICE／缓存／截图 | 丢弃 |
| `project` | 顶层目录含 package.json／go.mod／Cargo.toml／pyproject.toml | **整目录登记，不逐文件入库** |
| `knowledge` | .md／.txt（非项目目录内） | **入库** ＋ 注入溯源 front-matter |
| `deliverable` | .docx/.pptx/.pdf/.png/.jpg/.svg/.html/.mp4 | **只出归档建议** |
| `data` | .xlsx/.csv/.json | 只登记 |
| `code` | .py/.js/.go/.rs/.sh | 只登记 |

**两次修正（都是实测发现，不是设想）**：
1. **第一版把 NOCA 的项目文档当知识入库**（NOCA/README.md、CHANGELOG.md…共 154 件）→ 根因：项目识别只重分类 code/data，**漏了 knowledge** → 修：项目目录内**除 deliverable 外一律判 project** → 已回滚重导。
2. **去重闸门后置**：Trae 也做安逸的活（如临空锦江、安逸酒店集团经营数据），**不比对内容就入库会造出「同题材两个现行版」** → 修：入库前用 md5 比对现有 KB（anyi-ops-kb／Hotel-Industry-KB／memory／knowledge／universal-kb／relations），命中即判「已在库·跳过」并记录指向。

---

## 三、吸收的三条硬边界（不越权）

1. **不移动、不删除 Trae 工作区的任何文件** —— 只读那边。
2. **交付件只出归档建议，不自动搬** —— 归档位置是后果性决策（搬错了要人工回滚），由 Eric 判定；关键词映射表 `toolbox/_trae_archive_map.json` 里的目标目录**全部是实测存在的目录**。
3. **导入件一律标「未定版」** —— front-matter 带 `source`（精确到 Trae 文件相对路径）／`as_of`（原文件 mtime）／`status: 未定版（未经复核，不得作为定版依据）`／`ingested_by`。**按「溯源强制」纪律，缺溯源的结论不得进语料层。**

---

## 四、守门：断言 C103

```
① 同步状态文件存在（链路已建立）
② 上次扫描距今 ≤48 小时（链路没断）
③ 没有「已检测但未吸收」的积压（扫了不吸＝白扫）
```
**为什么必须有**：Trae 的成果是**静默堆积**的 —— 没有告警的话，它会一直堆在那个目录里，直到某天偶然发现。**这跟图谱 C91 是同一个病：自动化链路静默失效比报错失效危险得多。**

---

## 五、调度与手动触发

```
cron 作业「Trae 同步（吸收 Trae 工作区成果）」
  id 728af5f4-8f15-4666-965e-4b75a8508bd1
  cron 17,47 * * * *（Asia/Shanghai）｜stagger 0
  payload kind=command（**无模型回合**）｜timeoutSeconds 900
  argv: python toolbox/trae_sync.py --scan --apply --mirror
  sessionTarget isolated ｜ --no-deliver（结果不投递，改由 C103 守门）
```
**手动触发**：
```
python toolbox/trae_sync.py --scan      # 检测＋分类（只读那边）
python toolbox/trae_sync.py --apply     # 执行吸收（入库＋台账＋归档建议）
python toolbox/trae_sync.py --mirror    # 反向刷新 Trae 侧我的记忆副本
python toolbox/trae_sync.py --status    # 报新鲜度与待吸收
```

---

## 六、首次吸收结果（2026-12-21 实测）

| 项 | 数 |
|---|---|
| 扫描文件 | 2,226（noise 576 ／ project 1,211 ／ deliverable 202 ／ knowledge 168 ／ data 53 ／ code 16） |
| **实际入库** | **11 件**（另有 3 件已在库被跳过） |
| 归档建议 | 58 件已匹配目标目录 ／ 109 件待判定 |
| 反向镜像 | **1,788 个文件**刷进 `~/.trae-cn/memory/openclaw-mirror/` |

**为什么入库只有 11 件**：Trae 的产出主体是**交付物**（海报／报告／信息图 202 件），而交付物**不该进知识库** —— 它们该进产业发展部的项目文件夹。**所以真正的产出是「58 件归档建议」而非「165 件入库」。**

---

## 七、待 Eric 裁决

1. **109 件待判定交付件的归属** —— 多为非安逸业务内容（个人信息图／创意海报／AI 视频／科普图示），不属产业发展部归档序列，需判定去留。
2. **58 件归档建议是否执行归档** —— 清单在 `D:\产业发展部\数智化\Trae同步\01_Trae工作区成果_归档建议清单_v1.1.md`。
3. **两仓是否归并**（12-19 遗留）—— HOME 仓与主仓指向同一远端但历史分叉。

---

*编制：2026-12-21｜B166ER｜机制为本轮实测建成，非设想*