---
name: poster-light
description: 哲思金句海报生成器（HTML+CSS+Playwright，复用 source-matrix-infographic 的 PROBE/FITJS/截图口径，不另造质检器）：把一句金句做成有光学隐喻的暗场海报 —— 垂直锥形光柱中的逆光人形剪影，命题三句用光学语义排版（核心句=亮色实体，次级句=半透明退后，否定句=空心描边）。输出 3:4 与 9:16 两版 2x 高清 PNG。触发：做一张海报、金句海报、哲思海报、认知笔记海报、朋友圈海报、小红书海报、竖版海报、站在光里、海报生成、视觉输出、把这句话做成图。
---

# poster-light

位置：skills/poster-light/scripts/make_light_poster.py

    python skills/poster-light/scripts/make_light_poster.py

输出：output/poster_light/light_3x4.png（2160x2880）、light_9x16.png（2160x3840）及同名 HTML。

## 设计骨架（可复用）

1. **主视觉**：一束自上而下的垂直锥形光柱（beam ＋ beam2 双层 ＋ 顶部 halo ＋ 地面 pool 光斑 ＋ 微尘）
2. **主体**：逆光人形剪影（SVG path，非图片），**必须落在光柱正中**（由构图探针断言守住）
3. **文案三段递进**：用光学语义承载语气差 ——
   - 核心句：亮色实体 ＋ 发光 text-shadow
   - 次级句：半透明冷灰（退到背景）
   - 否定句：color:transparent ＋ -webkit-text-stroke 空心描边（表达「空、未着实体」）
4. **落款**：顶部 kicker ＋ 底部 foot 双端对齐，B 标统一用 & 连接

## 纪律

- **CSS 里的数值一律走 CSS 变量 + 字符串替换，禁用 % 格式化** —— CSS 含 left:50% 与 100%，与 %-格式化混用必炸（已踩两次）。
- **硬质检只证明「不坏」，不证明「好看」** —— 必须人工视觉核验（view_image 看缩略版，单任务 ≤2 张）。
- 视觉预算：先看 3:4 主版定构图，9:16 用**程序化构图探针**核验（人物与光柱的横向偏差、人物占舞台高度比例、阶段与文案间隙），不靠肉眼盲改。
- 人形剪影比例：viewBox 200x440，头 rx18/ry22，肩宽约 74（身高的 1/6），腿必须分开并收窄 —— 比例错就会变成「保龄球瓶」。

## 已知

- PROBE 的「最大死白」对非信息图版式无意义（其 box 选择器只认 .card/.note-box/.stack/.tdef），本页改用构图探针判断。
- 生成器输出版式参数集中在 PRESET 字典，改比例只改该字典。
