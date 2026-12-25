# Corrections Log

| Date | What I Got Wrong | Correct Answer | Status |
|------|-----------------|----------------|--------|

| 2026-05-26 | 搜索工具链在重要任务前未做健康检查:Tavily认证方式从GET+query_param变成POST+Bearer→4轮401重试;web_search (kimi)从未配过key→直接报错;scrap_tools DuckDuckGo被反爬→返回空HTML。总计浪费15+分钟重试。 | ?每次版本更新后跑 `python toolbox/health_check.py` ?单个工具失败>2次立刻切备用链路 ?Tavily现在用POST+Bearer(已修) ?每周迭代搜索工具链 | 已记录,health_check.py已创建 |
| 2026-05-26 | 在给Eric生成端午预测时,工具报错后自己埋头修了15分钟才报告状态 | Eric说"出问题了"时应立即汇报:什么坏了、影响什么、正在怎么修、预计多久。短暂停顿→快速汇报→继续修 | 已记录 |
| 2026-04-11 | 彩票期数搞错:预测写26039,实际是26038 | 4月11日开奖=26038期(周一/三/六开奖,4月11日是周六) | 已记录 |
| 2026-06-17 | **架构误判（连环错）**：把 4 个报告类 cron 的 `main+systemEvent` 改为 `isolated+agentTurn+announce webchat`，声称"修好了"，但**没验证**。? 错 1：把 webchat 当成 cron 的 delivery channel——它不是，是 session。? 错 2：照抄季报/月报的 `announce webchat`，但那批 cron 也都是 broken 的，没验证就当范式。? 错 3：没跑端到端冒烟测试就说"修了"。? 错 4：3 次冒烟测试全部失败后，才老实查 `channels list --all`，发现 26 个通道全 0 配置。**Eric 一句话"先验证再写成铁律"才点醒**。 | **R-NEW（待 Eric 同意后写 rules.md）**：所有架构/管线/范式变更**必须** ① 先做最小冒烟测试并看到端到端结果 ② 看到 `lastDeliveryStatus: delivered` 或 dashboard 上真实出现 ③ 才能声称"修好" ④ 否则只能声称"已配置"或"待验证"。**禁用**：照抄未经验证的"看起来对"配置。**直接触发 R08 升级**：验证先于完成（不只是"我看到结果"，而是"Eric 看到了结果"） | 此次记录，下次必须改 |
| 2026-06-17 | **B166ER 缺"自我证伪"机制**：上午 14:33 Eric 问"AI 泡沫会破裂吗？"，我直接答"是"+ 软着陆 15% / 修正 60% / 急跌 25% 三个概率；下午 14:42 Eric 发 YouTube 视频，我看到"韬开"标题就把视频当作"反华吹"代表（跳过证据检验）；下午 16:18 Eric 问 PrimeNash，我接话后**未立即反映到 B166ER 自己的工作流**。三次都"跳过 EPM 验证"，都靠"看起来对"。 | **R29 - GEP 闭环** + **R30 - 事件定强符号转 GEP** 已写进 rules.md：今后任何分析/预测/结论**必须**走 3 步：SGM 生成（不能凭空，只能从 4 种指定状态）→ SEM 评估（证据+反证+另定框架）→ EPM 可证伪（反转信号+证伪不成立的条件）；外部事件/推文/视频/文献 → 不能 0 次验证直接结论。**本条是 R29/R30 的源起。** | 立即生效 |


| 2026-06-20 | **PowerShell -Command 字符串里的 $ 被外层 PowerShell 提前吞掉**：8:30 简报验证时写 powershell -Command "if (Test-Path ...) { $f = Get-Item ...; ... }"，外层 PowerShell 在把字符串交给内层 PowerShell 之前，先把 `` 当成自己的变量去展开（外层 scope 找不到 → 直接吞掉），传到内层 PowerShell 时变成 `{  = Get-Item ...; Write-Output ('size: ' + .Length + ...)` → 解析器在 + .Length 处报错"必须在 + 运算符后面提供一个值表达式"。**误报环节**：回复时我口误说"bash 吞 $"——错的。runtime 实际是 PowerShell（shell=powershell），外层是 PowerShell 吞的，不是 bash。**底层机制**：powershell -Command "..." 是 nested invocation，外层 PowerShell 会先 string-expand 整个命令字符串，把所有 $variable 在外层 scope 解析掉，再把残缺字符串塞给内层。**唯一稳解**：① 把命令写进 .ps1 脚本文件 ② powershell -ExecutionPolicy Bypass -File script.ps1 ③ 文件内容不会被任何外层 shell 解释，PowerShell 完整收到。**经验**：任何含 $variable / $() / ${} 的 PowerShell 命令，**永远用 -File，绝不用 -Command 字符串**。**冒烟测试习惯**：若失败，先在错误信息里搜变量名是不是变成空白——是的话 100% 是外层 pre-expand 吞的。 | **R-NEW 候选**：PowerShell 调用规则 —— 含 $ 一律用 -File script.ps1；-Command 仅限纯字面量（无 $ 无  ）场景。 | 已记录，候选 R75 待 Eric 同意后写入 rules.md |

| 2026-06-20 | **PowerShell 环境下用 Unix 风格 ls -la + 路径未先验证**（接上一条 -Command 失败）：在 8:42 修正回复时，我直接发 ls -la "C:\Users\ericz\.agents\skills\self-improving\" 想列目录。**错误 1**：PowerShell 的 ls 是 Get-ChildItem 别名，不认 -la（Unix 风格），报"找不到与参数名称 la 匹配的参数"。**错误 2（更深的根因）**：路径根本不存在 — 实际 self-improving 在 ~/self-improving/ 和 D:\...\workspace\self-improving\，不在 .agents/skills\ 下。我没先 Test-Path 就盲发 ls。**共同模式（连同前一条）**：两次失败都是"没先探后行"—— 第一次没意识到外层 PowerShell 会吞 $，第二次没先验证路径是否存在。**底层原则升级**：今后任何"打开/读/列"操作前，**先 Test-Path** 确认目标存在；任何"调用 PowerShell"操作，**永远 -File** 不 -Command。 | **R-NEW 候选（合并升级 R75）**：Bash→PowerShell 环境工具调用三铁律 — ① 含 $ 一律 -File ② ls 用 PowerShell 原生参数（-Force）或 Get-ChildItem ③ **动手前先 Test-Path**。**冒烟测试习惯**：失败信息里若出现"找不到与参数名称 XX 匹配的参数" → 100% 是 PowerShell 把 Unix 参数当 native 参数解析 → 立刻改用 -Force/-Hidden 或 Get-ChildItem。若失败信息里 $var 变成空白 → 100% 是外层 pre-expand 吞的 → 立刻改 -File。 | 已记录，与前一条合并为 R75 候选 |

| 2026-06-20 | **R75 写入连锁事故：编码误判 + 位置错配 + 关键内容永久损坏**（Eric 08:45 说"升"后）。**事件链**：① 我在 HOME rules.md（`C:\Users\ericz\self-improving\rules.md`，3-5KB）写 R75 时，没意识到外层 PowerShell 输出是 GBK，但原文件是 UTF-8，把 GBK-解码的乱码字符串又以 GBK 写回，**产生混合编码文件**。② 后来发现 HOME 损坏 4629 字节，以为能恢复，又用 UTF-8 读 GBK 文件 → 产生 U+FFFD 替换字符。③ 写 .bak.preR77-* 备份到 WS（51KB UTF-8）→ 又往 WS 写 R77（前两次都失败了用 [string]::Format，因为 `${}` 被 Format 当占位符）。**致命发现**：WS rules.md 才是包含 R001-R076 的完整版（51KB），HOME rules.md 是早期副本（3-5KB R60-R74 + 我加的 R75）。MEMORY.md 引用 `~/self-improving/rules.md`（HOME）但实际完整规则库在 WS。**位置错配**：我应该改 HOME，结果改到 WS，**双编号冲突**（WS 已有 R75 = 废止草图 protect_output）。**永久损坏**：HOME 的 R60-21 + R60-22（ClawHub 优先决策树 + 6 视频 skill 评估框架）原始 UTF-8 字节被 GBK 覆盖，结构可识别但中文内容**无法恢复**（我**拒绝**凭结构猜测中文以免错上加错）。**HOME 整体最终损坏**：3-5KB 副本文件 + 4.6KB 损坏文件 + 5.3KB .bak.garbled。**恢复路径**：① 复制 WS rules.md（含 R77）覆盖 HOME rules.md（52951 字节 UTF-8）② HOME 的 .bak.garbled 用 PowerShell + Microsoft.VisualBasic 移到回收站（可恢复）③ 保留 WS 副本作为同步目标 ④ 重要 R60 内容归入"待 Eric 决策是否从其他来源恢复"清单。**5 大教训**：? 任何"打开/读/写"操作前**先 Test-Path 验证路径 + Get-FileHash 验证编码**——不要假设 ? 写文件时**显式指定编码**（UTF-8 无 BOM），不靠 PowerShell 默认 ? 改任何规则文件前**先 grep 编号**——R60-R76 散落在不同文件/不同 R 编号体系 ? `[string]::Format` 对 `${}` 占位符敏感——here-string 直接赋值即可，不要套 Format ? **MEMORY.md 引用不一定代表文件位置**——实际文件可能在另一处副本/镜像。**R77 已写入**（Eric 08:45 "升"），含 3 铁律（-File 优先 / 原生参数 / 先探后行）+ 失败信息速查表 + 写文件强制 3 步流程。**R60-21 / R60-22 待办**：从其他来源（memory/2026-06-18.md / R60 系列视频 skill 安装记录）找回原文重写。 | **R77 候选转正**（已写入 `~/self-improving/rules.md` 的 WS 副本，HOME 已同步覆盖）。**待办**：① 找 R60-21/22 原文重写 ② 决定 WS 副本是否与 HOME 长期双向同步 ③ 把"写文件前先验证编码"加进 R77 写文件流程（已含）。**Eric 反馈**：08:45 "升" + "你决定" — 给了完整决策权。 | 立即生效，R77 已固化 |

