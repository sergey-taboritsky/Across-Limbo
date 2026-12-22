#!/usr/bin/env python3
"""R136 验证：PHI/MAL/TUR/EGY/SYR/IRQ 六国通用图标安装。"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
NF = Path("common/national_focus")
MAP = ROOT / "dev_file/r136_mapping.tsv"
TAGS = ["PHI", "MAL", "TUR", "EGY", "PER", "SYR", "IRQ"]

P = F = 0
def check(cond, msg):
    global P, F
    if cond: P += 1
    else:
        F += 1
        print("FAIL:", msg)

mapping = {}
with MAP.open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[1] and p[3]:
            mapping[p[1]] = "GFX_goal_" + p[3]
check(len(mapping) == 538, f"mapping rows = {len(mapping)}")

up = {}
with (ROOT / "dev_file/r138_upgrade_map.tsv").open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3:
            up[p[0]] = p[2]

goals = (ROOT / "interface/picture_gfx/TNW_goals.gfx").read_text(encoding="utf-8")
shines = (ROOT / "interface/picture_gfx/TNW_goals_shine.gfx").read_text(encoding="utf-8")
used = set(mapping.values())
for icon in used:
    stem = icon.removeprefix("GFX_goal_generic_")
    check(f'name = "GFX_goal_generic_{stem}"' in goals, f"goal registered: {stem}")
    check(f'name = "GFX_goal_generic_{stem}_shine"' in shines, f"shine registered: {stem}")
    check((ROOT / f"gfx/interface/goals/generic_{stem}.png").is_file(), f"png exists: {stem}")

def find_block(s, m):
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == "{": d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0: return i
        i += 1
    raise RuntimeError("unbalanced")

for tag in TAGS:
    rel = NF / f"TNW_{tag}_FocusTree.txt"
    src = ROOT / rel
    b = src.read_bytes()
    check(src.read_bytes() == (AL / rel).read_bytes(), f"{tag} double-write")
    check(b.count(b"\r\r\n") == 0, f"{tag} no double CRLF")
    check(b.replace(b"\r\n", b"").count(b"\n") == 0, f"{tag} no stray LF")
    if tag == "TUR":
        check(b.startswith(b"\xef\xbb\xbf"), "TUR BOM kept")
    else:
        check(not b.startswith(b"\xef\xbb\xbf"), f"{tag} no BOM")
    s = b.decode("utf-8-sig").replace("\r\n", "\n")
    check(s.count("{") == s.count("}"), f"{tag} braces balanced")

    focus = {}
    for m in re.finditer(r"^\tfocus = \{", s, re.M):
        end = find_block(s, m)
        block = s[m.start():end + 1]
        idm = re.search(r"^\s*id = ([A-Za-z0-9_]+)", block, re.M)
        ico = re.search(r"^\s*icon = ([A-Za-z0-9_]+)", block, re.M)
        if idm:
            focus[idm.group(1)] = ico.group(1) if ico else ""
    expected = {k: v for k, v in mapping.items() if k.startswith(tag + "_")}
    check(len(focus) >= len(expected), f"{tag} focus count {len(focus)} >= {len(expected)}")
    for fid, icon in expected.items():
        want = up.get(fid, icon)
        check(focus.get(fid) == want, f"{tag}/{fid} icon = {focus.get(fid)}, expected {want}")
    non_generic = [fid for fid, icon in focus.items() if icon and not icon.startswith("GFX_goal_generic_")]
    check(not non_generic, f"{tag} non-generic icons left: {non_generic[:5]}")
    print(tag, "focus", len(focus), "generic", sum(1 for i in focus.values() if i.startswith("GFX_goal_generic_")),
          "non_generic", len(non_generic))

print(f"R136 VERIFY: {P} PASS / {F} FAIL")
raise SystemExit(1 if F else 0)
