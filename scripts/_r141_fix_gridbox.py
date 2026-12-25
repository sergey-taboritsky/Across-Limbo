"""R141 修正：去掉导致槽位高度动态拉伸/条目重叠的 max_slots_vertical + add_horizontal，
gridbox 对齐 TWR fifth_internationale_members_grid 已验证范式。
保持三数组 + dynamic_lists 架构不变。
"""
from pathlib import Path

REPO = Path(".")
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL = "interface/gui/TNW_SWI_GUI.gui"

p = REPO / REL
b = p.read_bytes()
assert not b.startswith(b"\xef\xbb\xbf")
s = b.decode("utf-8")
assert "\r\n" in s
s = s.replace("\r\n", "\n")

old = """\t\t\tsize = { width = 150 height = 100%% }
\t\t\tslotsize = { width = 150 height = 28 }
\t\t\tmax_slots_horizontal = 1
\t\t\tmax_slots_vertical = 114514
\t\t\tadd_horizontal = no"""
new = """\t\t\tsize = { width = 150 height = 100%% }
\t\t\torientation = upper_left
\t\t\tslotsize = { width = 150 height = 28 }
\t\t\tmax_slots_horizontal = 1"""
if s.count(old) == 3:
    s = s.replace(old, new)
else:
    assert s.count(new) == 3, (s.count(old), s.count(new))

# 条目容器 26 高，比 slotsize 28 留 2px 间隙，避免相邻条目边框压叠
old_bg = "size = { width = 150 height = 28 }\n\n\t\tbackground"
new_bg = "size = { width = 150 height = 26 }\n\n\t\tbackground"
if s.count(old_bg) == 3:
    s = s.replace(old_bg, new_bg)
else:
    assert s.count(new_bg) == 3
old_entry = 'text = "[GetSWIPartyName]"\n\t\t\tmaxWidth = 146\n\t\t\tmaxHeight = 24\n\t\t\tformat = center'
new_entry = 'text = "[GetSWIPartyName]"\n\t\t\tmaxWidth = 146\n\t\t\tmaxHeight = 22\n\t\t\tformat = center'
if s.count(old_entry) == 3:
    s = s.replace(old_entry, new_entry)
else:
    assert s.count(new_entry) == 3

b2 = s.replace("\n", "\r\n").encode("utf-8")
assert not b2.startswith(b"\xef\xbb\xbf")
assert b"\n" not in b2.replace(b"\r\n", b"")
p.write_bytes(b2)
(GAME / REL).write_bytes(b2)

# 同步验证器：移除旧断言，加新断言
vp = REPO / "scripts/_r141_verify.py"
vs = vp.read_bytes().decode("utf-8").replace("\r\n", "\n")
for line in [
    'check("max_slots_vertical = 114514" in gui, "GUI max_slots_vertical 114514")',
    'check("add_horizontal = no" in gui, "GUI add_horizontal no")',
]:
    if line in vs:
        vs = vs.replace(line + "\n", "")
marker = 'check("max_slots_horizontal = 1" in gui, "GUI max_slots_horizontal 1")'
assert marker in vs
extra = '\ncheck("orientation = upper_left" in gui, "GUI grid orientation upper_left")\ncheck("max_slots_vertical" not in gui and "add_horizontal" not in gui, "no dynamic slot height / overlap params")'
if 'GUI grid orientation upper_left' not in vs:
    vs = vs.replace(marker, marker + extra)
vp.write_bytes(vs.replace("\n", "\r\n").encode("utf-8"))
print("gridbox fixed; repo == AL_HBS:", (GAME / REL).read_bytes() == b2)