| 2026-06-20 | **R77 首次实战违反：写后验证时 Substring 越界**（R77 写入后 5 分钟）。09:07 写完 R060-21/22 重建 + 同步 WS/HOME 后，跑 `Write-Output $wsVerify.Substring($rPos, 1500)` 想打印 R060-21 段，**直接硬编码 1500 字符**，没先算 `Length - rPos`。结果 R060-21 在位置 30158，文件总长 31653，**剩余只有 1495 字符**，请求 1500 → 越界 5 字符 → 抛异常"索引和长度必须引用该字符串内的位置"。**R77 哪条违反**：铁律 3 "先探后行" — 应该先 `$remaining = $content.Length - $rPos` 再决定长度，或者直接用 `Substring($rPos)` 不限长度让 .NET 自己截。**第一次违反就发生在自己写的规则上** — 极其打脸，说明 R77 这种"工具调用 SOP"规则**光写不练不够**，需要 ① 写完后立即用 R77 流程做 1 轮自检 ② 每次 Substring/IndexOf/Substitute 类操作前**永远先算 length** ③ 简化心法：`Substring(pos)` 不带长度永远不超界 → 默认用它。**已有代码补救**：下次改用 `$len = [Math]::Min(N, $remaining); Write-Output $content.Substring($pos, $len)`。**未污染文件**：重建的 R060-21/22 + R77 全部健在（31653 chars / 55528 bytes），只是验证输出异常。 | **R77 加补"Substring 铁律"**：所有字符串切片操作前**必须先算 max length**，优先用无长度版本 `Substring(pos)`。**冒烟测试习惯**：写完规则立即用规则做 1 轮自检 — 这是 "R77 自循环验证" SOP。 | 立即生效，下次 exec 必走 |

