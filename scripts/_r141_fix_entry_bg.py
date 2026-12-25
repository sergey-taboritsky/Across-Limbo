"""R141 修正：条目底板由 corneredTileSpriteType(GFX_tiled_paper_bg2) 换成固定 132x26 的简单 spriteType，
避免条目被撑成整栏高、后一条覆盖前一条；标题与条目 tooltip 挂在 buttonType 上。
保持三数组 + dynamic_lists + TWR 固定栏高/滚轮架构不变。
"""
from pathlib import Path
from PIL import Image, ImageDraw

REPO = Path(".")
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

def dual_write(rel: str, data: bytes):
    (REPO / rel).write_bytes(data)
    (GAME / rel).write_bytes(data)

# 1. 生成固定尺寸简单 sprite 贴图
def make_entry_png():
    im = Image.new("RGBA", (132, 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 131, 25], fill=(186, 178, 158, 255), outline=(62, 56, 46, 255))
    d.line([(1, 1), (130, 1)], fill=(224, 216, 196, 255))
    d.line([(1, 24), (130, 24)], fill=(110, 102, 88, 255))
    return im

def make_title_hitbox_png():
    # 与栏背景 GFX_tiled_bg 深色一致，仅作 tooltip 命中区
    im = Image.new("RGBA", (150, 24), (26, 28, 32, 255))
    return im

for name, im in [("TNW_SWI_party_entry_bg.png", make_entry_png()),
                 ("TNW_SWI_title_hitbox.png", make_title_hitbox_png())]:
    rel = "gfx/interface/" + name
    p = REPO / rel
    (GAME / rel).parent.mkdir(parents=True, exist_ok=True)
    im.save(p)
    im.save(GAME / rel)

# 2. 注册 .gfx（无 BOM、纯 CRLF）
gfx = """spriteType = {
\tname = "GFX_SWI_party_entry_bg"
\ttextureFile = "gfx/interface/TNW_SWI_party_entry_bg.png"
}

spriteType = {
\tname = "GFX_SWI_title_hitbox"
\ttextureFile = "gfx/interface/TNW_SWI_title_hitbox.png"
}
"""
dual_write("interface/TNW_SWI.gfx", gfx.replace("\n", "\r\n").encode("utf-8"))

# 3. 重写 GUI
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
        '\t\t\t\tposition = { x = 0 y = 26 }',
        '\t\t\t\tsize = { width = 100%% height = 100%% }',
        '\t\t\t\torientation = upper_left',
        '\t\t\t\tslotsize = { width = 132 height = 26 }',
        '\t\t\t\tmax_slots_horizontal = 1',
        '\t\t\t}',
        '',
        '\t\t\tbuttonType = {',
        f'\t\t\t\tname = "SWI_{col}_title_hitbox"',
        '\t\t\t\tspriteType = "GFX_SWI_title_hitbox"',
        '\t\t\t\tposition = { x = 0 y = 0 }',
        f'\t\t\t\tpdx_tooltip = "{tt}"',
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
        '\t\tbuttonType = {',
        f'\t\t\tname = "SWI_party_entry_bg_{col}"',
        '\t\t\tspriteType = "GFX_SWI_party_entry_bg"',
        '\t\t\tpdx_tooltip = "SWI_party_entry_name"',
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
gui = ('\n'.join(parts).rstrip('\n') + '\n').replace('\n', '\r\n').encode('utf-8')
dual_write("interface/gui/TNW_SWI_GUI.gui", gui)

# 4. 同步验证器
vp = REPO / "scripts/_r141_verify.py"
vs = vp.read_bytes().decode('utf-8').replace('\r\n', '\n')
lines = vs.split('\n')
a = next(i for i, l in enumerate(lines) if l.startswith('check("dirty = SWI_gui_version"'))
b = next(i for i, l in enumerate(lines) if "SWI_diag_static_text" in l)
new = [
    'check("dirty = SWI_gui_version" in sgui, "scripted_gui dirty hook")',
    'check("dynamic_lists" in sgui, "dynamic_lists present")',
    'check("GetSWISlot_" not in gui, "no fixed-slot remnants in GUI")',
    'check(gui.count(\'margin = { top = 10 bottom = 15 }\') == 3, "GUI column margin x3 (TWR)")',
    'check(gui.count(\'verticalScrollbar = "right_vertical_slider"\') == 3, "GUI column verticalScrollbar x3 (TWR)")',
    'check(gui.count(\'size = { width = 150 height = 400 }\') == 3, "GUI fixed column height 400 x3")',
    'check("GFX_tiled_paper_bg2" not in gui, "no corneredTileSpriteType entry background")',
    'check(gui.count(\'spriteType = "GFX_SWI_party_entry_bg"\') == 3, "entry simple spriteType x3")',
    'check(gui.count(\'spriteType = "GFX_SWI_title_hitbox"\') == 3, "title hitbox button x3")',
    'check(gui.count(\'pdx_tooltip = "SWI_\') == 6, "title + entry tooltip x6")',
]
for col, x, title, tt in COLS:
    new += [
        f'check(\'name = "SWI_{col}_column"\' in gui, "GUI column {col}")',
        f'check(\'SWI_{col}_grid = {{\' in sgui, "scripted_gui list {col}")',
        f'check(\'array = SWI_{col}_array\' in sgui, "scripted_gui array {col}")',
        'check("value = SWI_party_value" in sgui, "scripted_gui declares value var")',
        f'check(\'entry_container = TNW_SWI_party_entry_{col}\' in sgui, "scripted_gui entry {col}")',
        f'check(\'name = "{title}"\' in gui, "GUI title {col}")',
        f'check(\'name = "SWI_{col}_grid"\' in gui, "GUI grid {col}")',
        f'check(\'pdx_tooltip = "{tt}"\' in gui, "GUI title tooltip {col}")',
        f'check(\'name = "TNW_SWI_party_entry_{col}"\' in gui, "GUI entry {col}")',
    ]
new += [
    'check("size = { width = 100%% height = 100%% }" in gui, "GUI grid size 100%% (TWR)")',
    'check("slotsize = { width = 132 height = 26 }" in gui, "GUI slot 132 x 26")',
    'check("orientation = upper_left" in gui, "GUI grid orientation upper_left")',
    'check("max_slots_horizontal = 1" in gui, "GUI max_slots_horizontal 1")',
    'check("max_slots_vertical" not in gui and "add_horizontal" not in gui, "no dynamic slot height / overlap params")',
    'check(gui.count(\'text = "[GetSWIPartyName]"\') == 3, "GUI entry defined_text hook x3")',
    'check(gui.count("alwaystransparent = yes") == 6, "GUI title/entry alwaystransparent x6")',
    'check(all(re.search(r\'^ SWI_party_\' + str(i) + r\':0 "\\[[A-Z]{3}\\.GetFlag\\] \', loc, re.M) for i in range(1, 20)), "19 party flags in loc")',
]
lines[a:b] = new
vp.write_bytes(("\n".join(lines)).replace("\n", "\r\n").encode("utf-8"))
print("entry background fixed; repo == AL_HBS:", (GAME / "interface/gui/TNW_SWI_GUI.gui").read_bytes() == gui)
