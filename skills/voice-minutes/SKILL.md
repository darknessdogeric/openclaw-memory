---
skill_id: "voice-minutes"
title: "语音口述 → 会议纪要"
category: "效率/会议纪要"
description: "把口述录音（Control UI 麦克风 / 语音消息 / 音频文件）转成结构化会议纪要，并落正本、入知识库、回写来源台账。本机 faster-whisper 离线转写，零 key、零成本、离线可用。"
when_to_use: "本会话收到语音或音频消息 | Eric 说这是会议录音/纪要 | 需要把口述内容变成可归档的纪要 | 要把口头结论转成待办清单"
size_kb: 4.0
refactored: "2026-12-24"
source: "skills/voice-minutes/SKILL.md"
tags:
  - skills
  - 会议纪要
  - 语音转写
  - 本地ASR
---

# 语音口述 → 会议纪要

## 能力链（已建好，不需要每次重配）

```
Control UI 麦克风（Voice dictation）
   → 浏览器录 webm/opus
   → OpenClaw 媒体管线（tools.media.models → senseaudio provider，baseUrl 覆盖）
   → 本机 toolboit/local_asr_server.py（127.0.0.1:8078，OpenAI 兼容 /v1/audio/transcriptions）
   → faster-whisper small（CPU int8，离线）
   → 转写文本进草稿框 / 音频消息
```

**为什么走本地而不是云端**：7 个云端 ASR provider 全部需 key（且火山方舟此账号有 TTS 无 ASR）；本机 faster-whisper 1.2.1 已装（torch-free），模型 small 已缓存 463MB → 零 key、零成本、离线。

## 三步动作（缺一不可）

1. **整理转写全文成结构化纪要正文**
   - 正文**必须含** `## 录音总结` 与 `## 待办事项` 两节（既有纪要通道 `extract()` 的识别口径，缺了就解析成 0 条）
   - 纪要正文写成一个临时 md 文件
2. **落盘入库**
   ```bash
   python toolbox/voice_minutes.py --title "<会议名称>" --date YYYY-MM-DD \
          --transcript-file <转写全文.txt> --body-file <结构化纪要.md>
   ```
   - 先在 `D:/产业发展部/酒店调研及会议纪要/` 落原文正本：`<标题>-YYYY年M月D日-来自【语音转写】.md`
   - 再走 `biji_sync.py --file` 通道 → 知识库 `anyi-ops-kb/02_项目/安逸集团/会议纪要_YYYY-MM/` ＋ 回写 `anyi-ops-kb/00_来源台账.md` ＋ 总索引
   - 加 `--dry-run` 可只看摘要不落盘
3. **回复结论摘要 ＋ 三处落点路径**（正本 / KB / 台账），不贴全文

## 口径纪律（硬）

- 转写文本**未经人工校对** → 纪要内必须标注「离线转写，未经人工校对」
- **不得把转写内容当定版事实引用**；人名/金额/日期以纪要正文为准并标 as-of
- 听到就记，不确定项标「待核」；低置信度片段（`avg_logprob` 低）单独标出
- 正式件只讲内容本身，不出现「我改了什么」

## 服务运维

| 项 | 值 |
|---|---|
| 服务 | `toolbox/local_asr_server.py`（127.0.0.1:8078） |
| 自启 | 计划任务 `B166ER-LocalASR`（开机自启 ＋ Hidden=true ＋ pythonw，**不弹窗**） |
| 启动器 | `toolbox/run_local_asr.cmd`（改 `LOCAL_ASR_MODEL` 换模型） |
| 日志 | `toolbox/_local_asr.log` |
| 模型档位 | `small`（默认，已缓存 463MB）／`tiny`（最快，已缓存 75MB）／`medium`（更准，需 1.5GB 下载且慢 3-4 倍） |
| 客户端超时 | `tools.media.audio.timeoutSeconds` ＝ 300（首调含模型加载，默认 60 不够） |
| 换云端 ASR | 只改 `models.providers.senseaudio.baseUrl` ＋ apiKey，脚本不动 |

## 长录音与并行

- 音频超过 `LOCAL_ASR_CHUNK_SEC`（默认 180 秒）时自动切块并行转写，时间戳按块偏移还原，段序按 start 排序
- 并行度 `LOCAL_ASR_WORKERS`（默认 4）＝ 线程数；模型 cpu_threads ＝ 核数 ÷ 并行度，避免超订
- 短音频走 single 路径不切片 —— 不要为了并行给短音频切片（会切断上下文）
- 服务端内部超时 `LOCAL_ASR_MAX_SEC`（默认 1800 秒）→ 超时返 504，线程不挂死
- 术语表 `toolbox/local_asr_terms.txt` 每次转写拼进 initial_prompt（行业/职能/集团级词，不含具体物业名）
- 实测速度：300 秒音频 → 60 秒出全文（**5.0 倍实时**，i9-13900H 20 核）；1 小时会议 ≈ 12 分钟
## 故障排查

| 现象 | 原因 | 处置 |
|---|---|---|
| 麦克风按钮不出现 | `tools.media.audio.enabled` 未生效 | `openclaw infer audio providers` 看 senseaudio 是否 selected |
| 转写报 InvalidData | 音频帧前有多余 CRLF（webm/mp4 严格，mp3 宽容） | 服务端已按魔数自动剥离；自造客户端要核对 sha1 |
| 首次很慢（~50 秒） | 模型冷加载 | 服务已启动预热；若仍慢查 `tools.media.audio.timeoutSeconds` |
| 长录音超时 | CPU 推理慢 | 换 `small`／拆段；服务端 `LOCAL_ASR_MAX_SEC` 默认 900 秒 |
| 服务没起 | 计划任务未运行 | `schtasks /run /tn B166ER-LocalASR` ＋ 查 `_local_asr.log` |
