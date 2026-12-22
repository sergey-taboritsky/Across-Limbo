#!/usr/bin/env python3
"""R138 专项验证：注册完整性、回填/升级落位、字节规约、双写一致。"""
import re
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
KR = Path("D:/steam/steamapps/workshop/content/394360/1521695605")
passed = failed = 0


def check(ok, msg):
    global passed, failed
    if ok:
        passed += 1
    else:
        failed += 1
        print("FAIL:", msg)


def byte_ok(p, bom=False):
    b = p.read_bytes()
    return (b.startswith(b"\xef\xbb\xbf") == bom and
            b.count(b"\r\r\n") == 0 and
            b.replace(b"\r\n", b"").count(b"\n") == 0)


# 1. registry
reg = {}
for line in (ROOT / "dev_file/r138_generic_icons.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    stem, name, src = line.split("\t")
    reg[stem] = name
check(len(reg) == 513, f"registry rows {len(reg)}")
goal = (ROOT / "interface/picture_gfx/TNW_goals.gfx").read_text(encoding="utf-8")
shine = (ROOT / "interface/picture_gfx/TNW_goals_shine.gfx").read_text(encoding="utf-8")
gset = set(re.findall(r'name\s*=\s*"([^"]+)"', goal))
sset = set(re.findall(r'name\s*=\s*"([^"]+)"', shine))
for stem, name in reg.items():
    check(name in gset, f"missing goal sprite {name}")
    check(name + "_shine" in sset, f"missing shine sprite {name}")
    rp = ROOT / f"gfx/interface/goals/{stem}.png"
    ap = AL / f"gfx/interface/goals/{stem}.png"
    kp = KR / f"gfx/interface/goals/{stem}.png"
    check(rp.exists() and ap.exists(), f"png missing {stem}")
    if rp.exists() and ap.exists():
        check(rp.read_bytes() == ap.read_bytes() == kp.read_bytes(), f"png mismatch {stem}")
# 2. byte specs
for rel in ("interface/picture_gfx/TNW_goals.gfx", "interface/picture_gfx/TNW_goals_shine.gfx",
            "dev_file/r138_generic_icons.tsv", "dev_file/r138_fill_map.tsv",
            "dev_file/r138_upgrade_map.tsv"):
    check(byte_ok(ROOT / rel), f"byte spec {rel}")
    check((ROOT / rel).read_bytes() == (AL / rel).read_bytes() if "picture_gfx" in rel else True,
          f"double write {rel}")
# 3. focus icons
fill = {}
for line in (ROOT / "dev_file/r138_fill_map.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    fid, stem, name = line.split("\t")
    fill[fid] = name
up = {}
for line in (ROOT / "dev_file/r138_upgrade_map.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    fid, old, new = line.split("\t")
    up[fid] = (old, new)
check(len(fill) == 210, f"fill rows {len(fill)}")
check(len(up) == 65, f"upgrade rows {len(up)}")
all_icons = {}
for p in sorted((ROOT / "common/national_focus").glob("TNW_*FocusTree.txt")):
    s = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for m in re.finditer(r"^\s*focus\s*=\s*\{", s, re.M):
        i, d = m.end(), 1
        while i < len(s):
            if s[i] == "{":
                d += 1
            elif s[i] == "}":
                d -= 1
                if d == 0:
                    break
            i += 1
        b = s[m.start():i + 1]
        im = re.search(r"^\s*id\s*=\s*([A-Za-z0-9_]+)", b, re.M)
        ic = re.search(r"^\s*icon\s*=\s*([A-Za-z0-9_-]+)", b, re.M)
        if im and ic:
            all_icons[im.group(1)] = ic.group(1)
    b = (ROOT / "common/national_focus" / p.name).read_bytes()
    check(byte_ok(ROOT / "common/national_focus" / p.name, bom=b.startswith(b"\xef\xbb\xbf")),
          f"focus byte spec {p.name}")
    check(b == (AL / "common/national_focus" / p.name).read_bytes(), f"focus double write {p.name}")
check(not any(v == "GFX_goal_unknown" for v in all_icons.values()), "GFX_goal_unknown remains")
for fid, name in fill.items():
    check(all_icons.get(fid) == name, f"fill not applied {fid}: {all_icons.get(fid)} != {name}")
for fid, (old, new) in up.items():
    check(all_icons.get(fid) == new, f"upgrade not applied {fid}: {all_icons.get(fid)} != {new}")
    check(old != new, f"upgrade no-op {fid}")
# 4. all used generic icons registered
used = {v for v in all_icons.values() if v.startswith("GFX_goal_generic_")}
for name in sorted(used):
    check(name in gset, f"used generic icon unregistered {name}")
print(f"R138 verify: {passed} PASS / {failed} FAIL")
raise SystemExit(1 if failed else 0)
