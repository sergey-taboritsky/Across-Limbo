# -*- coding: utf-8 -*-
"""R141 GUI 对齐 TWR fifth_internationale_decision_ui：三栏内嵌容器 + 条目底板 + 国旗 + 去悬浮黑框。"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def write_both(rel: str, data: bytes) -> None:
    (REPO / rel).write_bytes(data)
    (GAME / rel).write_bytes(data)


COLS = [("ruling", 0), ("opposition", 150), ("observer", 300)]
TITLES = {"ruling": "SWI_ruling_title", "opposition": "SWI_opposition_title", "observer": "SWI_observer_title"}

parts = ['guiTypes = {\n\tcontainerWindowType = {\n\t\tname = "TNW_SWI_members_gui_container"\n\t\tposition = { x = 0 y = 0 }\n\t\tsize = { width = 450 height = 400 }\n']
for col, x in COLS:
    parts.append(f'''
		containerWindowType = {{
			name = "SWI_{col}_column"
			position = {{ x = {x} y = 0 }}
			size = {{ width = 150 height = 400 }}
			background = {{
				quadTextureSprite = "GFX_tiled_bg"
			}}

			instantTextBoxType = {{
				name = "{TITLES[col]}"
				position = {{ x = 0 y = 4 }}
				font = "hoi_16mbs"
				text = "{TITLES[col]}"
				maxWidth = 150
				maxHeight = 20
				format = center
				alwaystransparent = yes
				pdx_tooltip = "{TITLES[col]}_tt"
			}}

			gridboxtype = {{
				name = "SWI_{col}_grid"
				position = {{ x = 0 y = 26 }}
				size = {{ width = 100%% height = 100%% }}
				orientation = upper_left
				slotsize = {{ width = 100%% height = 28 }}
				max_slots_horizontal = 1
				add_horizontal = no
			}}
		}}
''')
parts.append('\t}\n')
for col, _ in COLS:
    parts.append(f'''
	containerWindowType = {{
		name = "TNW_SWI_party_entry_{col}"
		position = {{ x = 0 y = 0 }}
		size = {{ width = 150 height = 28 }}
		clipping = yes

		background = {{
			quadTextureSprite = "GFX_tiled_paper_bg2"
		}}

		instantTextboxType = {{
			name = "SWI_party_entry_name_{col}"
			position = {{ x = 2 y = 2 }}
			font = "hoi_16mbs"
			text = "SWI_party_entry_name"
			maxWidth = 146
			maxHeight = 24
			format = center
			alwaystransparent = yes
		}}
	}}
''')
parts.append('}\n')
gui = "".join(parts).replace("\n", "\r\n").encode("utf-8")
assert not gui.startswith(b"\xef\xbb\xbf")
write_both("interface/gui/TNW_SWI_GUI.gui", gui)

# 19 个党名加国旗（原版 [TAG.GetFlag] 本地化标记，与 TNW_econ_l 同款）
FLAG = {
    1: "FRA", 2: "ENG", 3: "NOR", 4: "SPR", 5: "PHI",
    6: "FRA", 7: "CHI", 8: "KOR", 9: "SOV", 10: "JAP",
    11: "JAP", 12: "JAP", 13: "MAL", 14: "INS", 15: "RAJ",
    16: "CHI", 17: "CHI", 18: "INS", 19: "RAJ",
}
loc_rel = "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
loc = (REPO / loc_rel).read_bytes()
lines = loc.split(b"\r\n")
out = []
for l in lines:
    for pid, tag in FLAG.items():
        prefix = f" SWI_party_{pid}:0 ".encode("utf-8")
        if l.startswith(prefix):
            name = l[len(prefix):].decode("utf-8")
            assert name.startswith('"') and name.endswith('"') and "[GetFlag]" not in name, name
            l = prefix + ('"' + f"[{tag}.GetFlag] " + name[1:]).encode("utf-8")
            break
    out.append(l)
loc2 = b"\r\n".join(out)
assert loc2.startswith(b"\xef\xbb\xbfl_simp_chinese:") and loc2.count(b"\xef\xbb\xbf") == 1
assert b"\n" not in loc2.replace(b"\r\n", b"")
write_both(loc_rel, loc2)

print("GUI rewritten (TWR style), 19 party flags added")
