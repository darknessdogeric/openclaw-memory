"""
append_r278.py - Phase XXIX - 沉淀「不丢信息」后悔药模式永久规则
R278: 批量同步/迁移「不丢信息」后悔药模式
触发: Eric 2026-07-22 12:38 「嗯好」 + D-Day AHL canonical sync 实测
"""
from pathlib import Path

SI = Path(r"C:\Users\ericz\.self-improving")
RULES_MD = SI / "rules.md"
APPEND_FILE = SI / "rules.md.append_r278"
INDEX_MD = SI / "INDEX.md"
CHANGELOG_MD = SI / "CHANGELOG.md"

INDEX_ENTRY = """
| **R278** | **批量同步/迁移「不丢信息」后悔药模式** | **数据安全** | **2026-07-22 12:38 Eric 授权 + AHL canonical sync 实测** |
"""

CHANGELOG_ENTRY = """
---

## 2026-07-22 12:38 · R278 沉淀：D-Day AHL canonical sync 后悔药模式

**类型**: 自迭代 (Self-iteration) — 规则沉淀
**触发**: Eric 2026-07-22 12:38 「嗯好」授权 D-Day AHL canonical sync + 「不丢信息就行」授权

### 输入
| 来源 | 文件 | 内容 |
|------|------|------|
| workspace_root_dedup.py 输出 | 2026-07-22 12:21 | 18 version_diff / 0 dup / 0 unique |
| ahl_canonical_sync.py 执行 | 2026-07-22 12:38 | 18/18 MD5 MATCH |

### 决策
| 决策 | 原因 |
|------|------|
| 沉淀 R278 永久规则 | D-Day 执行暴露可复用的 6 步批量同步流程（摸底/方向/备份/执行/回归/报告） |
| 量化决策器标准化 | workspace_root_dedup.py 双向 MD5 比对，避免凭印象判断 |
| 后悔药模式制度化 | .bak/<日期>/+3 天自动清理 = Eric 12:38「不丢信息」的工程化落地 |
| 校验回归作为 success criterion | dedup 期望输出从「诊断」升格为「验收标准」 |

### 输出
| 输出 | 文件 | 内容 |
|------|------|------|
| 永久规则 | rules.md | R278 (4.1 KB, 6 个子节 R278-a/b/c/d/e/f + 实测 + SOP) |
| 索引更新 | INDEX.md | R278 列入数据安全主题 |
| 工具沉淀 | toolbox/ | ahl_canonical_sync.py + workspace_root_dedup.py |

### 状态快照
```
R278 沉淀:        ✅ 永久规则已写入
D-Day 同步:       18/18 MD5 MATCH
.bak/ 后悔药:     D:\\B166ER-OpenClaw\\workspace\\.bak\\2026-07-22-AHL-canonical-sync\\
.bak/ 清理期:    2026-07-25 (D+3)
R271 append 依从: ✅ 用 Python append 写入 (非 write 工具)
```
"""

def main():
    # 读 append 模板
    if not APPEND_FILE.exists():
        print(f'[FAIL] append template missing: {APPEND_FILE}')
        return 1

    rule_content = APPEND_FILE.read_text(encoding='utf-8')

    # 1. Append to rules.md (R271 强制 Python append)
    with open(RULES_MD, 'a', encoding='utf-8') as f:
        f.write(rule_content)
    print(f'[OK] appended to rules.md (+{len(rule_content):,} bytes)')

    # 2. Update INDEX.md
    with open(INDEX_MD, 'a', encoding='utf-8') as f:
        f.write(INDEX_ENTRY)
    print(f'[OK] appended to INDEX.md (+{len(INDEX_ENTRY)} bytes)')

    # 3. Update CHANGELOG.md
    with open(CHANGELOG_MD, 'a', encoding='utf-8') as f:
        f.write(CHANGELOG_ENTRY)
    print(f'[OK] appended to CHANGELOG.md (+{len(CHANGELOG_ENTRY):,} bytes)')

    # 4. Cleanup
    APPEND_FILE.unlink()
    print(f'[OK] removed temporary: {APPEND_FILE.name}')

    print()
    print('=' * 60)
    print(f'R278 沉淀完成 · 4 个文件修改')
    print(f'  rules.md       (+{len(rule_content):,} B)')
    print(f'  INDEX.md       (+{len(INDEX_ENTRY)} B)')
    print(f'  CHANGELOG.md   (+{len(CHANGELOG_ENTRY):,} B)')
    print(f'  append_r278.py (new script, {len(Path(__file__).read_text(encoding="utf-8")):,} B)')
    print('=' * 60)

if __name__ == '__main__':
    main()