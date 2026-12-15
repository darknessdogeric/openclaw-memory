# -*- coding: utf-8 -*-
import io, sys, os, shutil, subprocess
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = 'D:/产业发展部/供应商/潇游科技'
KB = 'D:/B166ER-openclaw/workspace/anyi-ops-kb'

# ---- 1) 重出 DOCX ----
PY = 'C:/Users/ericz/AppData/Local/Programs/Python/Python314/python.exe'
MD2 = 'D:/B166ER-openclaw/workspace/toolbox/md2docx.py'
for f in ['潇游科技纳入安逸_定位与切入方案_v1.0_2026-12-14']:
    src = os.path.join(D, f + '.md'); dst = os.path.join(D, f + '.docx')
    r = subprocess.run([PY, MD2, src, dst], capture_output=True, text=True, encoding='utf-8', errors='replace')
    print(r.stdout.strip() or r.stderr.strip()[:300])

# ---- 2) KB：在新中体洽谈记录加交叉引用 ----
P = KB + '/02_项目/体旅融合/2026-08-07-新中体体旅融合洽谈.md'
ADD = """

---

## 附：场景营造层的供应商补位（2026-12-14 补充）

本记录对应体旅融合线的**内容与客群层**。2026-12-14 新纳入评估的**成都潇游科技有限公司**补位的是同一条线的**场景与设备层**，两者互补而非替代。

| 层 | 承担方 | 供给 | 现有依据 |
|---|---|---|---|
| 内容与客群层 | 新中体集团 | 赛事 IP（马拉松/铁三/越野跑）、700 万耐力赛爱好者数据库、"健康100"银发微度假产品 | 本记录（2026-08-07） |
| **场景与设备层** | **成都潇游科技有限公司** | 运动秀场、健康文旅、适老化康养、互动装置、活动运营；8 个公共空间案例（零酒店案例） | 潇游科技宣传册（49 页，2025 印制）＋供应商档案 v1.0 |
| 资产与住宿层 | 安逸酒店集团 | 三岔湖天府山庄、雅安茶山、百丈湖、古尔沟、周公山梦、锦江亚丁、华龙 | 《6 资产完整档案 v1.1》＋茶山独立档案 |

**商务机制先例（本记录已确立，可直接沿用）**：拒绝一次性支付策划服务费 → 开放资源支持试点 → 后续从收益中分成；先做小项目试点、验证后再滚动。潇游同为运营型供应商（场景自运营＋赛事活动运营＋商业运营），可套用该口径。

**最可比的单点**：潇游自有的成都三鱼萌狮文化村运动秀场位于天府机场旁，与集团三岔湖天府山庄同区位，同属"闲置资产转消费场景"逻辑。

详见 02_项目/酒店场景营造供应商/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md 与 D:\\产业发展部\\供应商\\潇游科技\\ 下的定位与切入方案 v1.0。
"""
t = io.open(P, encoding='utf-8').read()
if '场景营造层的供应商补位' not in t:
    io.open(P, 'a', encoding='utf-8', newline='\n').write(ADD)
    print('新中体洽谈记录已加交叉引用')
else:
    print('已有交叉引用')

# ---- 3) KB：体旅融合目录加潇游档案副本 ----
import shutil as sh
dst = KB + '/02_项目/体旅融合/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md'
if not os.path.exists(dst):
    sh.copyfile(D + '/潇游科技_供应商档案与能力评估_v1.0_2026-12-14.md', dst)
    print('体旅融合线已放入潇游档案副本')
