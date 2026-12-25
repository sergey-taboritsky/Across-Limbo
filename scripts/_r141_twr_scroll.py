"""R141 对照 TWR fifth_internationale_members_container 重写三栏：
固定栏高 + margin + verticalScrollbar + gridbox 100%%（保留三数组 + dynamic_lists）。
"""
from pathlib import Path

REPO = Path(".")
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL = "interface/gui/TNW_SWI_GUI.gui"

COLS = [("ruling", 0, "SWI_ruling_title", "SWI_ruling_title_tt"),
        ("opposition", 150, "SWI_opposition_title", "SWI_opposition_title_tt"),
        ("observer", 300, "SWI_observer_title", "SWI_observer_title_tt")]

parts = ['guiTypes = {', '\tcontainerWindowType = {',
         '\t\tname = "TNW_SWI_members_gui_container"',
         '\t\tposition = { x = 0 y = 0 }',
         '\t\tsize = { width = 450 height = 400 }', '']

for col, x, title, tt in COLS:
    parts += [
        '\t\tcontainerWindowType = {',
        f'\t\t\tname = "SWI_{col}_column"',
        f'\t\t\tposition = {{ x = {x} y = 0 }}',
        '\t\t\tsize = { width = 150 height = 400 }',
        '\t\t\tbackground = {',
        '\t\t\t\tname = "Background"',
        '\t\t\t\tquadTextureSprite = GFX_tiled_bg',
        '\t\t\t}',
        '\t\t\tmargin = { top = 10 bottom = 15 }',
        '\t\t\tverticalScrollbar = "right_vertical_slider"',
        '',
        '\t\t\tgridboxtype = {',
        f'\t\t\t\tname = "SWI_{col}_grid"',
        '\t\t\t\tposition = { x = 2 y = 26 }',
        '\t\t\t\tsize = { width = 100%% height = 100%% }',
        '\t\t\t\torientation = upper_left',
        '\t\t\t\tslotsize = { width = 100%% height = 28 }',
        '\t\t\t\tmax_slots_horizontal = 1',
        '\t\t\t}',
        '',
        '\t\t\tinstantTextboxType = {',
        f'\t\t\t\tname = "{title}"',
        '\t\t\t\tposition = { x = 0 y = 0 }',
        '\t\t\t\tfont = "hoi_16mbs"',
        f'\t\t\t\ttext = "{title}"',
        '\t\t\t\tmaxWidth = 150',
        '\t\t\t\tmaxHeight = 24',
        '\t\t\t\tformat = center',
        '\t\t\t\talwaystransparent = yes',
        f'\t\t\t\tpdx_tooltip = "{tt}"',
        '\t\t\t}',
        '\t\t}', '']

parts += ['\t}', '']

for col, _, _, _ in COLS:
    parts += [
        '\tcontainerWindowType = {',
        f'\t\tname = "TNW_SWI_party_entry_{col}"',
        '\t\tposition = { x = 0 y = 0 }',
        '\t\tsize = { width = 132 height = 26 }',
        '\t\tclipping = yes',
        '',
        '\t\tbackground = {',
        '\t\t\tquadTextureSprite = "GFX_tiled_paper_bg2"',
        '\t\t}',
        '',
        '\t\tinstantTextboxType = {',
        f'\t\t\tname = "SWI_party_entry_name_{col}"',
        '\t\t\tposition = { x = 2 y = 1 }',
        '\t\t\tfont = "hoi_16mbs"',
        '\t\t\ttext = "[GetSWIPartyName]"',
        '\t\t\tmaxWidth = 128',
        '\t\t\tmaxHeight = 22',
        '\t\t\tformat = center',
        '\t\t\talwaystransparent = yes',
        '\t\t}',
        '\t}', '']

parts[-1] = parts[-1].rstrip('\n')
parts += ['}']

text = '\n'.join(parts).rstrip('\n') + '\n'
b = text.replace('\n', '\r\n').encode('utf-8')
assert not b.startswith(b'\xef\xbb\xbf')
assert b'\n' not in b.replace(b'\r\n', b'')
(REPO / REL).write_bytes(b)
(GAME / REL).write_bytes(b)

