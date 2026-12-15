# -*- coding: utf-8 -*-
import sys, io, os
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
P = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
lines = io.open(P, encoding="utf-8").read().split("\n")
log = []

for i, L in enumerate(lines):
    if L.startswith("| **4 |") and "复制" in L:
        lines[i] = ("| **4 | **赛道复制** | 12–24 个月 | 复制到科幻／国风／潮玩等第 2、3 条赛道；把模式复制给其他中国 IP 公司；Pre-A 融资 "
                    "| 第 2 条赛道商品动销 ≥30%；To B 收入占比 ≥20% |")
        log.append("roadmap-4")
    if L.startswith("| **5 |") and "规模化" in L:
        lines[i] = ("| **5 | **平台开放** | 24–36 个月 | 供给侧接入规则上线；国内文化内容团队入驻；全球授权与发行；净利转正 "
                    "| 接入团队 ≥20 家；第三方内容供给占比 ≥50%；净利转正 |")
        log.append("roadmap-5")
for i, L in enumerate(lines):
    if "首期 6 个月现金需求" in L:
        lines.insert(i + 1, "   平台化阶段另需**平台规则与结算系统**的投入（接入方合同模板、分成清算、跨主体数据合规），建议单列 ¥40–60 万，计入阶段 2 Seed 用途的「合规法务保险」科目。")
        log.append("platform-cost")
        break

io.open(P, "w", encoding="utf-8").write("\n".join(lines))
print("patched:", log)
print("lines:", len(lines))
