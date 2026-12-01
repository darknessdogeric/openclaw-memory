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
