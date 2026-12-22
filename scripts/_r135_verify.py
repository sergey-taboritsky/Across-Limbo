#!/usr/bin/env python3
"""R135 验证：日本旧 AI 图标通用化。"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL = Path("common/national_focus/TNW_JAP_FocusTree.txt")
MAP = ROOT / "dev_file/r135_jap_ai_icon_mapping.tsv"

P, F = 0, 0
def check(cond, msg):
    global P, F
    if cond:
        P += 1
    else:
        F += 1
        print("FAIL:", msg)

# 映射表
rows = []
with MAP.open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 5 and p[1]:
            rows.append(p)
check(len(rows) == 25, f"mapping rows = {len(rows)}")
mapping = {r[1]: (r[3], r[4]) for r in rows}

# 字节与双写
src = ROOT / REL
al = AL / REL
b = src.read_bytes()
check(b.startswith(b"\xef\xbb\xbf"), "BOM kept")
check(b.count(b"\r\r\n") == 0, "no double CRLF")
check(b.replace(b"\r\n", b"").count(b"\n") == 0, "no stray LF")
check(src.read_bytes() == al.read_bytes(), "repo/AL_HBS byte-identical")

s = b.decode("utf-8-sig").replace("\r\n", "\n")
check(s.count("{") == s.count("}"), "braces balanced")

def find_block(s, m):
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == "{": d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0: return i
        i += 1
    raise RuntimeError("unbalanced")

focus = {}
for m in re.finditer(r"^\tfocus = \{", s, re.M):
    e = find_block(s, m)
    block = s[m.start():e + 1]
    idm = re.search(r"^\t\tid = ([A-Za-z0-9_]+)", block, re.M)
    ico = re.search(r"^\t\ticon = ([A-Za-z0-9_]+)", block, re.M)
    if idm:
        focus[idm.group(1)] = ico.group(1) if ico else ""

up = {}
with (ROOT / "dev_file/r138_upgrade_map.tsv").open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 3:
            up[p[0]] = p[2]

check(len(focus) == 169, f"focus count = {len(focus)}")
for fid, (old, new) in mapping.items():
    want = up.get(fid, new)
    check(focus.get(fid) == want, f"{fid} icon = {focus.get(fid)}, expected {want}")
    check(f"\t\ticon = {old}" not in s, f"old icon remains: {old}")

# 三个保留项
kept = {
    "JAP_Far_East_Council": "GFX_JAP_Far_East_Council",
    "JAP_Constitutional_Creation_Committee": "GFX_JAP_Constitutional_Creation_Committee",
    "JAP_General_Congress_Conference": "GFX_JAP_General_Congress_Conference",
}
for fid, icon in kept.items():
    check(focus.get(fid) == icon, f"kept {fid} = {focus.get(fid)}")

check(sum(1 for v in focus.values() if v.startswith("GFX_JAP_")) == 3, "only 3 GFX_JAP_* left")
check(sum(1 for v in focus.values() if v == "GFX_goal_unknown") == 0, "no unknown icons (R138 filled)")
check(sum(1 for v in focus.values() if v.startswith("GFX_goal_generic_")) >= 112, "generic icons >=112")

# 通用图标注册与 PNG
goals = (ROOT / "interface/picture_gfx/TNW_goals.gfx").read_text(encoding="utf-8")
shines = (ROOT / "interface/picture_gfx/TNW_goals_shine.gfx").read_text(encoding="utf-8")
for _, new in mapping.values():
    stem = new.removeprefix("GFX_goal_generic_")
    check(f'name = "GFX_goal_generic_{stem}"' in goals, f"goal registered: {stem}")
    check(f'name = "GFX_goal_generic_{stem}_shine"' in shines, f"shine registered: {stem}")
    check((ROOT / f"gfx/interface/goals/generic_{stem}.png").is_file(), f"png exists: {stem}")

print(f"R135 VERIFY: {P} PASS / {F} FAIL")
raise SystemExit(1 if F else 0)