# 同步验证器 GUI 段
vp = REPO / "scripts/_r141_verify.py"
vs = vp.read_bytes().decode("utf-8").replace("\r\n", "\n")
lines = vs.split("\n")
a = next(i for i, l in enumerate(lines) if l.startswith('check("dirty = SWI_gui_version"'))
b_idx = next(i for i, l in enumerate(lines) if "SWI_diag_static_text" in l)
new = [
    'check("dirty = SWI_gui_version" in sgui, "scripted_gui dirty hook")',
    'check("dynamic_lists" in sgui, "dynamic_lists present")',
    'check("GetSWISlot_" not in gui, "no fixed-slot remnants in GUI")',
    'check(gui.count(\'margin = { top = 10 bottom = 15 }\') == 3, "GUI column margin x3 (TWR)")',
    'check(gui.count(\'verticalScrollbar = "right_vertical_slider"\') == 3, "GUI column verticalScrollbar x3 (TWR)")',
    'check(gui.count(\'size = { width = 150 height = 400 }\') == 3, "GUI fixed column height 400 x3")',
]
for col, x, title, _ in COLS:
    new += [
        f'check(\'name = "SWI_{col}_column"\' in gui, "GUI column {col}")',
        f'check(\'SWI_{col}_grid = {{\' in sgui, "scripted_gui list {col}")',
        f'check(\'array = SWI_{col}_array\' in sgui, "scripted_gui array {col}")',
        'check("value = SWI_party_value" in sgui, "scripted_gui declares value var")',
        f'check(\'entry_container = TNW_SWI_party_entry_{col}\' in sgui, "scripted_gui entry {col}")',
        f'check(\'name = "{title}"\' in gui, "GUI title {col}")',
        f'check(\'name = "SWI_{col}_grid"\' in gui, "GUI grid {col}")',
        f'check(\'position = {{ x = {x} y = 0 }}\' in gui, "GUI column pos {col}")',
        f'check(\'name = "TNW_SWI_party_entry_{col}"\' in gui, "GUI entry {col}")',
    ]
new += [
    'check("size = { width = 100%% height = 100%% }" in gui, "GUI grid size 100%% (TWR)")',
    'check("slotsize = { width = 100%% height = 28 }" in gui, "GUI slot 100%% x 28 (TWR)")',
    'check("orientation = upper_left" in gui, "GUI grid orientation upper_left")',
    'check("max_slots_horizontal = 1" in gui, "GUI max_slots_horizontal 1")',
    'check("max_slots_vertical" not in gui and "add_horizontal" not in gui, "no dynamic slot height / overlap params")',
    'check(gui.count(\'text = "[GetSWIPartyName]"\') == 3, "GUI entry defined_text hook x3")',
    'check(gui.count(\'quadTextureSprite = "GFX_tiled_paper_bg2"\') == 3, "GUI entry background x3")',
    'check(gui.count("alwaystransparent = yes") == 6, "GUI title/entry alwaystransparent x6")',
    'check(all(re.search(rf\'^ SWI_party_{i}:0 "\\\\[[A-Z]{{3}}\\\\.GetFlag\\\\] \', loc, re.M) for i in range(1, 20)), "19 party flags in loc")',
]
# 修正非 f-string 的 {col} 占位
new = [l.replace('"GUI column {col}"', f'"GUI column {col}"')
        .replace('"GUI title {col}"', f'"GUI title {col}"')
        .replace('"GUI grid {col}"', f'"GUI grid {col}"')
        .replace('"GUI column pos {col}"', f'"GUI column pos {col}"')
        .replace('"GUI entry {col}"', f'"GUI entry {col}"')
        .replace('"scripted_gui list {col}"', f'"scripted_gui list {col}"')
        .replace('"scripted_gui array {col}"', f'"scripted_gui array {col}"')
        .replace('"scripted_gui entry {col}"', f'"scripted_gui entry {col}"')
        for l in new]
lines[a:b_idx] = new
vp.write_bytes(("\n".join(lines)).replace("\n", "\r\n").encode("utf-8"))
print("TWR scroll layout applied; repo == AL_HBS:", (GAME / REL).read_bytes() == b)