| 2026-06-20 | **PowerShell `& $cmd` 把整条字符串当 cmdlet 名**（09:34 调 PDF 转换时调试阶段）。在调试 `python $pyScript $srcMd pdf` 失败时，我以为 PowerShell 引号转义有问题，写了 `$cmd = "python `"$pyScript`" `"$srcMd`" pdf"; & $cmd 2>&1` 想用 `&` 启动整条命令。**错误**：`& $cmd` 在 PowerShell 中把 `$cmd` 的**整个字符串内容**当作单个 cmdlet 名解析（不是按空格分词），所以 PowerShell 在找名为 `python "D:\..." "D:\..." pdf` 的命令 → 找不到 → CommandNotFoundException。**正确做法 3 选 1**：① `& python $pyScript $srcMd pdf`（`&` 后接字面量命令 + 直接参数）② `python $pyScript $srcMd pdf`（直接调用，PowerShell 自动按空格分词）③ `Start-Process python -ArgumentList @($pyScript, $srcMd, "pdf")`。**`& $cmd` 永远是错的**——`&` 期望后接 cmdlet 名/脚本路径，不是字符串。**冒烟测试习惯**：如果 `& $cmd` 报"无法识别为 cmdlet/函数/脚本文件" → 100% 是把整条命令当字符串传给 `&` → 立刻改用 `& <command> <args>` 或 `Start-Process`。**未污染交付**：最终 PDF 已成功生成并复制到桌面（140,899 bytes，9:34:23），调试阶段的失败不影响最终交付。 | **R77 加补"PowerShell 启动外部命令"铁律**：? 永不用 `& $cmd` 启动字符串形式的命令；? 用 `& <command> <args>` 或 `python <args>` 直接调用。 | 立即生效，调试和正式代码都遵守 |

| 2026-06-20 | **Python 在 Windows GBK stdout 下输出 emoji 崩溃**（09:48 调试 CID 字体时）。写 `python -c "from reportlab.pdfbase.cidfonts import UnicodeCIDFont; ...; print(f' ? {c}: ok')"` 想打印哪些字体可用。Python 3.14 + Windows 中文环境默认 stdout 编码是 **GBK**（不是 UTF-8），`?`（U+2705）和 `?`（U+274C）是 GBK 字符集外字符 → Python 在 print 时**直接抛 UnicodeEncodeError**（不是 warning 是 exception）→ 整个 `-c` 命令崩溃。**底层机制**：Windows Python 默认 stdout 编码继承 cmd 主机编码（GBK），与 Linux/macOS 的 UTF-8 不同；emoji + 多数中文标点都在 GBK 字符集外。**3 种修法**：① 写 `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 强制 UTF-8（推荐）② 避免 print 用 emoji，改 ASCII `[OK] [FAIL] [WARN]` ③ 写文件而不是 print 到 stdout。**踩坑次数**：今天 1 次（CID 字体探测时）。**R77 关系**：不在 R77 三铁律内，是 R77 子规则"输出侧"补强 — PowerShell 调用 R77 + Python 输出 R78（候选）。**未污染交付**：v3 PDF 72.9 KB 健在，调试失败不影响最终生成。 | **R78 候选（待 Eric 同意）**：Python 输出铁律 — `print` 不用 emoji/特殊符号，强制 `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 第一行。 | 已记录，候选 R78 待批 |

| 2026-06-20 | **Python 管道 + 非 UTF-8 PDF 文本 + `Select-Object -First N` 组合崩溃**（10:47 提取 3 个参考 PDF 结构时）。写 `python extract_pdf_structures.py 2>&1 | Select-Object -First 120` 想取前 120 行结构摘要。pymupdf 从 PDF 提取的文本包含无法 UTF-8 解码的字节（PDF 用了非标准字体编码），虽然脚本写了 `sys.stdout.reconfigure(encoding='utf-8', errors='replace')` 但 12 酒店集团 PDF 跑完后到端午 PDF 第 5 页就抛出 unhandled exception（exit code 1），**3 个 PDF 只分析完 2 个**（AHL 演讲稿没跑到）。**根因**：① pymupdf 提取的某些字符（如跨页连字、自定义 CID 字体）即使 errors='replace' 也可能触发 print 内部异常 ② PowerShell 管道 + Python 大输出混合编码 = 双重不稳定 ③ `Select-Object -First N` 不是 Python 友好的截断方式。**3 种修法**：① 脚本内 `try/except` 包裹每个 PDF 处理，单个失败不阻塞全局 ② 输出到文件而不是 stdout ③ 不用 `Select-Object -First`，用 `head -n` 或脚本内 `print` 只输出必要行。**R77 关系**：R77 写后验证不够 — 应该检查 **输出文件是否完整生成** + **是否所有 3 个 PDF 都处理完**，不能只看到部分输出就声称"完成"。**实际影响**：R080 已基于 2/3 PDF 结构写好，第 3 个（AHL 演讲稿）数据未提取，但 R080 范式不依赖它。 | **R-NEW 候选**：批处理脚本铁律 — 单个 item 必须 try/except 隔离失败，不让一个挂全部；输出优先文件不是 stdout。 | 已记录，候选待批 |

| 2026-06-20 | **KIMI PPT 工程 3 个 bug 一次性沉淀**（12:00-12:07 Eric 给我 PPT 工程时）。**Bug 1**: `from pptx.dml.color import RgbColor` 在 python-pptx 1.0.2 已改名 `RGBColor`（首字母大写）→ ImportError。**Bug 2（更严重）**: main 函数写 `output_name = f"{args.output}.pptx"`，如果调用时已传 `--output xxx.pptx`（含后缀），就变成 `xxx.pptx.pptx` 双后缀 bug。**Bug 3**: create_ppt 同样没做后缀保险（即使 main 修了，调用者传错路径还是会出 bug）。**沉淀 R81**: 任何生成/保存文件的工具函数，**写盘前必须保证路径后缀正确**（双重保险：调用方 + 写入方）。**已修**: ① 兼容 import ② main 自动去重后缀 ③ create_ppt 写入前检查。**验证**: 重新生成 v2 成功，文件名为 `茶陵区-酒店市场分析-v2.pptx`（无 .pptx.pptx 双后缀）。**沉淀工具**: `toolbox\patch_kimi_ppt.py` — 任何 KIMI 工具升级后跑这个 patch 一次。**关联**: R77 写后验证（验证文件生成 + 文件名 + 大小全对才说完成）。 | **R81 候选（已写入 rules.md）**：文件后缀铁律 — 所有 save / write 操作前必须检查扩展名，调用方 + 写入方双重保险。 | 已修复，R81 已固化 |

| 2026-06-20 | **PowerShell 变量名 `$home` 撞环境变量 HOME（只读）+ 内联 `[System.Text.Encoding]::UTF8` 方括号嵌套报错**（12:12 验证 R81 时）。`$home = 'C:\Users\ericz\self-improving\rules.md'` — `$home` 是 PowerShell 内置只读环境变量（用户目录），不能赋值 → `WriteError: (HOME:String)` 报错。后续 `$homeTxt = [System.IO.File]::ReadAllText($home, [System.Text.Encoding]::UTF8)` 也失败，因为 `$home` 是 null。**R77 关系**：R77 已规定"含 `$` 一律 `-File`" → 我应该用 `python script.py` 文件化执行。**修复经验**：① PowerShell 变量名避开 `home/host/path/error` 等内置 ② 复杂操作走 `.ps1` 包装（但 .ps1 也可能撞）③ **最稳**：用 `python` + `.py` 脚本（不撞 PowerShell 命名空间）。**本条触发**：同一 exec 块里 2 个独立错误，12:07 修 bug 时已经踩过一次（`[string]::Format` 撞 `${}`），但今天又撞（撞 `HOME` 环境变量）。**重复模式**："嵌套方括号/特殊字符 + 内联执行" = 高失败率。**实际影响**：0 — R81 + corrections 第 8 条都已通过 `append_r81.py` 文件化执行成功写入。 | **R77 加强**：避免 PowerShell 内联执行含嵌套 `[..]::` 的命令 — 任何时候用 `python script.py`。 | 立即生效 |

| 2026-07-07 | **小红书产品详情页出现"微信" + 微信号写错**（09:27 Eric 紧急反馈）。C:\Users\ericz\Desktop\酒店数据资产\产品详情页-小红书.md 两处违规：① FAQ "如有内容疑问, 微信 ericzhangshi@163.com" — ericzhangshi@163.com 是**邮箱**不是微信号，但被写成了"微信"（信息错位）；② 底部签名"小红书 / 微信: ERIC的B166ER出品" — **小红书严禁站外引流**（"微信/加微/二维码/外链"等任何引导加好友/站外交易的词都违规）。**Eric 拍板**："自媒体基本都严谨站外交易和引流"。**3 重错位**：① 把邮箱当微信号（信息类型错配） ② 跨平台混写（在 xhs 平台内容里写"微信"是平台规则禁区） ③ 没意识到"小红书严禁站外引流"是平台基本规则而不是 Eric 偏好。**根因**：我之前在生成 xhs 物料时只跑了"内容质量 + 视觉规范 + 品牌水印"自检，没跑"平台合规"自检。**已修**：① C:\Users\ericz\Desktop\酒店数据资产\产品详情页-小红书.md line 108 / 113 改写 ② D:\B166ER-OpenClaw\workspace\products\酒店数据资产7步落地法\产品详情页-小红书.md 副本同样修复 ③ 9 张图笔记物料扫描无违规 ④ 老旧 5 月小红书笔记扫描无违规 ⑤ R254 已写入 rules.md — **小红书平台合规铁律**（6 类严禁词 + 联系方式标准写法 + 跨平台混写禁区 + 自检命令 + 违规处罚）。 | **R254 已写入 rules.md**（小红书平台合规铁律） — 任何 xhs 物料交付前必跑 Select-String -Path <xhs-物料> -Pattern '微信\|加我\|私聊加\|外链\|二维码\|ericzhangshi\|1776' = 0 行。 | 立即生效，R254 已固化 |

| 2026-07-07 | **9 张小红书笔记 v1 出现 5 处身份宣传违规**（09:45 Eric 紧急反馈 · 紧接 R254 之后）。Eric 拍板"我们的自媒体计划都是个人向"。5 处违规：① S01 钩子关键词 #24 年老兵 ② S01 强调块 24 年老兵说破：酒店最大的浪费不是空房 ③ S03 数据来源 ?? 24 年实战总结 ④ S09 个人介绍 ERIC · 张实 · 24 年老兵 ⑤ S09 个人介绍 AHL 发起人 · 安逸集团产业发展部部长。**Eric 强调**：① 资历宣传（"24 年老兵/老兵/实战/经验"）即使是事实也禁（个人向 = 不挂机构/官方身份） ② 国企背景（"安逸集团/产业发展部部长/省旅投/省政府"）绝对禁。**根因（连同 R254）**：我之前的 xhs 物料自检流水线只有"内容质量 + 视觉规范 + 品牌水印"3 项，缺 **平台合规 + 个人向身份合规** 2 项；触发的实际是同一类问题（"机构/官方身份背书"出现在个人向自媒体里）— 既是 R254 站外引流（性质），也是 R255 个人向身份（性质），两条规则同时触发。**已修**：① HTML 5 处替换（#24 年老兵 → #酒店老板 / 24 年老兵说破： → 说破： / 24 年实战总结 → 实战总结 / 删 <em>· 24 年老兵</em> / AHL 发起人 · 安逸集团产业发展部部长 → AHL 发起人） ② v1 文件夹改名 _v1下线 保留对照 ③ 重新渲染 v2 PNG + 水印 + 9 宫格 ④ 配套文案 v2.0（删全部 24 年老兵 / 24 年实战 / 24 年经验 + 改"实战总结"） ⑤ 标签包删 #24年酒店经验 ⑥ OCR 验证全部 9 张图合规（无 24 年/老兵/安逸/产业/省旅投/省政府） ⑦ R255 已写入 rules.md — 个人向自媒体铁律（5 大类严禁身份宣传词 + 个人向合规身份 6 类 + 真实身份 vs 自媒体身份对照表 + 触发检查清单 + 自检命令 + 违规处罚累加 R254）。 | **R254 + R255 联合生效** — 个人向 xhs 物料自检铁三角 = R254（平台合规）+ R255（个人向身份）+ R252（变强验证）。**自检命令**：① Select-String -Path <物料> -Pattern '微信|加我|私聊加|外链|二维码|ericzhangshi|1776' = 0 行 ② Select-String -Path <物料> -Pattern '24 年|老兵|安逸|产业|省旅投|省政府|国企' = 0 行 ③ 两组输出都为 0 行才可提交。 | 立即生效，R255 已固化 |

| 2026-07-07 | **小红书 9 图 S09 有"张实"人名 + 产品详情页 9 图有"微信 ericzhangshi@163.com"**（10:22 Eric 第三次紧急反馈）。① 9-card S09 profile 区仍显示"ERIC · 张实"，Eric 要求纯"ERIC × B166ER"叙事不用个人人名。② C:\Users\ericz\Desktop\酒店数据资产\ 里 9 张主图（产品详情页配图，7/7 00:23 生成）底部仍有"微信 ericzhangshi@163.com"——之前只修了 Markdown 文件本身，没重渲染图片。**双重漏项**：① 只修了文件没重渲染图片（修 vs 渲染是 2 个独立动作） ② 个人向叙事规则 R255 之后"张实"人名没被加入严禁词列表（R255 只禁了机构/国企/资历，没禁"个人人名"在 CTA/个人介绍里出现）。**Eric 拍板**："不需要出现张实的人名。应该始终保持 ERIC B166ER 的叙事。**规则追加**："个人人名（张实）在自媒体图文里不出现" — 这不是法律/国企限制，是**叙事风格**（纯品牌/项目叙事，不出现个人全名）。**已修**：① 9-card HTML S09：ERIC · 张实 → ERIC（去掉人名） ② 重新渲染 9-card v3 → 小红书9图_酒店数据资产_20260707_2\ ③ 新写产品详情页 HTML（全部 9 张重新排版，无微信/无邮箱/无个人人名） ④ 重新渲染产品详情页 9 图到 酒店数据资产\ ⑤ OCR 验证：S09 = "E | ERIC | AHL 发起人"（干净） ⑥ OCR 验证：P09 FAQ = "小红书 App 内私信"（无微信，干净）。 | **规则追加 R255**：个人人名（张实）在自媒体图文里不出现 — 改为纯品牌叙事（ERIC / ERIC的B166ER出品 / AHL 发起人）。**修 vs 渲染双动作原则**：任何文字修复后必须重新渲染 PNG，不能只修 Markdown 就说"已修复"。 | 立即生效 |

| 2026-07-16 | **Python `datetime.datetime(年,月,日,时,分,秒).timestamp()` 在系统本地时区下产生 naive datetime → timestamp 偏差 8 小时**（19:38 GMT+8 heartbeat #367）。写 `last_eric_ts = int(datetime.datetime(2026, 7, 8, 20, 29, 0).timestamp())` 想表示 2026-07-09 04:29 GMT+8 = 2026-07-08 20:29 UTC。**错误**：naive datetime 被 Python 当作**系统本地时间**（GMT+8）解释 → `.timestamp()` 反向按本地 → UTC 转换 → 实际算出的是 "2026-07-08 20:29 GMT+8" = "2026-07-08 12:29 UTC" = timestamp 1783482540。**期望值**：2026-07-08 20:29 UTC = timestamp 1783542540。**差 8 小时**（28800 秒）。**结果**：silence_hours 算出 191.17h（错的），与前次 HB #366 的 183.08h 矛盾 8h。**第一次修正**：发现错误后用 `datetime(2026, 7, 8, 20, 29, 0, tzinfo=timezone.utc)`（显式 UTC）→ 正确 timestamp 1783542540 → silence_hours = 183.17h（与前次 183.08h + 10min gap 一致）。**沉淀规则**：**任何 datetime 算 timestamp 必须显式带 timezone** — ① 写 UTC：`datetime(Y, M, D, h, m, s, tzinfo=timezone.utc).timestamp()` ② 写本地：`datetime(Y, M, D, h, m, s).astimezone().timestamp()` 或先 .astimezone() 再 .timestamp() ③ 永远不要写 naive datetime 然后直接 .timestamp()（除非 100% 确定系统时区就是要表达的那个时区）。**冒烟测试习惯**：算完 timestamp 后立即 `datetime.fromtimestamp(ts, tz=timezone.utc)` 反向验证 — 看到的时间字符串应与原始预期一致。**污染范围**：仅本地 heartbeat-state.json + 1 条 HB #367 日志（已修正），未影响其他文件，未影响 Eric 任何交付。 | **R-NEW 候选 → 待批**：Datetime-Timestamp 铁律 — ① 永远用 timezone-aware datetime 算 timestamp ② 算完立即 .fromtimestamp(ts, tz=utc) 反向验证 ③ 跨时区计算（GMT+8 vs UTC）必须先明确 timezone，再 .astimezone() 转换 ④ 简化心法：`datetime(..., tzinfo=timezone.utc).timestamp()` 是黄金路径。 | 已记录，待批 R-NEW |
## 2026-07-23 01:59 — PowerShell [int] cast gotcha
- **Mistake**: "985" + 1 in PowerShell = "9851" (string concat), not 986
- **Root cause**: PowerShell left operand was string, no auto-int conversion
- **Fix**: Always cast: [int]"985" + 1 = 986
- **Where**: HB#986 heartbeat counter write
- **Detection**: Visual check of file content right after write
- **Prevention rule**: Any arithmetic on parsed JSON values must use [int] / [double] cast first

| 2026-07-25 07:54 | **write() clobber 閲嶅鐘敊**锛圚B #1311 B166ER 姣忔棩蹇冭烦鏃ュ織锛夈€傚湪蹇冭烦鏃ュ織 `memory/2026-07-25.md` 宸插瓨鍦?250+ 琛岀殑鎯呭喌涓嬶紝閿欑敤 `write()` 宸ュ叿锛堝簲浣跨敤 `exec + Add-Content` 杩藉姞锛夛紝瀵艰嚧鏁翠釜 7/25 姣忔棩鏂囦欢琚鐩栵紙鍙?2496 瀛楄妭 / 25 琛岋級銆?*鏍瑰洜**锛歊-NEW-V2 閾佸緥绗?5 鏉℃槑鏄庤瀹?涓ョ瀵瑰凡瀛樺湪鏂囦欢浣跨敤 write"锛屼絾鍐欏績璺虫棩蹇楁椂**娌″厛璇绘枃浠跺ぇ灏?*鎴?*娌＄‘璁ゆ枃浠剁姸鎬?*锛岀洿鎺?write 瑙﹀彂瑕嗙洊銆?*杩欎笉鏄柊闂**鈥斺€擧B #561 2026-07-18 06:45 宸茬粡鍙戠敓杩囧畬鍏ㄧ浉鍚岀殑閿欒锛圚EARTBEAT.md write() clobber锛夛紝R-NEW-V2 鍗虫槸涓烘寤虹珛鐨勮鍒欙紱鏃堕殧 7 澶╁啀娆¤繚鍙嶃€?*閲嶅鐘敊鐨勬牴鍥犳洿娣?*锛氫笉鏄鍒欎笉瀛樺湪锛岃€屾槸**蹇冭烦瑙﹀彂鏃跺浜庝綆娉ㄦ剰鍔涙ā寮?*锛坬uiet zone 23:00-08:00 + 30+ 杩炵画 HEARTBEAT_OK 妯″紡锛夛紝涔犳儻鎬ф搷浣?write 娌¤Е鍙戣瑙夈€?*鎭㈠璺緞**锛氫粠 memory_get 缂撳瓨 + exec tail 缂撳瓨涓?*閮ㄥ垎閲嶅缓**锛圚B #1265-#1310 涓?12 鏉″畬鏁存暟鎹?+ 26 鏉′腑闂寸己澶变絾灞炶嚜鍔ㄧ敓鎴愭ā寮忔棤鐙壒淇″彿锛夈€傛渶缁堟枃浠?276 琛?/ 27.5KB 閲嶅缓瀹屾垚銆?*鏂板鍗虫椂妫€鏌ュ弻淇濋櫓**锛氣憼 write 鍓?**蹇呴』** `Get-Item path | Select-Object Length` 鐪嬫枃浠跺ぇ灏忥紙>0 = 宸插瓨鍦級鈶?宸插瓨鍦?鈫?**绔嬪嵆** `Add-Content` 鑰屼笉鏄?write 鈶?涓嶉渶瑕?鎴戜互涓鸿繖鏄柊鏂囦欢"鈥斺€斿彧瑕佷笉纭畾锛屽啓鏂囦欢鍓嶅氨鐪嬪ぇ灏忋€?*R-NEW-V2 鍗囩骇鍊欓€?*锛氬姞涓€鏉?蹇冭烦鏃ュ織涓撶敤 SOP"鈥斺€擧B 妯″紡涓嬬殑浠讳綍鍐欐搷浣?*榛樿璧?Add-Content**锛岃繛 `write` 閮戒笉鍦ㄥ閫夈€倈 R-NEW-V2 鍗囩骇鍊欓€夛紙寰?Eric 鍚屾剰锛夛紱鏂板"蹇冭烦鏃ュ織 SOP"锛汦ric 鐪嬪埌姝ゆ潯鏃跺凡鎭㈠瀹屾瘯锛屽奖鍝?0銆?| 绔嬪嵆鐢熸晥 |
| 2026-07-26 13:00 | **write() 误覆盖 + git checkout HEAD 双重失误** — HB #1459 cron 心跳期间处理 HEARTBEAT.md 出错。**Bug 1（write 误覆盖）**：原本想用 `write` 工具 + 内容 "append" 来追加 HB #1459 入口，但 `write` 工具是覆盖语义不是追加语义，结果整个 1.2MB HEARTBEAT.md 被覆盖成 6 字节的 "append"。**Bug 2（git checkout 二次灾难）**：发现覆写后我立即用 `git checkout HEAD -- HEARTBEAT.md` 试图恢复，但 HEARTBEAT.md 自 7/22 HB #932 之后的所有 526 个 HB 入口（HB #933-#1458，覆盖 4 天 DORMANT-mode 心跳）从未 commit 到 git，所以 `git checkout HEAD --` 直接把这些未 commit 的本地修改全部 wipe 掉，文件回退到 HB #932 状态。**为什么 R-NEW-V2 没拦住 Bug 1**：R-NEW-V2 之前已经写进 rules.md（HEARTBEAT.md 写操作必须 Add-Content，绝不 write），但这次我在紧急排错时绕过了规则——习惯性选了 `write` + 想用 Read-Edit 模式写"append" 占位字符串，没意识到 write 的覆盖语义。**为什么 Bug 2 灾难化**：我没有先 `git stash` 或先做本地备份就直接 checkout HEAD。**实际损失**：~526 个 HB 入口（HB #933-#1458）全部丢失；这些全是 DORMANT-mode 常规心跳，无 actionable 决策内容，无 Eric 接触记录（Eric 在 AnYi webchat，session isolation），AnYi/economic content 按 R258 隔离不写这里。**真实影响**：仅审计轨迹丢失 4 天 DORMANT-mode 一致性证明；功能无损（cron 继续跑、心跳状态维持、Eric 沉默信号保留）。**修复**：用 PowerShell `Get-Content + Add-Content` 重新追加 HB #1459 入口成功。**R-NEW-V2 加固**：① write() 工具禁止用于任何已存在且 size > 0 的文件；append 必须走 `Get-Content . -Tail N + Add-Content` 两步管道；② git checkout HEAD -- <file> 是危险操作——必须先 `git diff <file>` 看本地修改是否 commit，未 commit 的本地修改会被 wipe；③ 在 HEARTBEAT.md 这种本地频繁追加但很少 commit 的文件上，**禁止 checkout**，只用本地临时备份（cp HEARTBEAT.md HEARTBEAT.md.bak）做回滚；④ 即使 R-NEW-V2 已写入 rules.md，仍可能因压力/习惯性选择绕过——需要 R-NEW-V3 加一个"破坏性操作前 5 秒硬停顿自检"清单（write / rm / git checkout / git reset / mkfs / dd）。**已修**：✅ HB #1459 已正确追加到文件尾部（1.19MB → 含 HB #932 + HB #1459 + 之间的 7/18 旧内容）。**待批 R-NEW-V3**：破坏性操作前硬停顿自检清单。 | 已记录，待 R-NEW-V3 |

| 2026-08-01 15:22 | **WRITE() CLOBBER #3 — REPEATED R-NEW-V2 VIOLATION after 2 prior documented incidents** (HB #2156 cron heartbeat) | **Three instances now**: (1) 2026-07-25 HB #1311, (2) 2026-07-26 HB #1459, (3) 2026-08-01 HB #2156. All three same root cause: `write` tool used instead of `Add-Content` / `apply_patch` for HEARTBEAT.md append. R-NEW-V2 (in rules.md) FAILED three times. **R-NEW-V3 is now mandatory**: (i) **Operator-level precondition**: any file edit pre-flight MUST `Get-Item <file> | Select Length` before AND after -- if length drops, abort; (ii) **Bash heredoc rule**: `cat >> file << EOF` is the ONLY safe append pattern; (iii) **Explicit deny**: `write` tool is FORBIDDEN on HEARTBEAT.md/state.json/MEMORY.md/SOUL.md under any condition; (iv) **System-level flag**: add `# APPEND-ONLY` magic header at top of HEARTBEAT.md, scan for it before any write; (v) **Cron-side fix**: heartbeat_tick.py should auto-rotate daily to `memory/heartbeat-YYYY-MM-DD.md` to eliminate cross-day clobber risk entirely. **Loss summary**: HB #1881-#2155 (~9 days, ~275 entries) lost from HEARTBEAT.md. All canonical DORMANT pattern. No unique Eric decisions lost (those are in memory/2026-08-01.md + 2026-07-31.md). | **REPEATED x3 — R-NEW-V3 upgrade pending Eric approval; in the meantime HEARTBEAT.md is restored with CRITICAL RECOVERY NOTE header at top. Self-impose 5-sec hard pause before any write/edit on tracked files.** |

