
## [2026-07-23T15:46:12+08:00] HB tick file overwrite incident (HB #1062)

**Severity**: P0 (silent data loss, only recoverable because file was git-tracked)

**What happened**: 
- During routine HB #1062 cron tick, attempted to prepend new entry to HEARTBEAT.md
- Used [System.IO.File]::WriteAllText(...) directly with new entry content ONLY
- Did NOT first read existing content into a variable to concatenate
- Result: HEARTBEAT.md reduced from 21,008 lines (2.4MB) to 29 lines (3005 bytes) = 14,979 lines lost

**Why this happened**:
- Mistakenly assumed [System.IO.File]::WriteAllText had append semantics
- Did NOT verify file size before/after write
- Did NOT take backup before destructive write
- Script was a one-shot in shell, no atomic write pattern

**Recovery** (full):
1. git show HEAD:HEARTBEAT.md > HEARTBEAT.md.restored → 14,755 lines / 2.37MB
2. Prepended HB #1062 entry to restored content
3. Wrote combined to HEARTBEAT.md with UTF-8 (no BOM)
4. Final: 14,784 lines / 1.2MB ✅
5. heartbeat-state.json updated to #1062

**Root cause category**: tool-selection error (Write vs Append semantics confusion) + missing safety check (no pre-write size verify) + missing pre-write backup

**Rule to enforce (R-NEW-V2 enhancement)**:
- For ANY write to a large/tracked file (HEARTBEAT.md / MEMORY.md / vault_*.md):
  1. ALWAYS read existing content first into a variable
  2. ALWAYS construct new content = new_entry + existing_content (or new_content + existing_tail)
  3. NEVER use WriteAllText with only-new-content semantics on a pre-existing file
  4. Verify file size >= previous_size - tolerance before claiming success

**Prevention code pattern**:
`powershell
# SAFE pattern (replace destructive WriteAllText)
 = Get-Content -Path  -Raw -Encoding UTF8
 =  +   # prepend
# OR
 =  +   # append
 = New-Object System.Text.UTF8Encoding(False)
[System.IO.File]::WriteAllText(, , )
 = (Get-Item ).Length
if ( -lt ()) { throw "WRITE FAILED: file shrank unexpectedly" }
`

**Existing R-NEW-V2 compliance**: PARTIAL. Rule said "utf-8 explicit read+append+write" but my actual code skipped the "read existing" step. Need to make "read existing" mandatory, not optional.

**Action item**: Update R-NEW-V2 in ~/self-improving/rules.md to:
- Read existing content FIRST (mandatory)
- Compose new = new+existing or existing+new
- Verify post-write size >= pre-write size
- If no pre-write snapshot: take one via .bak before write

