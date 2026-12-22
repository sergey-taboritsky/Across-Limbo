#!/usr/bin/env python3
"""R137 验证：旧日本 AI 图标已删除，仅保留 3 个仍在用的图标。"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
KEEP = {
    "GFX_JAP_Far_East_Council",
    "GFX_JAP_Constitutional_Creation_Committee",
    "GFX_JAP_General_Congress_Conference",
}
KNOWN_REMOVE = set()
with (ROOT / "dev_file/r135_jap_ai_icon_mapping.tsv").open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[3]: KNOWN_REMOVE.add(p[3])
KNOWN_REMOVE |= {"GFX_JAP_Ripples_of_Fourth_Fukushima", "GFX_JAP_Ceasefire_in_Japan"}

P = F = 0
def check(cond, msg):
    global P, F
    if cond: P += 1
    else:
        F += 1
        print("FAIL:", msg)

def names_in(path):
    s = path.read_text(encoding="utf-8")
    def find_block(s, m):
        i = m.end(); d = 1
        while i < len(s):
            if s[i] == "{": d += 1
            elif s[i] == "}":
                d -= 1
                if d == 0: return i
            i += 1
        raise RuntimeError("unbalanced")
    out = []
    for m in re.finditer(r"^\tSpriteType = \{", s, re.M):
        e = find_block(s, m)
        nm = re.search(r'^\t\tname = "([^"]+)"', s[m.start():e+1], re.M)
        if nm: out.append(nm.group(1))
    return out

for rel in ["interface/picture_gfx/TNW_goals_JAP.gfx", "interface/picture_gfx/TNW_goals_JAP_shine.gfx"]:
    for base in (ROOT, AL):
        p = base / rel
        b = p.read_bytes()
        check(b == (ROOT / rel).read_bytes(), f"{base.name}/{rel} double-write")
        check(not b.startswith(b"\xef\xbb\xbf"), f"{rel} no BOM")
        check(b.count(b"\r\r\n") == 0, f"{rel} no double CRLF")
        check(b.replace(b"\r\n", b"").count(b"\n") == 0, f"{rel} no stray LF")
        ns = names_in(p)
        expected = KEEP if rel.endswith("TNW_goals_JAP.gfx") else {n + "_shine" for n in KEEP}
        check(set(ns) == expected, f"{base.name}/{rel} names = {ns}")

for base in (ROOT, AL):
    d = base / "gfx/interface/goals/JAP"
    files = sorted(p.name for p in d.glob("*.dds"))
    expected = sorted("JAP_" + n.removeprefix("GFX_JAP_") + ".dds" for n in KEEP)
    check(files == expected, f"{base.name} dds files = {files}")

# 零引用：common/events/localisation/history/interface 其他文件
for d in ["common", "events", "localisation", "history", "interface"]:
    for p in (ROOT / d).rglob("*"):
        if not p.is_file(): continue
        if p.name in {"TNW_goals_JAP.gfx", "TNW_goals_JAP_shine.gfx"}: continue
        try: t = p.read_text(encoding="utf-8-sig")
        except (UnicodeDecodeError, OSError): continue
        for n in KNOWN_REMOVE:
            check(n not in t, f"reference remains in {p}: {n}")

print(f"R137 VERIFY: {P} PASS / {F} FAIL")
raise SystemExit(1 if F else 0)
