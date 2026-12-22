#!/usr/bin/env python3
"""R138: 注册 KR 中「前三个字母不是国家 TAG」的国策图标为通用图标。

筛选规则（用户口径）：
  1) 取 KR 的 gfx/interface/goals/*.png；
  2) 文件名前三个字符【大小写敏感】不是任何 TAG（原版 + KR + 本模组 common/country_tags）；
  3) 排除 R133 已注册的 generic_* 图标。
命名：GFX_goal_generic_<stem>；若该名字已存在，退化为 GFX_goal_generic_kr_<stem>。
同时注册 goal 与 shine，复制 PNG 到仓库与 AL_HBS，保持无 BOM + 纯 CRLF + tab。
幂等：已注册/已复制的项跳过。
"""
import re
import shutil
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
KR = Path("D:/steam/steamapps/workshop/content/394360/1521695605")
VANILLA = Path("D:/steam/steamapps/common/Hearts of Iron IV")

GOAL = "interface/picture_gfx/TNW_goals.gfx"
SHINE = "interface/picture_gfx/TNW_goals_shine.gfx"
DEST = Path("gfx/interface/goals")
TSV = Path("dev_file/r138_generic_icons.tsv")


def collect_tags():
    tags = set()
    for d in (VANILLA / "common/country_tags", KR / "common/country_tags", ROOT / "common/country_tags"):
        for f in d.glob("*.txt"):
            for line in f.read_text(encoding="utf-8-sig", errors="ignore").splitlines():
                m = re.match(r"^\s*([A-Z][A-Z0-9]{2})\s*=", line)
                if m:
                    tags.add(m.group(1))
    return tags


def read_text(path):
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def write_text(path, s):
    path.write_bytes(s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))


def inject_before_last_close(s, block):
    idx = s.rfind("}")
    assert idx != -1
    return s[:idx] + block + s[idx:]


tags = collect_tags()
registered = set((ROOT / "dev_file/r133_icons.txt").read_text(encoding="utf-8").split())
candidates = sorted(
    p for p in (KR / DEST).glob("*.png")
    if p.stem[:3] not in tags and p.stem not in registered
)
assert len(candidates) == 513, f"candidate count = {len(candidates)}"

existing_names = set()
for f in (ROOT / "interface/picture_gfx").glob("*.gfx"):
    existing_names.update(re.findall(r'name\s*=\s*"([^"]+)"', f.read_text(encoding="utf-8-sig", errors="ignore")))

plan = []
for p in candidates:
    stem = p.stem
    name = "GFX_goal_generic_" + stem
    if name in existing_names:
        name = "GFX_goal_generic_kr_" + stem
    assert name not in existing_names, f"still collides: {name}"
    plan.append((stem, name, p))

g = read_text(ROOT / GOAL)
sh = read_text(ROOT / SHINE)
existing_goal = set(re.findall(r'name\s*=\s*"([^"]+)"', g))
existing_shine = set(re.findall(r'name\s*=\s*"([^"]+)"', sh))

goal_block = ""
shine_block = ""
added_goal = added_shine = copied = 0
for stem, name, src in plan:
    tf = f"gfx/interface/goals/{stem}.png"
    dst_r, dst_a = ROOT / tf, AL / tf
    if not dst_r.exists() or dst_r.read_bytes() != src.read_bytes():
        shutil.copyfile(src, dst_r)
        copied += 1
    if not dst_a.exists() or dst_a.read_bytes() != src.read_bytes():
        shutil.copyfile(src, dst_a)
    if name not in existing_goal:
        goal_block += (
            '\tSpriteType = {\n'
            f'\t\tname = "{name}"\n'
            f'\t\ttexturefile = "{tf}"\n'
            '\t}\n'
        )
        added_goal += 1
    sname = name + "_shine"
    if sname not in existing_shine:
        shine_block += (
            '\tSpriteType = {\n'
            f'\t\tname = "{sname}"\n'
            f'\t\ttexturefile = "{tf}"\n'
            '\t\teffectFile = "gfx/FX/buttonstate.lua"\n'
            '\t\tanimation = {\n'
            f'\t\t\tanimationmaskfile = "{tf}"\n'
            '\t\t\tanimationtexturefile = "gfx/interface/goals/shine_overlay.dds"\n'
            '\t\t\tanimationrotation = -90.0\n'
            '\t\t\tanimationlooping = no\n'
            '\t\t\tanimationtime = 0.75\n'
            '\t\t\tanimationdelay = 0\n'
            '\t\t\tanimationblendmode = "add"\n'
            '\t\t\tanimationtype = "scrolling"\n'
            '\t\t\tanimationrotationoffset = { x = 0.0 y = 0.0 }\n'
            '\t\t\tanimationtexturescale = { x = 1.0 y = 1.0 }\n'
            '\t\t}\n'
            '\t\tanimation = {\n'
            f'\t\t\tanimationmaskfile = "{tf}"\n'
            '\t\t\tanimationtexturefile = "gfx/interface/goals/shine_overlay.dds"\n'
            '\t\t\tanimationrotation = 90.0\n'
            '\t\t\tanimationlooping = no\n'
            '\t\t\tanimationtime = 0.75\n'
            '\t\t\tanimationdelay = 0\n'
            '\t\t\tanimationblendmode = "add"\n'
            '\t\t\tanimationtype = "scrolling"\n'
            '\t\t\tanimationrotationoffset = { x = 0.0 y = 0.0 }\n'
            '\t\t\tanimationtexturescale = { x = 1.0 y = 1.0 }\n'
            '\t\t}\n'
            '\t\tlegacy_lazy_load = no\n'
            '\t}\n'
        )
        added_shine += 1

if goal_block:
    write_text(ROOT / GOAL, inject_before_last_close(g, goal_block))
if shine_block:
    write_text(ROOT / SHINE, inject_before_last_close(sh, shine_block))
for rel in (GOAL, SHINE):
    data = (ROOT / rel).read_bytes()
    (AL / rel).write_bytes(data)

tsv_lines = ["stem\tsprite_name\tsource"]
for stem, name, _ in plan:
    tsv_lines.append(f"{stem}\t{name}\tKR")
write_text(ROOT / TSV, "\n".join(tsv_lines) + "\n")

for rel in (GOAL, SHINE, str(TSV)):
    b = (ROOT / rel).read_bytes()
    s = b.decode("utf-8")
    print(rel, "bom", b.startswith(b"\xef\xbb\xbf"), "crcrlf", b.count(b"\r\r\n"),
          "strayLF", b.replace(b"\r\n", b"").count(b"\n"),
          "braces", (s.count("{"), s.count("}")))
print("plan", len(plan), "copied", copied, "added goal", added_goal, "added shine", added_shine)
print("kr-prefixed", [name for _, name, _ in plan if "_kr_" in name])
