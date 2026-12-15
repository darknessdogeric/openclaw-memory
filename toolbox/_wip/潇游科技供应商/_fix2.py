# -*- coding: utf-8 -*-
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'
P = KB + '/02_项目/酒店智能网关项目/06_智能网关类候选供应商实力排序_2026-11-24.md'
ADD = """

---

## 附：与"场景营造类"供应商的品类边界（2026-12-14 补充）

本清单为**智能网关（网络设备与合规资质）**品类。2026-12-14 新纳入评估的**成都潇游科技有限公司**属**文体旅场景营造与运营**品类（智慧健康场景、运动秀场、健康文旅、适老化），与本清单**不重叠、不竞争**，不纳入本清单比选序列。

| 维度 | 本清单（智能网关） | 潇游科技（场景营造） |
|---|---|---|
| 交付物 | 网关硬件、软件平台、合规资质 | 场景空间、体验设备、活动运营 |
| 客户 | 酒店集团 / 门店 | 政府、公园、产业园、文旅项目 |
| 案例 | 5,000+ 中大型酒店级网络 | 8 个公共空间场景，**零酒店案例** |
| 资质硬门槛 | 等保三级、CCRC、网监备案、信创 | 体系认证、专利、文创运营 |
| 在集团内的位置 | 基础设施层（管道） | 体验与流量层（内容） |

**结论**：两者可在同一酒店项目中先后落地（网关先、场景后），但**不可互为替代、不可合并比选**。详见 02_项目/酒店场景营造供应商/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md。
"""
t = io.open(P, encoding='utf-8').read()
if '场景营造类' not in t:
    io.open(P, 'a', encoding='utf-8', newline='\n').write(ADD)
    print('智能网关清单已加交叉引用:', os.path.basename(P))
else:
    print('已有')

print()
print('=== 体旅融合 目录内容 ===')
for f in sorted(os.listdir(KB + '/02_项目/体旅融合')):
    p = KB + '/02_项目/体旅融合/' + f
    if os.path.isfile(p):
        print('  %-60s %d B' % (f[:58], os.path.getsize(p)))
print()
print('=== 酒店场景营造供应商 目录 ===')
for f in sorted(os.listdir(KB + '/02_项目/酒店场景营造供应商')):
    print('  ', f)
