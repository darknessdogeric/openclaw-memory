## 🔴 R-NEW-V3b — PowerShell 5.1 codepage munges raw Chinese in .ps1 scripts (2026-08-02 05:42 GMT+8)

**Trigger**: HB #2192 attempt (DORMANT cron poll at Sun 2026-08-02 05:40 GMT+8)

**What happened**: 
1. Wrote HB #2192 entry to `workspace/HEARTBEAT.md` via a PowerShell script (`.ps1`) that contained Chinese strings (e.g., "AnYi 报到", "主权信号", "深 夜")
2. Used `[System.IO.File]::AppendAllText($path, $entry, [System.Text.UTF8Encoding]($false))` (per R-NEW-V3)
3. Result: file got corrupted — Chinese chars displayed as `鎶ュ埌`, `涓绘潈淇″彿`, etc. (mojibake from CP936 double-encoding)

**Root cause**:
- PowerShell 5.1 (default on Windows) reads `.ps1` source files using the **system OEM/ANSI codepage**, NOT UTF-8
- Eric's box locale is likely zh-CN (CP936/GB2312), so my UTF-8 bytes in the .ps1 got read as GB2312
- PowerShell stores them as UTF-16 internally, then writes them out as UTF-8 → **double-encoding** → mojibake
- Verified: bytes in file at the corrupted positions decode correctly to the mojibake chars, NOT to the original Chinese

**Pre-existing file state** (discovered during fix):
- `HEARTBEAT.md` already has **mixed UTF-8 / GB2312** content from prior processes (e.g., earlier entries also show mojibake in some places)
- This is historical accumulation, not caused by this HB entry
- R66 cross-verify: byte scan found non-UTF-8 bytes (0xb1, etc.) at multiple positions from earlier writers

**Fix applied**:
1. Identified corrupted HB #2192 entry by ASCII marker `## HB #2192 (2026-08-02T05:40` 
2. Replaced the corrupted byte range (positions 346952-351178) with clean UTF-8 bytes
3. Verified via Python: `AnYi 报到 D+10d` UTF-8 bytes FOUND at byte 347840 ✓
4. state.json context fields updated correctly

**Forward rules** (R-NEW-V3b sub-rules, in priority order):

1. **PREFERRED**: Use Python for any HEARTBEAT.md append (handles UTF-8 natively on Windows)
   - `python toolbox/hb_append.py` (already exists; uses stdin/argv; UTF-8 native)
   - Pattern: read template from UTF-8 file → write to UTF-8 file → no PowerShell involved
   
2. **FALLBACK**: PowerShell 5.1 with `[char]CODEPOINT` Unicode escapes (ASCII-safe .ps1)
   - `[char]0x62A5 + [char]0x5230` = "报到"
   - Tedious but works without Python
   
3. **NEVER**: Raw Chinese characters in PowerShell 5.1 `.ps1` source files
   - PowerShell reads .ps1 with system codepage, not UTF-8
   - Result is always CP936 double-encoding corruption
   
4. **NEVER**: PowerShell `Out-File -Encoding utf8` (adds BOM, breaks downstream tools)
   - Use `[System.IO.File]::WriteAllText($path, $text, [System.Text.UTF8Encoding]($false))` if PowerShell is unavoidable
   - But avoid the whole pipeline by using Python

**Acceptance**: HB #2192 fixed; entry now correctly UTF-8 encoded. R-NEW-V3b to be formally written to `~/self-improving/rules.md` upon Eric first-contact on cron/webchat.

**Ref**: HB #2192 in `workspace/HEARTBEAT.md` (positions 346952-351282, ~4.3KB, all UTF-8 verified)

— B166ER, 2026-08-02 05:42 GMT+8, autonomous fix during DORMANT cron poll (R66 + R-NEW-V3 + R-NEW-V3b chain)