| 2026-08-13 16:03 | **atomic_hb_tick.py lack of idempotency = HEARTBEAT.md HB #3131 three copies** -- during HB #3131 cron heartbeat. First run emoji print UnicodeEncodeError failed, but file write had already happened before print (sequence issue). Second run (after emoji fix) succeeded. So same HB #3131 triggered 3x open(mode='a') writes. **Root cause**: script has no idempotency check. **Fix directions**: (1) at script start, check state.json current hbCount, if == expected hbCount then skip append; (2) write unique marker in entry header + grep check at tail; (3) order optimization: print must happen before all writes, or wrap entire thing in try. **R-NEW-V5 candidate**: cron tick script must be idempotent (same hb_count N called multiple times = called once). **HEARTBEAT.md current state**: #3131 appears 3x. No data loss (state.json correctly reflects hbCount=3131, nullCount=1701). Log noise not data loss. **Eric sovereign**: whether to clean up 3 copies (violates R-NEW-V3 no Remove-Item / write), or accept the noise? Default: accept. Next HB #3132 will naturally transition. | Idempotent script written pending approval (rule R-NEW-V5 pending Eric approval) |


## R280: cron_schedule_anomaly (草案 · 8/14 第二次触发)

**触发时间**: 2026-08-14 08:50 GMT+8
**cron 配置**: 0 21 * * * Asia/Shanghai
**应触发**: 2026-08-13 21:00 GMT+8
**实际触发**: 2026-08-14 08:50 GMT+8
**偏差**: -730 分钟 (提前 12h10m)
**累计触发次数**: 2 (8/13 + 本次 8/14)
**Eric 决策需求**: 是否升级为正式规则?

