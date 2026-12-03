# 归档清单 · 2026-11-23

> **归档原因**：一次性脚本与过程脚本，按工作区规矩不留在 toolbox 根目录；归档为移动，payload 全保留，可移回原位。
> **回滚方式**：把本目录文件移回 `toolbox/` 根目录即可，全部为相对路径调用，无副作用。

## 本次两项建设

1. **企业亏损治理与经营综合分析能力**：技能 `skills/loss-governance-analysis/`（SKILL.md ＋ references/分析模版.md ＋ references/红线与校验.md）＋ KB 正本 `anyi-ops-kb/04_方法论/企业亏损治理与经营综合分析办法_v1.0_2026-11-23.md` ＋ selfcheck 断言 C42。
2. **酒店经营预算模板小红书 10 图**：生成器 `_mk_xhs9_v3.py`（已迁入技能层另存）＋ 渲染与质检 `_render_xhs9.py`（已迁入技能层另存）。

## 归档文件

| 文件 | 用途 |
|---|---|
| `_add_c42.py` | 向 selfcheck 追加 C42 断言（首版，缩进有误） |
| `_fix_c42.py` | 修 C42 缩进 |
| `_move_c42.py` | 把 C42 块移出 run() |
| `_repair_all.py` | 修 run() 体缩进 ＋ 模版补方法出处 |
| `_rebuild_tail.py` | 整段重建 run() 尾部 |
| `_sync_skill.py` | KB 正本同步 ＋ 注册表重建 ＋ 取断言格式 |
| `_find_matrix.py` | 检索可复用件与一企一策范式 |
| `_diag_font.py` | 诊断信息图字体与重叠 |
| `_diag_fill.py` | 诊断信息图填充率 |
| `_diag_ov.py` | 定位信息图重叠元素对 |
| `_patch_final2.py` | 信息图收尾：p03 改纯拓扑 ＋ 补内容 |
| `_patch_three.py` | 重写 p03/p05/p09 为平衡结构 |
| `_patch_cover.py` | 新增标题封面并重排序号 |
| `_patch_title.py` | 封面主标题改为酒店全面预算管理工具 |
| `_patch_light.py` | 浅色拓扑版补内容 |
| `_patch_page.py` | page() 重写：顶层块切分＋块内自平衡 |
| `_patch_struct.py` | 生成器配平修复 ＋ 渲染器结构校验 |
| `_patch_v3.py` | v3 生成器重写补丁 |
| `_run_final.py` | 清理残留并重出重验 |
| `_revert_diag.py` | 回退自动修复并精确诊断 |
| `_mk_xhs9_v3.py` | 小红书 10 图最终生成器（浅色拓扑） |
| `_mk_xhs9_light.py` | 小红书浅色拓扑版生成器 |
| `_mk_onepager.py` | 小红书 9 图暗色版生成器（已被 v3 取代） |
| `_render_xhs9.py` | Playwright 渲染与质检 |
| `_chk_split.py` | 检查信息图 ‖ 分隔符拆分 |
| `_read_edited.py` | 读取编辑后的信息图 HTML |
| `_mk_xhs9.py` | 小红书 9 图生成器（首版，已被 v3 取代） |

| ` _split_skill.py ` | 把小红书9图生成器从亏损治理技能拆出，独立成技能 |

| ` _final_check.py ` | 交付件与注册表最终核验（一次性） |

| ` _classify_check.py ` | 桌面待删目录：md5 比对与正式位清点 |
| ` _classify_cmp2.py ` | 桌面待删目录：追加组 md5 与正文比对 |
| ` _classify_run.py ` | 桌面待删目录归类执行（副本移除＋记录留痕） |
