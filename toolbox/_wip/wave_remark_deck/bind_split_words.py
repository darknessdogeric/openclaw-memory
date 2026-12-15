# -*- coding: utf-8 -*-
"""把断点处的两字词用不换行空格绑定：|上一行末尾| + 单字 -> 上一行末字 + NBSP + 单字
   直接改 Markdown 源，再重新生成 DOCX，保证 md 与 docx 一致。
"""
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
NB = "\u00a0"
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
HITS = [
 ("径", "2026-10 / 2026-01 同上；媒体访谈口"),
 ("成", "Panda Merchandise 商品线 角色变现 商品毛利 + 授权分"),
 ("容", "授权 IP 内容线 为授权 IP 方产内"),
 ("创", "文博与城市文化线 主题策展与征集共"),
 ("品", "潮玩文创线 盲盒、谷子、收藏"),
 ("产", "To B 内容代工 为企业客户批量生"),
 ("告", "商业频道、不开广"),
 ("比", "平台 第三方内容供给占"),
 ("流", "商业 线下场次与单场客"),
 ("方", "60 天 防止自己降级为纯出资"),
 ("证", "14 天 成本模型的基石，须自"),
 ("品", "潮流文创与潮玩 盲盒、谷子、收藏"),
 ("道", "动销率 ≥30% 衍生品设计与生产 潮玩品牌与零售渠"),
 ("任", "8 To B 保险与赔偿责"),
 ("询", "9 跨境资金与税务 汇款延迟、税务问"),
 ("万", "丝/商单 >10"),
 ("科", "2026-09  当年✓ 中新网/百度百"),
 ("经", "8,000 万美元 2026-03-18  当年✓ 投资界/新浪财"),
 ("果", "—  无数据✗ 公开检索无结"),
]

def patch(path):
    lines = io.open(path, encoding="utf-8").read().split("\n")
    done = []
    for ch, tail in HITS:
        hit = False
        for L in (tail, tail[-10:], tail[-7:], tail[-5:], tail[-4:]):
            for i, ln in enumerate(lines):
                if L and L in ln:
                    pos = ln.find(L) + len(L)
                    if pos < len(ln) and ln[pos] == ch:
                        lines[i] = ln[:pos] + NB + ln[pos:]
                        done.append((ch, L[-8:]))
                        hit = True
                        break
                if hit:
                    break
            if hit:
                break
    io.open(path, "w", encoding="utf-8").write("\n".join(lines))
    return done

for f in sys.argv[1:]:
    p = os.path.join(D, f)
    if not os.path.exists(p):
        print("MISSING", f); continue
    d = patch(p)
    print("%-58s patched %d / %d" % (f[:58], len(d), len(HITS)))
    for x in d:
        print("     ", x)