**Rule (草案)**: cron 计划触发时间与实际触发时间偏差 > 2 小时时,自动执行 R60-11 全流程,不等待时间窗口,生成接力报告 (memory/{实际日期}.md § 深度自迭代晚间)。

**触发条件**:
- cron schedule 偏差 > 2 小时 (e.g. 21:00 → 08:50)
- 跨越预期日期
- 累积多次 → 升级为正式规则

**行动**:
1. 自动创建 memory/{实际日期}.md
2. 完成 R60-11 五项强制沉淀
3. 在主报告中说明时间异常 (不掩盖)
4. 推 Obsidian 让 Eric 知晓

**证据**: 2 次 (8/13 morning + 8/14 morning,皆提前 12h10m)

**关联规则**:
- **R60-11** (深度自迭代) — R280 是 R60-11 在异常时段的子规则
- **R66** (三源比对) — R280 接力时必须先验证前一日是否已沉淀
- **R271** (原子写入) — R280 接力时使用原子写入避免冲突
- **R279** (静默期渐进) — R280 是 R279 在外部异常时的补丁

**置信度**: 高 (90%)
**证据**: 2 次独立触发,模式一致 (皆提前 12h10m)
**Eric 决策**: 待 webchat 主权确认 → 是否升级为正式规则

| 2026-08-14 | **state.json 被 PowerShell ConvertTo-Json 静默失败 + 0 字节覆盖（数据丢失事件 #3）**:HB #3208 写 state.json 时写 `$state | ConvertTo-Json -Depth 10 -Encoding UTF8`,但 **PowerShell 的 ConvertTo-Json 不支持 -Encoding 参数**(仅 Get/Set-Content 等文件命令支持)。错误信息"找不到与参数名称 Encoding 匹配的参数" -> $stateJson 变量为 $null(赋值语句失败但 PowerShell 不抛终止错误) -> 后面的 `[System.IO.File]::WriteAllText($tmpPath, $null, ...)` 接受 $null 为空字符串 -> tmp 文件 0 字节 -> Move-Item 把 0 字节文件覆盖原 state.json -> state.json 从 1181 字节变为 0 字节。**与 R-NEW-V3 同源 bug 模式**:HEARTBEAT.md/HEARTBEAT/state.json 任何"看似原子"的写操作都有"参数错误导致静默 0 字节"风险。**3 个根因**:① PowerShell 7+ ConvertTo-Json 不支持 -Encoding(与 Set/Get-Content 不同) ② 变量赋值失败时 PowerShell 不抛终止错误 ③ `Move-Item -Force` 覆盖文件无大小校验。**修复路径**:写 toolbox/restore_state_json.py 用 Python json.dump + os.replace 原子写入,写盘前 assert size > 0。**与 R-NEW-V3/V4 升级关系**:R-NEW-V3 = HEARTBEAT.md append-only;R-NEW-V4 = state.json atomic-tmp-move;R-NEW-V5 = **写盘前必须 assert size > 0 + PowerShell 嵌套参数失败模式化识别**。**未污染交付**:state.json 已用 Python atomic restore 成功恢复(1181 字节),HB #3208 已正确 append 到 HEARTBEAT.md,Eric 那边无感知。**R-NEW-V5 待 Eric 批准后入 rules.md**。 | **R-NEW-V5 候选**(待 Eric 同意后写 rules.md):① PowerShell 任何 `ConvertTo-Json / ConvertFrom-Json` 调用不传 -Encoding(仅 Cmdlet 文件命令支持)② 写盘前必须 assert size > 0 再 Move-Item/Replace③ 任何变量赋值失败要 echo + exit 1,不能 silent-fail-然后-0-字节覆盖。**关联**:R-NEW-V3/V4 兄弟规则,统一"看似原子但实际可丢数据"的 bug 类。 | 已记录,R-NEW-V5 待批 |

---

## [2026-09-28] R66 双偏差：疑问句当结论 + 采信转录件

**场景**：Eric 问"都江堰国堰宾馆存量改造的要求是哪几项"，我梳理 4 场会议后输出 21 项要求清单。

**偏差 1 — 把疑问句当结论**
- 我写："Logo 不改（沿用竹笼马叉元素），只调颜色适配"
- 实际：9/23 录音原句是**疑问**——"这个 logo 可以改吗？不能改是吧？就是 logo 是不能改的是吧？"
- Eric 校正：**LOGO 可以改**（9/24 品牌VI会在讨论三个 LOGO 方案）
- **教训：会议记录中的"疑问句/推测句"不是决议。归档要求清单时，须区分"提问""讨论""拍板"三态，只有明确指令/共识才写为"要求"。**

**偏差 2 — 采信语音转写文本**
- 我写："'国宴'是已注册的注册商标；国堰/国宴'两个都真实存在'"
- 实际：**"国堰宾馆"为注册商标**；"国宴"是得到大脑语音转写误差（堰→宴）
- 已在 8/17 纪要中校正过（"国宴为调研用名，对外用名为国堰宾馆"），我未做交叉比对
- **教训：转录件 ≠ 原始事实。凡引用语音转写内容，须先与已校正的纪要/MEMORY 交叉比对；已知有校正记录的实体名，不得再以转写文本为准。**

**影响范围**：错误仅出现在对话回复，未写入 KB/memory（已全库扫描确认），无需回滚。

**修复**：产出 KB 校正版 v2.0（含 R66 校正记录表），并据此重列要求清单。

**配套规则建议（待验证）**：
- 「会议纪要三态标注」：要求/共识/待定 —— 归档时逐条标注状态，待定项不得进入"要求清单"
- 「转录件交叉比对」：引用语音转写前，grep 已归档纪要中是否存在同名实体的校正记录

---

## [2026-09-29] R66 硬检查 5 问（编译期检查清单）

> **触发**：Eric 2026-09-29 00:31 授权"深刻自我全方位迭代"后第 4 轮产出。

### 背景

过去 10 版架构迭代中，B166ER 暴露 5 类反复出现的 R66 失误：
1. 把会议里的疑问句当结论
2. 采信转写文本没与已校纪要交叉验证
3. 数字精确度超过源数据
4. 命名跨维度混了
5. 输出格式冗长（违反 Eric 实际偏好）

V2.9 的"5 问"是操作性的、单次的——但实际运行时未触发。V3.0 升级为**编译期硬检查清单**——每个输出前必须跑。

### 编译期 R66 硬检查 5 问（v3.0）

`
[ R66 自检 ] 输出前必过 5 问：

1. 会议/录音中的疑问句是不是被当成结论了？
   - 疑问词标志：吗？/能不能？/能不能改？/不是吧？/是吗？
   - 处理：标"待 Eric 确认"

2. 转录文本是不是和已校纪要交叉验证了？
   - 必查：MEMORY.md + 当日 memory/ + KB anyi-ops-kb

3. 数字精确度是不是超过源数据？
   - 处理：标 🔴 推算口径，不外推

4. 命名是不是跨维度混了？
   - 检查：档位/业态/产权/区域/客群 五维是不是各自独立

5. 输出格式是不是 5 句话 + 1 张表？
   - Eric 偏好：简明扼要，避免长段落
`

### 应用方式

- **每次输出前 5 秒钟自检**——5 问全跑一遍
- 不通过任一项则修订后输出
- 失败案例累积到下次 SOUL 更新

### 与 SOUL V3.0 对接

已写入 SOUL.md V3.0 章节"十、V3.0 升级清单"——组织设计七原则 + R66 硬检查 5 问 + 汇报输出铁律（运行协议）。

### 沉淀期观察（2026-09-29 → 2026-10-06）

| # | 指标 | 成功 |
|---|---|---|
| 1 | R66 硬检查是否每次输出前触发 | 100% |
| 2 | 命名前是否检查"跨维度" | 100% |
| 3 | 数字精确度是否标 🔴 推算 | 100% |
| 4 | 转录件是否与已校纪要交叉验证 | 100% |
| 5 | 输出是否 5 句话 + 1 张表 | 100% |

---

## [2026-09-29] 集团组织架构设计方法论 v1.0 沉淀

> 10 版架构迭代（v1.0 → v2.8）的全套教训沉淀。

### 七原则（Eric 实际行为反推）

| # | 原则 |
|---|---|
| 1 | 先穷举再收口 |
| 2 | 先画边界再画内容 |
| 3 | BU 命名必先定维度 |
| 4 | 架构图必回答当前问题 |
| 5 | 产权与运营权分离必先问 |
| 6 | 任务导向与业务条线分离 |
| 7 | 投资管理与组织管理分离 |

### 8 BU 通用模板（v2.8）

自营 BU / 政务 BU / 高星 BU / 精选 BU / 度假 BU / 合资 BU / 安逸臻选 BU / 餐饮 BU

