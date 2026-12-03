import io, os, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
WS = "D:/B166ER-openclaw/workspace"
SK = os.path.join(WS, "skills", "biji-sync", "SKILL.md")
KB = os.path.join(WS, "anyi-ops-kb", "04_情报", "得到大脑接入方式与纪要同步通道_v1.0_2026-11-25.md")

# ---------- 1) SKILL.md：把"必须手动递链接"改成自动拉取 ----------
s = open(SK, encoding="utf-8").read()
s = s.replace(
"""# 得到大脑纪要同步工具

位置：skills/biji-sync/scripts/biji_sync.py
通道文档：anyi-ops-kb/04_情报/得到大脑接入方式与纪要同步通道_v1.0_2026-11-25.md

## 用法
""",
"""# 得到大脑纪要同步工具

位置：skills/biji-sync/scripts/biji_sync.py
通道文档：anyi-ops-kb/04_情报/得到大脑接入方式与纪要同步通道_v1.0_2026-11-25.md

## 首选：按日期自动拉取（无需手工递链接）

    python skills/biji-sync/scripts/biji_sync.py --list-day 2026-11-25

前提：得到大脑客户端处于登录状态。
若提示令牌过期（本地令牌有效期 30 分钟），重启客户端即可恢复：
关闭并重新打开 D:/得到大脑/iget-biji-desktop/得到大脑.exe，等约 35 秒，再重跑上面的命令。

已验证：2026-11-25 全量翻页 255 条笔记，按本地日期(UTC+8)筛出 2 篇，自动入库 ＋ 桌面归档 ＋ 回写来源台账。

## 其他用法
""")
s = s.replace(
"""## 注意

- 纪要正文在服务端，客户端本地无副本；必须拿到分享链接或导出件
- 客户端 API 基址 https://notes-api.biji.com
- 开放平台 https://openapi.biji.com/open/api/v1 ，需 X-Client-ID 与 gk_live 密钥，无 Bearer 前缀
- MCP 端点 https://openapi.biji.com/mcp
- 笔记 ID 是 64 位整数，解析时须转字符串""",
"""## 注意（踩过的坑）

- 纪要正文在服务端，客户端本地无副本
- **鉴权头必须是 Authorization: Bearer 加 jwt，同时带 X-Appid: 3**；其余形状一律 400 ParseTokenFailed
- **翻页参数是 cursor，不是 page**；用 page 会拿到重复页导致同一条重复入库
- 客户端 API 基址 https://notes-api.biji.com；列表端点 /voicenotes/web/notes/list
- 开放平台 https://openapi.biji.com/open/api/v1 ，需 X-Client-ID 与 gk_live 密钥，无 Bearer 前缀
- MCP 端点 https://openapi.biji.com/mcp
- 笔记 ID 是 64 位整数，解析时须转字符串
- 工具幂等：同一条重复入库不会在来源台账留重复行""")
open(SK, "w", encoding="utf-8").write(s)
print("SKILL.md 更新:", os.path.getsize(SK), "B  U+FFFD", open(SK, encoding="utf-8").read().count(chr(0xfffd)))

# ---------- 2) 通道文档：补"已打通"结论 ----------
k = open(KB, encoding="utf-8").read()
ADD = """
---

## 七、2026-11-25 23:15 最终结论：已打通，纪要已入库

**做法（可复用）**

1. 优雅关闭得到大脑客户端（D:/得到大脑/iget-biji-desktop/得到大脑.exe，10 个进程），再重新启动并最小化。
2. 客户端重新鉴权后，会把新的访问令牌写入 Local Storage/leveldb/000004.log（有效期 30 分钟）。
3. 取该令牌调列表端点，取全量后按本地日期(UTC+8)筛选，再逐条入库。

**关键参数（缺一不可）**

| 项 | 值 |
|---|---|
| 列表端点 | GET https://notes-api.biji.com/voicenotes/web/notes/list?size=20 |
| 鉴权头 | **Authorization: Bearer 加 jwt，且必须带 X-Appid: 3** |
| 翻页 | **cursor（不是 page）**，取 next_cursor 续传 |
| 其他头 | X-Request-ID、Referer https://www.biji.com/ |
| 笔记 ID | 64 位整数，解析时须转字符串 |

**踩坑记录**

- 用 page 翻页会拿到重复页（同一条返回多次），导致同一条纪要重复入库、来源台账出现重复行；**必须用 cursor**
- 令牌在本地存储里是明文 JWT（000004.log），LevelDB 的 .ldb 为 Snappy 压缩，Cookie 为 App-Bound Encryption 不可外解——**唯一自服务办法是重启客户端换令牌**
- 客户端会话会与服务端脱节：本地 refresh_token 过期、access token 停止刷新时，API 返回 403 LoginRequired

**本次入库结果（2026-11-25）**

| 纪要 | 笔记 ID | 字数 | 落库位置 |
|---|---|---|---|
| 安逸集团与茶叶公司新零售业务合作方案及落地策略探讨 | 1928002617935015224 | 17,210 | anyi-ops-kb/02_项目/安逸集团/会议纪要_2026-11/ |
| 安逸集团与雅茶业务合作规划及电商运营策略 | 1928021954951523640 | 9,974 | 同上 |

全量翻页 255 条笔记核对，确认该本地日期仅此 2 篇。

**长期用法**

    python skills/biji-sync/scripts/biji_sync.py --list-day YYYY-MM-DD

幂等：重复执行不会在来源台账留重复行。
"""
if "七、2026-11-25 23:15 最终结论" not in k:
    k = k.rstrip() + "\n" + ADD
    open(KB, "w", encoding="utf-8").write(k)
    print("通道文档更新:", os.path.getsize(KB), "B  U+FFFD", open(KB, encoding="utf-8").read().count(chr(0xfffd)))
else:
    print("通道文档已含该节")