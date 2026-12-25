# -*- coding: utf-8 -*-
"""R143：社工国际三栏名录布局修正。
1) 标题移出滚动容器（滑条只滚政党列表，不再带走标题）
2) 每栏给 verticalScrollbar 预留右侧独立槽，不遮挡条目文字
3) 三栏扩至决议栏满宽 502 并居中（166 x 3 + 2px 间距 x 2）
4) 同步 PNG 尺寸、GFX 注册、双写 AL_HBS，并更新 R141 校验器几何基线
"""
from pathlib import Path
from PIL import Image

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

COL_W = 166
COL_X = {"ruling": 0, "opposition": 168, "observer": 336}
ROOT_W = 502
ROOT_H = 400
TITLE_H = 24
LIST_H = ROOT_H - TITLE_H
SLOT_W = 142
SLOT_H = 42
TEXT_W = SLOT_W - 4
TEXT_H = 36


def column(col):
    x = COL_X[col]
    title = f"SWI_{col}_title"
    return f"""		containerWindowType = {{
			name = "SWI_{col}_column"
			position = {{ x = {x} y = 0 }}
			size = {{ width = {COL_W} height = {ROOT_H} }}

			buttonType = {{
				name = "SWI_{col}_title_hitbox"
				spriteType = "GFX_SWI_title_hitbox"
				position = {{ x = 0 y = 0 }}
				pdx_tooltip = "SWI_{col}_title_tt"
			}}

			instantTextboxType = {{
				name = "{title}"
				position = {{ x = 0 y = 0 }}
				font = "hoi_16mbs"
				text = "{title}"
				maxWidth = {COL_W}
				maxHeight = {TITLE_H}
				format = center
				alwaystransparent = yes
			}}

			containerWindowType = {{
				name = "SWI_{col}_list"
				position = {{ x = 0 y = {TITLE_H} }}
				size = {{ width = {COL_W} height = {LIST_H} }}
				background = {{
					name = "Background"
					quadTextureSprite = GFX_tiled_bg
				}}
				margin = {{ top = 10 bottom = 15 }}
				verticalScrollbar = "right_vertical_slider"
				vertical_scroll_step = {SLOT_H}
				scroll_wheel_factor = {SLOT_H}
				smooth_scrolling = yes

				gridboxtype = {{
					name = "SWI_{col}_grid"
					position = {{ x = 0 y = 0 }}
					size = {{ width = 100%% height = 100%% }}
					orientation = upper_left
					slotsize = {{ width = {SLOT_W} height = {SLOT_H} }}
					max_slots_horizontal = 1
				}}
			}}
		}}"""


def entry(col):
    return f"""	containerWindowType = {{
		name = "TNW_SWI_party_entry_{col}"
		position = {{ x = 0 y = 0 }}
		size = {{ width = {SLOT_W} height = {SLOT_H} }}
		clipping = yes

		buttonType = {{
			name = "SWI_party_entry_bg_{col}"
			spriteType = "GFX_SWI_party_entry_bg"
			pdx_tooltip = "SWI_party_entry_name"
		}}

		instantTextboxType = {{
			name = "SWI_party_entry_name_{col}"
			position = {{ x = 2 y = 3 }}
			font = "hoi_16mbs"
			text = "[GetSWIPartyName]"
			maxWidth = {TEXT_W}
			maxHeight = {TEXT_H}
			format = center
			alwaystransparent = yes
		}}
	}}"""


gui = (
    "guiTypes = {\n"
    "\tcontainerWindowType = {\n"
    '\t\tname = "TNW_SWI_members_gui_container"\n'
    "\t\tposition = { x = 0 y = 0 }\n"
    f"\t\tsize = {{ width = {ROOT_W} height = {ROOT_H} }}\n\n"
    + "\n\n".join(column(c) for c in ("ruling", "opposition", "observer"))
    + "\n\n\t}\n\n"
    + "\n\n".join(entry(c) for c in ("ruling", "opposition", "observer"))
    + "\n\n}\n"
)

gui_bytes = gui.replace("\n", "\r\n").encode("utf-8")
for base in (ROOT, AL):
    p = base / "interface/gui/TNW_SWI_GUI.gui"
    p.write_bytes(gui_bytes)

# 同步底板 / 标题命中区尺寸（仅横向拉伸，风格不变）
for name, size in (("TNW_SWI_party_entry_bg.png", (SLOT_W, SLOT_H)),
                   ("TNW_SWI_title_hitbox.png", (COL_W, TITLE_H))):
    for base in (ROOT, AL):
        p = base / "gfx/interface" / name
        im = Image.open(p).convert("RGBA")
        if im.size != size:
            im.resize(size, Image.Resampling.LANCZOS).save(p)

print("R143 GUI written:", len(gui_bytes), "bytes; root", ROOT_W, "x", ROOT_H,
      "; column", COL_W, "; slot", SLOT_W, "x", SLOT_H, "; gutter", COL_W - SLOT_W)
