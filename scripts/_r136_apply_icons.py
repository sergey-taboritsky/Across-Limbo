#!/usr/bin/env python3
"""R136: 为 PHI/MAL/TUR/EGY/SYR/IRQ 六国树安装 KR 通用图标。
- 已有 GFX_goal_generic_* 的行跳过（包括原版通用图标）。
- 自定义 GFX_TAG_* / GFX_focus_* / GFX_goal_unknown 按映射替换。
- 缺 icon 行的 focus 在 id 行后补 icon。
- 保留各文件原有 BOM 状态，纯 CRLF，仓库与 AL_HBS 双写。
"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
NF = Path("common/national_focus")
MAP = ROOT / "dev_file/r136_mapping.tsv"
TAGS = ["PHI", "MAL", "TUR", "EGY", "PER", "SYR", "IRQ"]
KR_ICONS = set((ROOT / "dev_file/r133_icons.txt").read_text(encoding="utf-8").split())

mapping = {}
with MAP.open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[1] and p[3]:
            mapping[p[1]] = "GFX_goal_" + p[3]
assert len(mapping) == 538, f"mapping rows = {len(mapping)}"

def find_block(s, m):
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == "{": d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0: return i
        i += 1
    raise RuntimeError("unbalanced")

total_rep = total_add = total_skip = 0
for tag in TAGS:
    rel = NF / f"TNW_{tag}_FocusTree.txt"
    path = ROOT / rel
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    s = raw.decode("utf-8-sig").replace("\r\n", "\n")

    out, pos = [], 0
    rep = add = skip = 0
    for m in re.finditer(r"^\tfocus = \{", s, re.M):
        end = find_block(s, m)
        block = s[m.start():end + 1]
        idm = re.search(r"^(\s*)id = ([A-Za-z0-9_]+)", block, re.M)
        if not idm:
            continue
        fid = idm.group(2)
        target = mapping.get(fid)
        if not target:
            continue
        icom = re.search(r"^(\s*)icon = ([A-Za-z0-9_]+)", block, re.M)
        if icom and icom.group(2).removeprefix("GFX_goal_") in KR_ICONS:
            skip += 1
            continue
        if icom:
            newblock = block[:icom.start()] + icom.group(1) + "icon = " + target + block[icom.end():]
            rep += 1
        else:
            insert_at = idm.end()
            nl = "\n"
            newblock = block[:insert_at] + nl + idm.group(1) + "icon = " + target + block[insert_at:]
            add += 1
        out.append(s[pos:m.start()])
        out.append(newblock)
        pos = end + 1
    out.append(s[pos:])

    news = "".join(out)
    data = news.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    assert data.count(b"\r\r\n") == 0
    assert data.replace(b"\r\n", b"").count(b"\n") == 0
    assert news.count("{") == news.count("}")
    path.write_bytes(data)
    (AL / rel).write_bytes(data)
    print(tag, "replaced", rep, "added", add, "skipped_generic", skip)
    total_rep += rep; total_add += add; total_skip += skip

print("TOTAL replaced", total_rep, "added", total_add, "skipped_generic", total_skip)
for tag in TAGS:
    rel = NF / f"TNW_{tag}_FocusTree.txt"
    a = (ROOT / rel).read_bytes(); b = (AL / rel).read_bytes()
    assert a == b, rel
    print(tag, "bytes", len(a), "bom", a.startswith(b"\xef\xbb\xbf"),
          "crcrlf", a.count(b"\r\r\n"),
          "strayLF", a.replace(b"\r\n", b"").count(b"\n"))