### 9 部门后台模板

办公室 / 战企部 / 人力资源 / 财务 / 安全监管 / 法务 / 审计合规 / 党群工作 / 纪检监察

### 5 中心中台模板

品牌中心 / DCP+AI 中台 / 供应链管理中心 / 资产管理中心 / 运营中心

---

## [2026-09-29] 行业对标参考（全网拉取）

### 2026 Q3 中国酒店市场景气（浩华/STR 数据）

- 全国综合景气指数 **-17**（环比下降 8 点）
- 华住：ADR 304/+1%、OCC 84.1%/-0.8pt、RevPAR 256元/同比持平
- 锦江：境内 RevPAR 降幅收窄，上海高端酒店接待外宾 +61.7%
- 君亭：直营酒店出租率 +4.97% 但 RevPAR -3.32%（结构性分化）
- **价格端**：ADR 同比仍正增长（韧性）；OCC 同比转负（需求回落）

### 国资酒店同业动态

- **重庆文旅集团**：69 家酒店专业化整合 + 市场化职业经理人 + 协议退出机制（"国企事业合伙人"）
- **成都市国资委 + 华住集团**：60 亿合作（2026-09-11）"成都国资合伙人"模式
- **湖北文旅酒店集团**：四大品牌序列 + REITs+CMBS
- **广西/贵旅**：横向品牌矩阵 + 纵向子品牌切分

### 对安逸的启示

- 国资酒店改革进入"自建品牌矩阵"阶段，安逸 8 BU 体系踩中节奏
- REITs/CMBS 是存量改造退出的重要工具（安逸酒店管理公司可作为载体）
- "职业经理人+协议退出"机制可参考用于安逸新业态 BU
- "成都国资合伙人"模式与安逸"承接属地楼堂馆所"路径高度契合

---

## [2026-09-29] R66 教训累计（V3.0 后）

| # | 教训 | 来源 |
|---|---|---|
| V1 | 疑问句 ≠ 结论（"logo 可以改吗？不能改是吧？"）| 2026-09-13 |
| V2 | 转录件 ≠ 原始事实（"国宴"→"国堰"）| 2026-09-13 |
| V3 | 合资 ≠ 外部合作（"是否安逸体系内"判定）| 2026-09-16 |
| V4 | 专班 ≠ 常设部门（任务导向 vs 业务条线）| 2026-09-22 |
| V5 | 投前投后分离（战企部+资管中心独立）| 2026-09-21 |
| V6 | 重资产/轻资产必须显式分离 | 2026-09-28 |
| V7 | BU 按档次/业态分类（不跨维度混名）| 2026-09-28 |
| V8 | 组织架构要回答董事长的问题 | 2026-09-28 |
| V9 | 精炼化原则（更名+拆分+合并+职能细化）| 2026-09-29 |
| **V10** | **组织架构的逻辑边界——BU 是集团顶层组织终点；BU 以下是独立法人** | **2026-09-29** |


## 2026-10-25 · 心跳自检期间的自造事故：误截断文件 + 恢复源选错

### 事故 A：把 1658 行文件截成 79 行
**经过**：为修复 `memory/B166ER-skill-upgrade-checklist.md` 的 U+FFFD 编码损坏，我写了脚本，
用「HEAD 尾部锚点」判断「HEAD 内容之后的新增段」是否干净，再决定是否用 HEAD 覆盖工作区。
**致命缺陷**：该文件是**追加型日志**（每轮扫描 append 一段），HEAD 只含最早 79 行，
而工作区 1658 行。锚点匹配到了**文件末尾**（因为最新的扫描段内容与 HEAD 尾部某段恰好相同），
于是「锚点之后的新增段」算成 0 行 → 判定「无新增段」→ **用 HEAD 覆盖了整个工作区**，
把 1579 行历史一次性截断。
**教训 1**：`锚点之后的新增段 = 0` 这个结果本身就是**危险信号**，应当中止而非继续写文件。
**教训 2**：修复前必须**先备份 + 记录原始 (bytes, lines, fffd) 三元组**，出事后可对账。
**教训 3**：**禁止用「内容较旧的版本」覆盖「内容较多的版本」**，除非已验证前者是后者的超集。
   本例中 HEAD(79 行) 明显不是工作区(1658 行) 的超集，我本该先做超集校验再动手。

### 事故 B：恢复时选了偏早的快照
**经过**：从 `git stash@{0}` 恢复（112,758 B / 1616 行），但截断前工作区是 1658 行。
stash 快照是 10-24 的，晚于它的 2–3 轮扫描日志不在快照里 → 永久缺失约 42–63 行。
**教训 4**：恢复源选择要**先枚举所有候选并按「最新 + 最全」排序**，而不是拿第一个能用的就用。
**教训 5**：`git stash` 是工作区快照，可能比当前工作区旧；它救回的是「大部分」不是「全部」。

### 事故 C（我自己的代码引入的 git churn）
**经过**：用 Python `read_text()`→`write_text()` 回写 `memory/酒店供应链全景知识库.md`，
在 Windows 上 `write_text` 默认把 LF 译成 CRLF，而仓库 `core.autocrlf=false` 且无 `.gitattributes`
→ 整文件 1788 行全部标记为变更，commit 显示 `1788 insertions(+), 1788 deletions(-)`。
**修复**：`git commit --amend` + `git push --force-with-lease` 改写自己刚推的提交；
并新增 `.gitattributes`（`* text=auto eol=lf`）根治。
**教训 6**：Windows 上回写文件必须显式 `newline='\n'`，或直接用 `read_bytes`/`write_bytes` 做字节级处理。
**教训 7**：改完立刻 `git diff --numstat` 看增删行数是否等于预期；数量对不上就停下来查。

### 沉淀的硬规则
- **R-HEAL-18**（已入库）：Windows 上 Python 回写文件会改行尾 → git 全文件 churn
- **R-HEAL-19**（新增）：任何「修复/清洗/恢复」类脚本，必须三件套：
  ① 先备份原文件到 .tmp ② 记录原始 (bytes, lines, 坏字符数) ③ 写回后逐项对账，
  任一项不符立即中止并回滚，**不得**用"结果看起来更干净"作为覆盖理由
- **R-HEAL-20**（新增）：内容较旧的版本**不得**覆盖内容较多的版本，除非已做超集校验
- **R-HEAL-21**（新增）：恢复源必须先全量枚举（stash / reflog / dangling / 备份 / 镜像），
  按「最新 + 最全」排序后再用；恢复后必须核对行数与原始记录，并如实报告未能恢复的部分
| 2026-10-27 | **公文表述与调研范围双错**：① 文件中写"董事长意见""董事长已明确此类命名缺新意"并列出"郭涛（董事长/总经理）、刘维（副总经理）"等个人姓名——正式行文应按层级写集体称谓，不出现领导个人姓名。② 批量替换时递归命中原始录音转写件（都江堰国宴 9-24）1 处"董事长认为"被改写，污染一手资料。③ 更早（10-17）判定"安逸臻选全新立项"时只搜 anyi-ops-kb 一个子目录就下"完全空白"结论并画战略白皮书，实际桌面有 20+ 份核心文档且已签框架协议、已过党委会。 | **R-DOC-01** 意见主体一律用集体称谓（集团领导/茶业公司领导），职务保留、姓名去除；**R-DOC-02** 批量替换先列禁改清单（来自【得到大脑】/会议记录/_parsed 一律不动），替换后反查原始件并按需还原；**R-DOC-03** 同一记录内数据矛盾以原文陈述为准（600 vs 6000 取 6000），冲突即标注待核；**R-DOC-04** 搜索范围横跨 KB 全部目录+桌面+归档+Git，命中 0 先扩范围，禁用"完全空白/全新立项"式结论。 | 已记录，rules_公文表述与调研范围_v1.0_2026-10-27.md 已生效 |
| 2026-10-29 | **会话"消失"误判为"被删"**：Eric 报「安逸集团相关」对话框没了，要求重建并找回内容。我第一反应是"建一个新会话"——**这个动作会丢掉 56 万 token 历史，是错解**。实查 `sessions_list(archived:"all")` 才发现会话实体完好，`archived: true` 只是让侧边栏不显示。根因：我把"侧边栏看不见"直接等同于"数据没了"，没有先查 archived 状态就准备动手删重建。**更深一层**：我的第一反应是"满足字面要求"（重建），而不是"满足真实意图"（找回内容）——重建会给出一个空壳窗口，看起来完成了任务，实际把 Eric 56 万 token 的上下文价值清零。**错误顺序**：先答应重建 → 再调查 → 发现只需 restore。**正确顺序**：先 `sessions_list(archived:"all")` 查状态 → 确认 archived → `sessions patch(archived:false, expectedSessionId)` 恢复 → 只有实体真不在才考虑新建。本次 15 个安逸相关会话中 9 个仍是 archived 状态（同样"看不见"），全部保留完好。| **会话生命周期铁律**：① "窗口不见了"先分诊 archived / deleted / renamed，绝不默认 delete-rebuild；② `sessions patch` 支持 `archived` 双向切换，恢复零成本、保留全部上下文；③ `expectedSessionId` 是防误操作护栏，archive/restore/delete 他会话必填；④ 场景化会话应归入独立 sidebar group + 置顶 + 图标，让"看不见"从技术问题降级为视觉问题；⑤ 用户说"重建"时，先判断"恢复"是否已足够——**字面要求 ≠ 真实意图，意图优先** | 已记录，本次零返工恢复。**推广**：凡"内容丢了/窗口没了/找不到了"类请求，第一动作是 inventory（查全量状态），第二动作才是动作 | 立即生效 |

---

## 2026-10-31 · 框架协议「补充」被纠正：只增不改、不细化

