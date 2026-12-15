# -*- coding: utf-8 -*-
"""商业计划书 v2.1 -> v2.2（平台化定位）：逐步骤容错，报告命中情况"""
import sys, os, io, traceback
sys.stdout.reconfigure(encoding="utf-8")
D = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划"
SRC = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.1_2026-12-13.md")
DST = os.path.join(D, "RemarkAI_波浪新文化_合资商业计划书_v2.2_2026-12-13.md")
lines = io.open(SRC, encoding="utf-8").read().split("\n")
log = []

def fx(sub, start=0):
    for i in range(start, len(lines)):
        if sub in lines[i]:
            return i
    return -1

def step(tag, fn):
    try:
        fn()
        log.append("OK   " + tag)
    except Exception as e:
        log.append("SKIP " + tag + " :: " + str(e)[:120])

def s_title():
    i = fx("# Remark AI 与 波浪新文化"); assert i >= 0, "title not found"
    lines[i] = "# Remark AI 与 波浪新文化 文化内容输出平台 商业计划书"
def s_version():
    i = fx("**版本** v2.1"); assert i >= 0, "version not found"
    lines[i] = lines[i].replace("v2.1", "v2.2")
def s_changelog():
    i = fx("v2.1 新增"); assert i >= 0, "changelog anchor not found"
    lines.insert(i + 1, "> 7. **v2.2 重构（2026-12-13 20:39 Eric 校正）**：本项目**不是儿童内容项目**——儿童只是第一条赛道。整体定位改为「**文化内容输出平台**」：一套可复制的「内容工业化流水线 + 商品化 + 线下 + 授权 + To B」方法论与中台，供国内文化内容创作团队以**供给侧**接入。新增第十七章（平台结构、六条赛道矩阵、三阶段路线、供给侧接入规则、平台抽成结构、平台指标与退出逻辑）；执行摘要、定位陈述、路线图、KPI 看板、内容矩阵同步改口径。")
def s_exec():
    i = fx("**结论先行**"); assert i >= 0, "exec anchor not found"
    lines[i] = ("**结论先行**：**这件事值得做，但它的正确形态不是一个儿童内容项目，而是一套「文化内容输出平台」。** "
                "儿童内容只是第一条赛道，用来把流水线跑通；真正要建的是一条可复制的路径——**内容团队接入 → 低成本验证 → 商品化／线下／授权变现 → 平台抽成 → 供给扩容**。"
                "波浪的资产（IP 关系、线下运营、商品供应链、授权与策展经验）是这套系统的内容与落地底座，Remark AI 提供 AI 产能与北美渠道（待核），"
                "Eric 提供编排架构、资本、平台规则与 To B 体系。**跑通的是方法论与流水线，不是某一个 IP。** "
                "三者叠加的正确打法仍是：先用可撤销服务协议跑通第一条赛道并对 Remark AI 做反向尽调，证据到位才给股权，且平台在没有 Remark AI 的情况下也必须能活。")
def s_position():
    i = fx("**四个不可回避的事实**"); assert i >= 0, "four-facts anchor not found"
    lines[i:i] = ["### 1.1 定位陈述（v2.2 校正）", "",
      "> **WAVE MOON（暂定名）：文化内容输出平台。**",
      "> 面向国内文化内容创作团队与 IP／品牌／文旅／海外需求方，把「一个内容从选题到变现」做成可复制的工业化流水线："
      "**多智能体生产 + 验证漏斗 + 数据看板 + 商品化与线下 + 全球分发与授权**。",
      "> 儿童内容是第一条赛道（用来验证流水线），不是业务边界；平台的终局是——**模式跑通后，国内文化内容创作团队都能以供给侧接入，"
      "用平台的产能、分发与结算能力做生意**。", ""]
def s_chapter():
    i = -1
    for k in range(len(lines)):
        if lines[k].startswith("## ") and "风险" in lines[k] and "登记册" in lines[k]:
            i = k; break
    assert i >= 0, "risk heading not found"
    NEW = io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "platform_chapter.md"), encoding="utf-8").read().split("\n")
    lines[i:i] = NEW
def s_roadmap():
    i = fx("| 4 | **复制**"); assert i >= 0, "roadmap row4 not found"
    lines[i] = ("| 4 | **赛道复制** | 12–24 个月 | 复制到科幻／国风／潮玩等第 2、3 条赛道；把模式复制给其他中国 IP 公司；Pre-A 融资 "
                "| 第 2 条赛道商品动销 ≥30%；To B 收入占比 ≥20% |")
    j = fx("| 5 | **规模化**"); assert j >= 0, "roadmap row5 not found"
    lines[j] = ("| 5 | **平台开放** | 24–36 个月 | 供给侧接入规则上线；国内文化内容团队入驻；全球授权与发行；净利转正 "
                "| 接入团队 ≥20 家；第三方内容供给占比 ≥50%；净利转正 |")
def s_kpi():
    i = fx("| 商业 | To B 签约客户数"); assert i >= 0, "kpi row not found"
    lines.insert(i + 1, "| 平台 | 接入团队数（供给侧） | 0 | 3 | ≥20 |")
    lines.insert(i + 2, "| 平台 | 第三方内容供给占比 | 0 | 10% | ≥50% |")
def s_matrix():
    i = fx("| **授权 IP 内容线**"); assert i >= 0, "matrix row not found"
    lines[i + 1:i + 1] = [
      "| **科幻/文学 IP 线** | 科幻宇宙视觉化、沉浸展览 | 把文学 IP 变成内容与衍生 | 展览 ＋ 衍生 ＋ 授权 | 波浪刘慈欣宇宙运营经验 |",
      "| **国风非遗线** | 非遗当代化联名 | 文化资产的产品化 | 商品毛利 ＋ 授权 | 羌绣／扎染／蜀锦供应链 |",
      "| **文博与城市文化线** | 主题策展与征集共创 | 公共文化项目的内容化 | 政府与文旅预算 ＋ 衍生 | 三星堆大赛模式可复制 |",
      "| **潮玩文创线** | 盲盒、谷子、收藏品 | 把角色变成可收藏物 | 商品毛利 ＋ 授权 | 波浪衍生品设计与生产 |"]
def s_action():
    i = fx("| 7 | 定 Moonbug 会面边界"); assert i >= 0, "eric action row not found"
    lines.insert(i + 1, "| 20 | 起草《供给侧接入规则与标准合同模板》（准入、权利链、账号与数据、分成、质量红线、退出） | 30 天 | 平台化的第一份正式规则文件，没有它就开放不了 |")
def s_cost():
    i = fx("**首期 6 个月现金需求**"); assert i >= 0, "cash paragraph not found"
    j = i
    while j < len(lines) and not lines[j].startswith("**"):
        j += 1
    lines.insert(j, "平台化阶段另需**平台规则与结算系统**的投入（接入方合同模板、分成清算、跨主体数据合规），建议单列 ¥40–60 万，计入阶段 2 Seed 用途的「合规法务保险」科目。")

for tag, fn in [("title", s_title), ("version", s_version), ("changelog", s_changelog), ("exec-summary", s_exec),
                ("positioning", s_position), ("platform-chapter", s_chapter), ("roadmap", s_roadmap),
                ("kpi", s_kpi), ("matrix-tracks", s_matrix), ("eric-action", s_action), ("platform-cost", s_cost)]:
    step(tag, fn)

io.open(DST, "w", encoding="utf-8").write("\n".join(lines))
print("WROTE", DST)
for x in log:
    print(" ", x)
