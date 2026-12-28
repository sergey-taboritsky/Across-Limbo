# -*- coding: utf-8 -*-
"""R149: 将 31 个共享国策的 FRA_* ID 统一改为 SWI_*，并把共享本地化迁出法国文件。"""
from pathlib import Path
import re

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")

SHARED = "common/national_focus/TNW_SWI_shared_focus.txt"
FRA = "common/national_focus/TNW_FRA_FocusTree.txt"
ENG = "common/national_focus/TNW_ENG_FocusTree.txt"
USA = "common/national_focus/TNW_USA_FocusTree.txt"
FRA_LOC = "localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml"
SWI_LOC = "localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml"

FOCUS_FILES = [SHARED, FRA, ENG, USA]


def norm(p):
    return p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def write_common(rel, txt):
    b = txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    assert not b.startswith(b"\xef\xbb\xbf")
    for base in (ROOT, AL):
        (base / rel).write_bytes(b)


def write_loc(rel, txt):
    b = b"\xef\xbb\xbf" + txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    for base in (ROOT, AL):
        (base / rel).write_bytes(b)


sh = norm(ROOT / SHARED)
old_ids = re.findall(r"^shared_focus = \{\n\tid = (FRA_[A-Za-z0-9_]+)", sh, re.M)
if old_ids:
    assert len(old_ids) == 31 and len(set(old_ids)) == 31
    mapping = {old: "SWI_" + old[4:] for old in old_ids}
else:  # 幂等重跑：common 已改名，仅剩本地化待迁移
    swi_ids = re.findall(r"^shared_focus = \{\n\tid = (SWI_[A-Za-z0-9_]+)", sh, re.M)
    assert len(swi_ids) == 31 and len(set(swi_ids)) == 31
    mapping = {"FRA_" + i[4:]: i for i in swi_ids}
assert len(set(mapping.values())) == 31
# 确保不与现有 SWI_ 本地化键冲突
existing_swi_loc = set()
for p in (ROOT / "localisation/simp_chinese").glob("*.yml"):
    if p.name == SWI_LOC.split("/")[-1]:
        continue
    existing_swi_loc |= set(re.findall(r"^\s*(SWI_[A-Za-z0-9_]+):", norm(p), re.M))
assert not (set(mapping.values()) & existing_swi_loc), "SWI ID collision"

# 1) 共享定义：id / prerequisite / mutually_exclusive 全部替换
for old, new in mapping.items():
    sh = re.sub(r"(?<![A-Za-z0-9_])" + re.escape(old) + r"(?![A-Za-z0-9_])", new, sh)
assert sh.count("shared_focus = {") == 31
sh = sh.replace(
    "# R148 生成：31 个 shared_focus，全部零效果；FRA / ENG / USA 三棵树各自挂载。\n"
    "# 坐标沿用 drawio；法国专属左半仍保留在 TNW_FRA_FocusTree.txt 的普通 focus 中。",
    "# R148 生成、R149 统一改用 SWI_ 前缀：31 个 shared_focus，全部零效果；FRA / ENG / USA 三棵树各自挂载。\n"
    "# 坐标沿用 drawio；法国专属左半（马克思的法兰西化身分支）保留在法国树的普通 focus 中。",
)
assert not re.search(r"\bFRA_", sh), "FRA_ residue in shared focus definitions"
write_common(SHARED, sh)

# 2) 三棵树：挂载行 + 法国左半跨区前置
for rel in FOCUS_FILES[1:]:
    t = norm(ROOT / rel)
    hits = set()
    for old, new in mapping.items():
        t, n = re.subn(r"(?<![A-Za-z0-9_])" + re.escape(old) + r"(?![A-Za-z0-9_])", new, t)
        if n:
            hits.add(old)
    assert len(hits) in (0, 31), f"{rel}: expected 31 or 0 ids, got {len(hits)}"
    write_common(rel, t)

# 3) 本地化：62 行迁出到独立 SWI 文件，FRA 文件只留法国专属
loc_lines = norm(ROOT / FRA_LOC).split("\n")
moved, kept = [], []
for line in loc_lines:
    m = re.match(r"^ (FRA_[A-Za-z0-9_]+?)(_desc)?:0 ", line)
    if m and m.group(1) in mapping:
        new_key = mapping[m.group(1)] + (m.group(2) or "")
        moved.append(" " + new_key + line[m.end(1):])
    else:
        kept.append(line)
assert len(moved) in (0, 62), f"expected 62 or 0 loc lines, got {len(moved)}"
assert not re.search(r"\bFRA_", "\n".join(moved))
if moved:
    write_loc(FRA_LOC, "\n".join(kept).rstrip("\n") + "\n")
    write_loc(SWI_LOC, "\n".join(moved).rstrip("\n") + "\n")
# 修复历史运行中遗漏的 :0 标记（幂等）
swi_cur = norm(ROOT / SWI_LOC)
swi_fixed = re.sub(r'^ (SWI_[A-Za-z0-9_]+?) ("[^"]*")$', r' \1:0 \2', swi_cur, flags=re.M)
if swi_fixed != swi_cur:
    write_loc(SWI_LOC, swi_fixed)

# 4) 双写与编码复核
for rel in FOCUS_FILES:
    for base in (ROOT, AL):
        b = (base / rel).read_bytes()
        assert b[:3] != b"\xef\xbb\xbf" and b.replace(b"\r\n", b"").count(b"\n") == 0
    assert (ROOT / rel).read_bytes() == (AL / rel).read_bytes()
for rel in (FRA_LOC, SWI_LOC):
    for base in (ROOT, AL):
        b = (base / rel).read_bytes()
        assert b.startswith(b"\xef\xbb\xbf") and b[3:].replace(b"\r\n", b"").count(b"\n") == 0
    assert (ROOT / rel).read_bytes() == (AL / rel).read_bytes()

print("OK: 31 shared focus IDs FRA_ -> SWI_, 62 loc lines migrated, dual-write + encoding verified")