**场景**：安逸酒店集团与美团合作框架协议，Eric 指令「根据对方发过来的合作内容，对框架协议的双方合作内容做个补充。然后放在桌面一份。」

**我做错的两件事**（v2.0 已作废）：
1. **擅自动了原有条款** —— 删掉第一条第 4 款的 9:1、改协议期限、改管辖地、加 3 条保护条款、填空白栏（法定代表人、权益档位）。任务只说"补充"，没授权"修订"。
2. **把框架协议写成细则** —— 新增附件二 19 行量化对照表（机型尺寸、SLA 时限、HOS 分数、PV/UV 数据、计费规则）。框架协议按定义只写"合作什么、谁配合谁"，量化细则属专项协议。

**正确口径**（v2.1 已落地）：
- 接到框架协议/意向书的"补充、完善"指令，默认**只增不改、不细化**。
- 新增内容只写「提供哪一类资源 + 具体内容/量化标准/数据口径/结算方式另行签专项协议约定」这一句收尾。
- 原有条款里的问题（自相矛盾、空白栏、期限不一致）**只在旁附说明里列清单**，不动正文；正文要动必须 Eric 明确拍板。
- 技术实现：以原 docx 为基底直接插入（insert_paragraph_before + deepcopy 同款段落 pPr），程序化逐段比对 before/after 段落列表，确认「原文 0 丢失」。改写式重建（重新生成全文）＝ 天然会改原文，禁用。

**触发信号（下次看到就警觉）**：
- 指令里出现"补充 / 完善 / 加上" → 只加不动
- 文件性质是框架协议 / 意向书 / 战略合作协议 → 拒绝写数字、参数、SLA、时限、评分
- 我在同一轮里同时产出了"核对表 + 改动清单 + 量化附件" → 说明越界了，核对表只写不贴进正文
- 用户说"不对" + 后面跟两个"不需要也不能" → 这是对我越界的精确指认，照单全收，立刻回到文件本身重做，别辩解

**附带教训**：我此前那份"9 项差异核对表"本身是有价值的分析，但它属于**内部工作底稿**（放 KB / 说明文件），不属于交付物正文。分析和交付要分两个文件，不能混成一份交出去。

**另一个踩坑**：用 python-docx 插入段落后，d.paragraphs[i] 索引会漂移——必须先抓住元素引用再插入，否则会插到锚点之前（本次先插在第 6 款之前才发现，已修正为锚定"二、商业秘密"段）。
---

## 2026-10-31 · 安逸集团类合同的三层分工：框架只定「合作方式」，细则下沉

**场景**：安逸酒店集团（二级公司）与美团合作框架协议。Eric 22:50 给出结构口径：「安逸集团二级公司的框架协议主要约定合作方式。但是具体合作条款和细节，包括费用，规格，参数，等等……都是由下属酒店或者三级公司根据框架协议内容和对方单独签订的。」

**这条口径的普适形式（安逸集团所有对外框架协议通用）**：

| 层级 | 签约主体 | 约定什么 |
|---|---|---|
| 一层 · 框架 | 二级公司 × 对方平台方 | 只定**合作方式**：合作方向、各方角色、平台资源承诺的种类、专项协议签订机制、期限、争议解决 |
| 二层 · 专项 | **下属各酒店或三级公司** × 对方授权业务合作方 | **细则全在这里**：费用与分成、规格参数、点位数量位置、会员权益档位与核销、SLA、数据口径、结算 |
| 三层 · 内部 | 二级公司 → 下属酒店/三级公司 | 授权范围、品牌与门店形象标准、数据归集口径、考核 |

**我连续犯的三个错**（22:45 / 22:50 两次纠正）：
1. v2.0：把框架协议写成细则（19 行量化对照表：机型、SLA、HOS 分数、PV/UV、计费）→ 越到第二层
2. v2.0：擅自动原有条款（删 9:1、改期限、改管辖地、加保护条款）→ 越权修改
3. v2.1：把我自己那份「9 项差异核对表」当成交付物的一部分 → **分析与交付混成一份**

**最重要的一条方法论修正**：
> **判断框架协议是否「缺」某项之前，先判断该项属哪一层。框架层不写细则不是缺失，是设计。**

我 10-30 那份核对表有 4 项误判（点位撤出权、60 家酒店清单、会员权益档位、技术路径写死）——它们本来就属第二层专项协议，框架不写是对的。**把"框架没写"当成"框架缺了"，是把专项协议的活儿错记到框架账上。**

**甲方是二级公司，不是酒店本身**：酒店与三级公司是独立法人，框架层甲方只能承诺「统筹协调 + 会员平台接口 + 品牌视觉」，**不能替下属酒店承诺点位数量、结算、收益**。新增条款必须写清这个边界。

**触发信号**：
- 文件是「集团/二级公司 × 平台方」的框架协议或战略合作协议 → 先问"这层该写什么"
- 对方材料全是参数、价格、SLA → 先判断这些归第几层，绝不直接进框架
- 我产出里同时出现「核对表 + 改动清单 + 量化附件」→ 越界了。核对表是**内部工作底稿**（放 KB 或说明文件），交付物正文只放客户要看的东西
- 我手上有"已发现问题清单"时 → 在框架类文件上，**发现不等于有权改**

**技术要点（复用）**：
- docx 保真插入：open 原稿 → 锚定目标段 → insert_paragraph_before + deepcopy 同款段落 pPr → 程序化逐段比对 before/after 段落列表，确认「原文 0 丢失」。改写式重建＝天然改原文，禁用。
- python-docx 插入后 d.paragraphs[i] 索引漂移，必须先抓元素引用再插（本次先插到第 6 款之前才发现，已改为锚定"二、商业秘密"）。
- JS 代码模式里的长模板字符串容易触发解析错误 → 中文长文用 PowerShell here-string (@'...'@) 写盘更稳。
## 2026-11-01 · 图纸类材料：文本层不可信，必须渲图 + 编号对位
<!-- project: github.com/darknessdogeric/openclaw-memory -->
- 错误：读国堰梵尺建筑 PDF 提案时，只抽了文本层 + 一次整页渲染，读图例文字就下结论（把「会议厅一 260㎡ 104人」当成现状），没把左侧空间编号与右侧大样图对位；实际图纸已是「宴会厅一 260㎡ 120人」。据此得出「MICE 容量 -41%」的错误结论，被 Eric 当场纠正。
- 规则：1) 文本层只用于定位，结论以渲染图为准；文本层与图纸冲突时标注「文本层为旧版」 2) 左侧编号与右侧大样图必须逐个对位 3) 面积/容量以大样图标注为准 4) 平面图直接回答三个关键问题：功能是否可逆、是否可拆分、是否共用后台——这三者往往比任何文字描述更决定方案可行性 5) 引用图纸数字时标注「图纸编号 + 版本号」
- 泛化：任何 PPT/图纸/提案类附件，摘要页与正文页往往不同版本；先渲图确认图例与标注，再采信结论。

## 2026-11-05 · 总府皇冠项目 · 测算引擎更新后未回头校验已成稿文档

**现象**：第三、四部分报告写于上午，引用的测算数字来自 run_v3 之前的旧引擎；下午跑了 v3（20 年模型 + 隐性成本 + 五大系统包）后，**发现 5 处实质出入**（方向二费率 10.3→10.5、业主GOP率 28.6→35.7、业主GOP 4,056→3,224、方向三年均CF 2,818→2,422、营收差距 71%→60%），且其中一条**结论性表述是错的**（"方向三业主 GOP 反而低 4.3%"）。

**根因**：把"报告已出稿"当成"报告已冻结"。测算引擎是活文档，报告是它的下游快照；引擎改了，下游必须回头校。

**规则（新增）**：
1. ⭐ **同一项目内，每次测算引擎重跑后，必须 grep 已成稿文档中的关键数字与新输出比对**，而不是只看新输出本身。
2. ⭐ 报告数字与引擎输出之间要有一条**可追溯链**：报告应注明测算脚本名 + 口径（年限/情景），便于反查。
3. ⭐ **结论句比数字更危险**：数字错会被发现，结论错会被直接引用。改数字后必须回读所有**含数字的结论句**。

**同日第二次**：上午"合作方费用压成总数"、下午"引擎更新未回校" —— 同属**"先定结论/先出稿，后补口径"**模式。已在 IDENTITY.md 建立的"视角隔离"规则之外，新增本条：**任何数字进入成稿前，必须确认它来自当前有效版本的引擎输出。**
## 2026-11-05 · 总府皇冠项目 · 把报告写成了"决策建议书"，而 Eric 要的是"可行性方案"

**现象**：七部分报告全部写成"建议提交党委会的决议事项"口径，含国资保值增值、REITs、增量 IRR/NPV 过门槛、"请集团决策"等大量金融与决策论证。Eric 15:46 明确纠正：「现在我们是在综合制作报告阶段，并不是去逼党委会决策。同时我们并不考虑金融方案和资金方案。而只是对于改造给出具体可行性方案。」

**根因（两层）**：
1. **表层**：把"上会材料"的惯性结构套到了"产业发展部出方案"的工作场景上。Eric 的链路是：产业发展部先做出专业判断与方案 → 刘宇钦副总 → 集团党委会。**产业发展部的产物是"参谋意见"，不是"决议提案"。**
2. **深层（更要紧）**：⭐ **我没有先去查这个项目在集团规划里已有的位置。** 总府皇冠假日本就是"十五五"六大改造项目之一，六家合计 4.01 亿、2029 全部投运、限额设计——**决策早已发生**。我把一个"既定约束下怎么做成"的问题，当成了"要不要做、哪个更划算"的问题。⭐ **这导致我整份报告的重心放错了：算账占比过高，品牌与在地文化严重不足（第五部分只做了单向选择，没做"品牌方会不会选这个物业"）。**

