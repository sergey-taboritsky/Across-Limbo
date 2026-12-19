#!/usr/bin/env python3
"""R133: 把 266 张 generic 图标注册为 GFX_goal_generic_* + GFX_goal_generic_*_shine。
幂等：若已注册则跳过。保持无 BOM + 纯 CRLF。"""
import os, glob, re

ROOT = "C:/Users/edwar/Documents/GitHub/Across-Limbo"
AL = "C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS"
GOAL = "interface/picture_gfx/TNW_goals.gfx"
SHINE = "interface/picture_gfx/TNW_goals_shine.gfx"

icons = sorted(os.path.basename(p)[:-4] for p in glob.glob(ROOT+"/gfx/interface/goals/generic_*.png"))

def read(p):
    return open(p, encoding="utf-8").read().replace("\r\n", "\n")

def write(p, s):
    data = s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    open(p, "wb").write(data)

def inject_before_last_close(s, block):
    idx = s.rfind("}")
    assert idx != -1
    return s[:idx] + block + s[idx:]

g = read(ROOT+"/"+GOAL)
existing = set(re.findall(r'name = "(GFX_goal_generic_[^"]+)"', g))
goal_block = ""
added_goal = 0
for stem in icons:
    name = "GFX_goal_" + stem
    if name in existing:
        continue
    goal_block += (
        '\tSpriteType = {\n'
        f'\t\tname = "{name}"\n'
        f'\t\ttexturefile = "gfx/interface/goals/{stem}.png"\n'
        '\t}\n'
    )
    added_goal += 1
if goal_block:
    g = inject_before_last_close(g, goal_block)
    write(ROOT+"/"+GOAL, g)

sh = read(ROOT+"/"+SHINE)
existing_s = set(re.findall(r'name = "(GFX_goal_generic_[^"]+_shine)"', sh))
shine_block = ""
added_shine = 0
for stem in icons:
    name = "GFX_goal_" + stem + "_shine"
    if name in existing_s:
        continue
    tf = f"gfx/interface/goals/{stem}.png"
    shine_block += (
        '\tSpriteType = {\n'
        f'\t\tname = "{name}"\n'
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
if shine_block:
    sh = inject_before_last_close(sh, shine_block)
    write(ROOT+"/"+SHINE, sh)

print("added goal sprites", added_goal, "added shine sprites", added_shine)

for f in (GOAL, SHINE):
    data = open(ROOT+"/"+f, "rb").read()
    open(AL+"/"+f, "wb").write(data)
    print("synced", f, len(data))

for f in (GOAL, SHINE):
    b = open(ROOT+"/"+f, "rb").read()
    s = b.decode("utf-8")
    print(f, "bom", b.startswith(b"\xef\xbb\xbf"), "crcrlf", b.count(b"\r\r\n"),
          "strayLF", b.replace(b"\r\n", b"").count(b"\n"),
          "braces", s.count("{"), s.count("}"),
          "generic_goal", s.count("GFX_goal_generic_"))
