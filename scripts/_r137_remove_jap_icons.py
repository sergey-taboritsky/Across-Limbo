#!/usr/bin/env python3
"""R137: 删除已无引用的旧日本 AI 国策图标。
- 保留 3 个仍挂在国策树上的：Far_East_Council / Constitutional_Creation_Committee / General_Congress_Conference。
- 删除其余 27 个的 spriteType 定义（goals + shine）、DDS 贴图（仓库 + AL_HBS）。
- 删除前断言这些图标在 common/events/localisation/history 及其他 interface 文件中零引用。
"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
GOALS = Path("interface/picture_gfx/TNW_goals_JAP.gfx")
SHINE = Path("interface/picture_gfx/TNW_goals_JAP_shine.gfx")
TEXDIR = Path("gfx/interface/goals/JAP")

KEEP = {
    "GFX_JAP_Far_East_Council",
    "GFX_JAP_Constitutional_Creation_Committee",
    "GFX_JAP_General_Congress_Conference",
}

# 已知需要删除的 27 个：R135 替换掉的 25 个 + 2 个从未使用的定义
KNOWN_REMOVE = set()
with (ROOT / "dev_file/r135_jap_ai_icon_mapping.tsv").open(encoding="utf-8") as f:
    next(f)
    for line in f:
        p = line.rstrip("\n").split("\t")
        if len(p) >= 4 and p[3]:
            KNOWN_REMOVE.add(p[3])
KNOWN_REMOVE |= {
    "GFX_JAP_Ripples_of_Fourth_Fukushima",
    "GFX_JAP_Ceasefire_in_Japan",
}
assert len(KNOWN_REMOVE) == 27, f"known remove = {len(KNOWN_REMOVE)}"

def find_block(s, m):
    i = m.end(); d = 1
    while i < len(s):
        if s[i] == "{": d += 1
        elif s[i] == "}":
            d -= 1
            if d == 0: return i
        i += 1
    raise RuntimeError("unbalanced SpriteType")

def names_in(path):
    s = path.read_text(encoding="utf-8")
    out = []
    for m in re.finditer(r"^\tSpriteType = \{", s, re.M):
        e = find_block(s, m)
        block = s[m.start():e + 1]
        nm = re.search(r'^\t\tname = "([^"]+)"', block, re.M)
        if nm: out.append(nm.group(1))
    return out

goals_names = names_in(ROOT / GOALS)
shine_names = names_in(ROOT / SHINE)
base_goals = [n for n in goals_names if not n.endswith("_shine")]
base_shine = [n[:-6] for n in shine_names if n.endswith("_shine")]
assert set(base_goals) == set(base_shine), (set(base_goals) ^ set(base_shine))
assert KEEP <= set(base_goals), "keep icons missing"
remove = set(base_goals) - KEEP
if remove:
    assert len(base_goals) == 30, f"base icon count = {len(base_goals)}"
    assert remove == KNOWN_REMOVE, f"remove set mismatch: {remove ^ KNOWN_REMOVE}"
else:
    assert set(base_goals) == KEEP, f"unexpected gfx state: {set(base_goals)}"

# 零引用断言（排除两个定义文件本身）
scan_dirs = ["common", "events", "localisation", "history"]
for d in scan_dirs:
    for p in (ROOT / d).rglob("*"):
        if p.is_file():
            try: t = p.read_text(encoding="utf-8-sig")
            except (UnicodeDecodeError, OSError): continue
            for n in KNOWN_REMOVE:
                assert n not in t, f"reference remains in {p}: {n}"
for p in (ROOT / "interface").rglob("*"):
    if p.is_file() and p.name not in {GOALS.name, SHINE.name}:
        try: t = p.read_text(encoding="utf-8-sig")
        except (UnicodeDecodeError, OSError): continue
        for n in remove:
            assert n not in t, f"reference remains in {p}: {n}"

# 删除 spriteType 块
def strip_blocks(path, drop):
    raw = path.read_bytes()
    assert raw[:3] != b"\xef\xbb\xbf"
    s = raw.decode("utf-8").replace("\r\n", "\n")
    out, pos, removed = [], 0, 0
    for m in re.finditer(r"^\tSpriteType = \{", s, re.M):
        e = find_block(s, m)
        block = s[m.start():e + 1]
        nm = re.search(r'^\t\tname = "([^"]+)"', block, re.M)
        if nm and nm.group(1) in drop:
            out.append(s[pos:m.start()])
            pos = e + 1
            removed += 1
    out.append(s[pos:])
    news = "".join(out)
    data = news.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    assert data.count(b"\r\r\n") == 0
    assert data.replace(b"\r\n", b"").count(b"\n") == 0
    assert news.count("{") == news.count("}")
    return data, removed

drop_goals = KNOWN_REMOVE | {n + "_shine" for n in KNOWN_REMOVE}
for rel in (GOALS, SHINE):
    if remove:
        data, removed = strip_blocks(ROOT / rel, drop_goals)
        assert removed == 27, f"{rel.name} removed {removed}"
        (ROOT / rel).write_bytes(data)
        (AL / rel).write_bytes(data)
        print(rel.name, "removed spriteTypes", removed)
    else:
        print(rel.name, "spriteTypes already cleaned")

# 删除 DDS
deleted = 0
for n in sorted(KNOWN_REMOVE):
    stem = n.removeprefix("GFX_JAP_")
    rel = TEXDIR / f"JAP_{stem}.dds"
    for base in (ROOT, AL):
        p = base / rel
        if p.exists():
            p.unlink()
            deleted += 1
        else:
            print("WARN missing", p)
print("deleted dds files", deleted)

# 结果核对
for rel in (GOALS, SHINE):
    for base in (ROOT, AL):
        b = (base / rel).read_bytes()
        assert b == (ROOT / rel).read_bytes()
        print(base.name, rel.name, "bom", b[:3] == b"\xef\xbb\xbf",
              "crcrlf", b.count(b"\r\r\n"),
              "strayLF", b.replace(b"\r\n", b"").count(b"\n"),
              "len", len(b))
print("remaining goals", names_in(ROOT / GOALS))
print("remaining dds", sorted(p.name for p in (ROOT / TEXDIR).glob("*.dds")))