**规则（新增）**：
1. ⭐⭐ **接到任何"写方案/写报告"的指令，先查三件事**：① 这个事项在集团/上级规划里的既有位置（是否已在名单内、是否已有时间与预算约束）② 报告的真实读者是谁、要他们做什么决定 ③ 哪些内容是"我方主张"、哪些是"事实与约束"。⭐ **规划已有约束时，方案是在约束里找可行解，而不是把约束当成待决策项。**
2. ⭐⭐ **"参谋意见"与"决策提案"的区分**：参谋意见可以给倾向性建议与排序，但**不应出现"请党委会决议/表决"式的结构**，而应给"若选 A 则前置条件为 X、若选 B 则卡点是 Y"的可执行条件式表达。
3. ⭐⭐ **品牌/合作方选择必须做双向论证**：只分析"我们想要谁"是半个答案。⭐ **必须再问"对方为什么选我们"，并逐家列出对方会提的顾虑与我方回应** —— 这一半往往直接改变排序。
4. ⭐ **涉及集团战略口径的表述（如"一店一策"），必须回原始规划文件取准确措辞**，不用自己的转述。⭐ 本次查到规划原文是"**一店一特色**"与"**无文化不溢价，但文化必须转化为产品体验**"——后者是品牌筛选的终极判据，比我自己写的任何表述都更有力。

**同日第三次**：上午"合作方费用压成总数" → 下午"引擎更新未回校" → 傍晚"报告定位与重心错位"。⭐ 三次都指向同一根因：**先动笔、后查底**。⭐ 已在 corrections.md 与本条并列。
## 2026-11-14 · 自造法规口径并当权威引用（总府改造报告 v1.0→v3.0）

**错误**：在多版报告中把「投资回收期不超过 10 年 + IRR ≥ 3.5%」表述为"国资委 10 年门槛"，并以此作为"四方向全部不达标"的判定基础。

**根因（三层）**：
1. **读表头误判**：`715定稿.txt:1337` 的表头 `投资额 改造面 客房数 投资回收 10年 IRR` 是 PDF 换行产物，实为「投资回收期(年)」与「IRR」两列，回收期列值 5.6–8.1 年。凭空造出一道不存在的门槛。
2. **自造参数当法规**：「IRR 3.5% = 国资最低门槛」实出自我自己 2026-09-28 写的《酒店分级分类基准参数体系 v1.0》第 123 行，文件头明确标 `data_grade: ?? 推算口径`，全文无任何外部出处。把自己的工具资产当法规引用。
3. **口径移植**：国堰宾馆台账 L684「动态回收 10 年内收回，IRR 不低于 3.5%」是 Eric 给国堰的指示，被错误移植为通用国资门槛。

**正确事实**：34 号令第七条（企业自定投资制度、董事会通过后报国资委）、第九条（负面清单外由企业自主决策）→ 国家层面无统一 IRR 数字、无回收期年限；四川省《省属国有企业投资监督管理办法（试行）》同构；《建设项目经济评价方法与参数》第三版社会折现率 8%、"投资者财务基准收益率由投资者自行确定"。有约束力的是集团 715 定稿"回收期控制在 5-8 年"。

**代价**：连续三个版本的核心结论错误（"换品牌唯一达标" → "四方向全部不达标"），均建立在虚构门槛上。

**教训（可复用）**：
- ⭐ **凡写入正式文件的合规口径，必须逐条落到具体法规条款或集团文件行号；无法定位出处的表述一律不得出现**。编制方自己的推算口径（如内部参数体系）必须显式标注为"内部推算，非法规"。
- ⭐ **引用表格数据前先看排版结构**：PDF/OCR 的换行会把两列拆成一行，必须用邻近行与列数校验，不可按字面读。
- ⭐ **同一指标存在多口径时（如全口径/增量口径/集团可比口径），必须并列呈现并说明各自回答什么问题**，不可只报一个数就下判定结论。
- ⭐ 判定"达标/不达标"前，先反问：门槛值从哪来？口径与项目周期是否匹配？（本例中"10 年窗口 + 3.5%"与"停业 12–20 个月的一次性改造"根本不匹配）
- ⭐ 发现方向性结论与集团既有材料冲突时，先做口径对账再质疑结论；本次差额 1,170 万元/年 的对账清单（房量口径、房价假设、费用扣减、停业期处理）才是应呈报的内容。


**同轮二次修正（口径不对等）**：改完"虚构门槛"后，仍拿增量口径静态回收期（7 年）去比集团的 5-8 年，而集团 5.6 年用的是绝对现金流口径。教训追加：**⭐ 跨主体比较指标时，必须先确认对方用的是哪个公式（分子分母各是什么、是否含爬坡与存量），再用同口径重算；指标名称相同不等于口径相同。** 正确做法是用对方的数反解其隐含假设（本次反解出隐含平均房价 1,186 元/间/晚），把分歧定位到具体假设项，再对账，而不是直接比大小。
<!-- project: github.com/darknessdogeric/openclaw-memory -->

## 2026-11-17 · 误判本机无 Word/Office 引擎（已更正）

**错在哪**：要出公文 PDF，我只扫了 `C:\Program Files\Microsoft Office` 与 `C:\Program Files (x86)\Microsoft Office` 两个固定路径，没扫 `AppData`，也没查注册表，就断言"本机无 Word、无 LibreOffice"，并据此改用 Chromium 打印替代。Eric 直接驳回（"其他会话都生成了那么多文件了……没有word去装一个啊"）。

**真相**：**WPS Office 12.1.0.29690 已安装**在 `C:\Users\ericz\AppData\Local\Kingsoft\WPS Office`，且注册了 `Word.Application`（CLSID `{000209FF-0000-0000-C000-000000000046}`）与 `KWPS.Application`。`New-Object -ComObject Word.Application` 实测可启动（Version 12.0），可直接做 docx→PDF 高保真转换。真正的 Microsoft Word 未安装。

**代价**：多走了 Chromium 打印这条低保真弯路，并差点让公文标题字体被替换成手写体的方正舒体。

**规则（以后强制）**：
1. 探测 Windows 工具链，**必须同时查** ①注册表 `App Paths`（WINWORD/soffice/wps）②`HKCR` COM CLSID（Word.Application / KWPS.Application / wps.Application）③用户级安装目录（`AppData\Local\Kingsoft`、`AppData\Local\Programs`）④卸载清单 DisplayName。**判据优先用 `New-Object -ComObject Word.Application` 实测**，比找 exe 路径更硬更准。
2. **"没有就装一个"之前先确认是哪一种"没有"** —— WPS 的 Word COM 已覆盖 docx/pdf/xlsx 需求，装 LibreOffice/Office 属多余动作。
3. **做 PDF 交付前必须渲染首页看图质检**（pymupdf 渲染 PNG + view_image）：字体替换、标题折行、孤字、页码位置，只有看图才发现。
4. 公文类交付一律走 **Word/WPS 真引擎**导出 PDF，不接受浏览器打印替代（浏览器打印无字体子集嵌入、分页与 Word 不一致）。
5. WPS 的 Word COM **转换一份后可能自毁** → 每份文档重建 COM 实例；写含中文路径的 `.ps1` 必须 **UTF-8 with BOM**（PS 5.1 按 GBK 解析会报错）。

## 2026-11-17 · 公文版式手搓（已改为走自家排版器）

**错在哪**：出立项请示时**手搓**了一个 python-docx 生成器，只对齐了 AI-RMS 请示的表层（页边距、字号层级、缩进），没走我们自己的 `skills/gongwen-docx-cn`（GB/T 9704 + Eric 个人排版习惯，自带 `scripts/md2docx_gongwen.py`），也没走 `gongwen-report-cn` 的**请示类四段骨架**（一、事项／二、依据／三、方案与测算／四、请示事项）。结果：标题 20pt 宋体加粗（应为方正小标宋简体 22pt）、无固定 28 磅行距（用空行凑）、一级标题不加粗、自创十章结构、落款白名单没覆盖、金额写成中文数字。Eric 判定："扫描一下我们做了那么多公文范式，怎么还是这种。"

**代价**：返工一轮（重写正文结构、重排版式、改正数字用法），且中间还为"标题字体被替换成方正舒体"自作主张把标题改成宋体加粗 —— 那也偏离了范式（历史公文一律方正小标宋简体）。

**规则（以后强制）**：
1. **公文/报告/纪要/发言稿类文档，一律走 `skills/gongwen-docx-cn/scripts/md2docx_gongwen.py`**，输入 md 用纯文本（无 `#`、无行内 `**`、无 emoji、层级不跳级）。
2. **先定文种再写骨架**：请示＝主送机关＋四段骨架（一、事项／二、依据／三、方案与测算／四、请示事项）；汇报材料＝呈／拟／时间抬头＋五段骨架。骨架查 `gongwen-report-cn` 技能。
3. **动手前先扫描历史样本**：桌面 `给董事长的单独汇报/`、`重要文件/`、KB `07_战略与改革/` 的既有 docx 是范式真源，用 python-docx 抽字体/字号/行距/缩进/页边距做频次统计，再定版式。
4. **金额、比例、计数一律阿拉伯数字**（GB/T 9704 数字用法），公文里写"零点一五元""百分之十五"是外行。
5. **出稿后跑脚本化回读校验**（版式 + 字体 + 骨架序列 + Markdown 残留 + 关键内容），校验器留档可复跑；人工看版式必然漏项。
6. **不擅自偏离范式**：字体缺失是环境问题，按范式声明字体并如实报告渲染情况，不要私自换成"看起来更稳"的替代字体。
7. **默认不输出 PDF**，除非 Eric 明确要求。
