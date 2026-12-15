# -*- coding: utf-8 -*-
import io, os, re
p = r"D:\B166ER-openclaw\workspace\kb_wave_platform\02_法律与合规\2026-12-13_法律与合规知识底稿_v1.0.md"
t = io.open(p, encoding="utf-8").read()
cjk = len(re.findall(r"[\u4e00-\u9fff]", t))
tables = t.count("|---")
print("cjk_chars:", cjk)
print("tables:", tables)
print("has_fffd:", "\ufffd" in t)
print("bytes:", len(t.encode("utf-8")))

mp = r"D:\B166ER-openclaw\workspace\memory\2026-12-13.md"
os.makedirs(os.path.dirname(mp), exist_ok=True)
log = (
    "## WAVE MOON 法律与合规子任务（subagent）\n"
    "- 完成 kb_wave_platform/02_法律与合规/2026-12-13_法律与合规知识底稿_v1.0.md（约 %d 汉字，%d 张表）\n"
    "- 覆盖：AI内容版权（美/中/欧）、商标与角色保护、COPPA/未保条例/EU KIDS Act、标识义务（GB45438-2025/欧盟Art.50/美国州法）、平台责任与微短剧办法、FCPA/制裁/出口管制、州影视补助AI限制\n"
    "- 3处待核：国家版权局AIGC指引官方文本、最高法2026-09-07意见原文、美国州级补助AI条款穷尽检索\n"
) % (cjk, tables)
with io.open(mp, "a", encoding="utf-8") as f:
    f.write(log)
print("memory appended:", mp)
