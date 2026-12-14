---
name: "biji-sync"
description: "得到大脑（Get笔记）会议纪要同步入库工具：抓 share_note 分享链接正文，或读本地导出 md，落库 anyi-ops-kb/02_项目/安逸集团/会议纪要_YYYY-MM/ 并回写来源台账与桌面归档。触发：得到大脑、Get笔记、biji、纪要同步、会议纪要入库、share_note、记录同步、把纪要同步到知识库。"
---

# 得到大脑纪要同步工具

位置：skills/biji-sync/scripts/biji_sync.py
通道文档：anyi-ops-kb/04_情报/得到大脑接入方式与纪要同步通道_v1.0_2026-11-25.md

## 首选：按日期自动拉取（无需手工递链接）

    python skills/biji-sync/scripts/biji_sync.py --list-day 2026-11-25

前提：得到大脑客户端处于登录状态。
若提示令牌过期（本地令牌有效期 30 分钟），重启客户端即可恢复：
关闭并重新打开 D:/得到大脑/iget-biji-desktop/得到大脑.exe，等约 35 秒，再重跑上面的命令。

已验证：2026-11-25 全量翻页 255 条笔记，按本地日期(UTC+8)筛出 2 篇，自动入库 ＋ 桌面归档 ＋ 回写来源台账。

## 其他用法

    # 1) 分享链接（免登录，首选）
    python skills/biji-sync/scripts/biji_sync.py --link "https://www.biji.com/note/share_note/XXXX" --date 2026-11-25 --title "会议名称"

    # 2) 本地导出件（得到大脑导出 md，落在桌面 产业发展部/酒店调研及会议纪要/）
    python skills/biji-sync/scripts/biji_sync.py --file "C:/path/xxx.md" --date 2026-11-25 --title "会议名称"

    # 3) 只看摘要不落盘
    python skills/biji-sync/scripts/biji_sync.py --file "..." --dry-run

## 自动动作

1. 取正文：link 模式用 Playwright 抓页面；file 模式直读本地 md
2. 规范化落库：anyi-ops-kb/02_项目/安逸集团/会议纪要_YYYY-MM/ 下的「标题-YYYY年M月D日-来自【得到大脑】.md」
3. 归档副本：桌面 产业发展部/酒店调研及会议纪要/
4. 回写 anyi-ops-kb/00_来源台账.md（四要素：会议日期／入库时间／数据截止见正文／正本路径）
5. 输出摘要：字数、章节、待办条目

## 注意（踩过的坑）

- 纪要正文在服务端，客户端本地无副本
- **鉴权头必须是 Authorization: Bearer 加 jwt，同时带 X-Appid: 3**；其余形状一律 400 ParseTokenFailed
- **翻页参数是 cursor，不是 page**；用 page 会拿到重复页导致同一条重复入库
- 客户端 API 基址 https://notes-api.biji.com；列表端点 /voicenotes/web/notes/list
- 开放平台 https://openapi.biji.com/open/api/v1 ，需 X-Client-ID 与 gk_live 密钥，无 Bearer 前缀
- MCP 端点 https://openapi.biji.com/mcp
- 笔记 ID 是 64 位整数，解析时须转字符串
- 工具幂等：同一条重复入库不会在来源台账留重复行

## 区间增量同步（2026-12-01 新增）

    # 一次翻页全量，按日期区间筛选后逐条入库（避免逐日重复翻页）
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-11-26 --to 2026-12-01

    # 先看命中什么，不落盘
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-12-01 --to 2026-12-01 --list-only

    # 剔除测试片段（正文短于 N 字则跳过，默认 800）
    python skills/biji-sync/scripts/biji_sync_range.py --from 2026-11-29 --to 2026-12-01 --min-len 800

## 本地索引层（2026-12-01 新增）

    python skills/biji-sync/scripts/biji_index.py

扫描工作区与桌面全部得到大脑产出 → 按 md5 去重定 canonical → 从「录音总结」段抽摘要 → 主题标签与交叉引用 → 生成总索引。
**只读源文件，不移动不删改任何原文**（实体留在原位，索引做唯一入口）。
输出：anyi-ops-kb/06_调研/得到大脑纪要_总索引_v1.1_2026-12-01.md 与 output/danao_sync/enriched.json。

**识别口径**：frontmatter 的 author 为 Get达人，或 source 为得到大脑，或文件名含「得到大脑」。

## ★ 开放平台 API 通道（2026-12-15 新增 · 推荐首选）

客户端本地令牌 30 分钟过期、过期后必须重启桌面客户端才能用，**在无人值守场景下等于通道不可用**（2026-12-15 实测令牌已于 12-01 过期）。开放平台通道不依赖客户端登录态，长期可用：

```
# 按创建时间区间拉取并入库（自动落库 + 归档 + 台账回写）
python skills/biji-sync/scripts/biji_sync.py --api-range 2026-12-03 2026-12-15

# 只看账号内笔记前 20 条（不落盘）
python skills/biji-sync/scripts/biji_sync.py --api-list
```

**前提**：`GETNOTE_API_KEY`（gk_live 开头）与 `GETNOTE_CLIENT_ID`（cli_ 开头）两个环境变量已配置。

**两条通道的技术差异**：

| | 客户端令牌通道 | 开放平台 API 通道 |
|---|---|---|
| 端点 | https://notes-api.biji.com/voicenotes/web/notes/list | https://openapi.biji.com/open/api/v1/resource/note/list |
| 鉴权 | Authorization: Bearer + X-Appid: 3 | Authorization: gk_live_xxx + X-Client-ID: cli_xxx（**无 Bearer 前缀**） |
| 有效期 | 30 分钟，失效须重启桌面客户端 | 长期有效 |
| 翻页 | cursor（**不是 page**） | since_id + next_cursor |
| 正文 | 列表内含 content | 需再调 /resource/note/detail?id= |
| 列表 JSON | 正常 | **可能含未转义控制字符 → 须 json.loads(raw, strict=False)** |
| note_id | int64，须按字符串处理 | 同左 |

## ★ 2026-12-15 修掉的两个真 bug（沉默失效 12 天）

1. **ingest() 用了未定义的 y, m, d** → 任何落库路径都 NameError。三个入口（--list-day / --link / --file）**全部无法落库**，但技能描述里仍写着「已验证」——**技能可用性没有被断言咬住，所以坏了没人知道**。已修：从 day 解析年月日，并加日期格式校验。
2. **biji_index.py 的 title 取值判错了变量**（应为 mt 而非 m）→ 扫描到任何 frontmatter 缺 title 的文件即崩，索引无法生成。已修。

> **教训**：技能文档写「已验证」不等于它现在可用。**每个承担入库/落盘职责的技能，主路径必须有冒烟断言**（见 selfcheck C88）。
