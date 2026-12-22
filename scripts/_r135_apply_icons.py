#!/usr/bin/env python3
"""R135: 把日本国策树中旧 AI 图标替换为 KR 通用图标。
- 只替换映射表中列出的 focus 块内 icon 行。
- 保留 TNW_JAP_FocusTree.txt 原有 BOM（铁律例外），纯 CRLF。
- 仓库与 AL_HBS 双写，字节一致。
"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL = Path("common/national_focus/TNW_JAP_FocusTree.txt")
MAP = ROOT / "dev_file/r135_jap_ai_icon_mapping.tsv"

mapping = {}
with MAP.open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 5 and p[1] and p[3] and p[4]:
            mapping[p[1]] = (p[3], p[4])

assert len(mapping) == 25, f"mapping rows = {len(mapping)}"

def find_block(s, m):
    i = m.end()
    d = 1
    while i < len(s):
        if s[i] == "{":
            d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0:
                return i
        i += 1
    raise RuntimeError("unbalanced focus block")

src = ROOT / REL
raw = src.read_bytes()
assert raw.startswith(b"\xef\xbb\xbf"), "JAP focus tree must keep BOM"
s = raw.decode("utf-8").replace("\r\n", "\n")

out = []
pos = 0
replaced = []
for m in re.finditer(r"^\tfocus = \{", s, re.M):
    end = find_block(s, m)
    block = s[m.start():end + 1]
    idm = re.search(r"^\t\tid = ([A-Za-z0-9_]+)", block, re.M)
    if not idm:
        continue
    fid = idm.group(1)
    if fid not in mapping:
        continue
    old, new = mapping[fid]
    needle = f"\t\ticon = {old}"
    assert needle in block, f"{fid}: old icon {old} not found"
    newblock = block.replace(needle, f"\t\ticon = {new}", 1)
    out.append(s[pos:m.start()])
    out.append(newblock)
    pos = end + 1
    replaced.append(fid)
out.append(s[pos:])

news = "".join(out)
assert len(replaced) == len(mapping), f"replaced {len(replaced)} / {len(mapping)}"
assert not any(news.count(f"\t\ticon = {old}") for old, _ in mapping.values()), "old icon remains"

data = news.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
assert data.startswith(b"\xef\xbb\xbf")
assert data.count(b"\r\r\n") == 0
assert data.replace(b"\r\n", b"").count(b"\n") == 0

src.write_bytes(data)
(AL / REL).write_bytes(data)
print(f"replaced {len(replaced)} focus icons")
for fid in replaced:
    print(" ", fid, "->", mapping[fid][1])

for p in (src, AL / REL):
    b = p.read_bytes()
    print(p, "bom", b.startswith(b"\xef\xbb\xbf"), "len", len(b),
          "crcrlf", b.count(b"\r\r\n"),
          "strayLF", b.replace(b"\r\n", b"").count(b"\n"))
assert src.read_bytes() == (AL / REL).read_bytes()
