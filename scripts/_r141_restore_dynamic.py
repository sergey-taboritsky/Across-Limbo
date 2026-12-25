# -*- coding: utf-8 -*-
"""按用户要求恢复三数组 + dynamic_lists 动态列表架构；逐字对齐本仓已跑通的 TNW_welcome 整数数组范式。"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def write_both(rel: str, s: str) -> None:
    b = s.replace("\n", "\r\n").encode("utf-8")
    assert not b.startswith(b"\xef\xbb\xbf")
    (REPO / rel).write_bytes(b)
    (GAME / rel).write_bytes(b)


COLS = [("ruling", 0), ("opposition", 150), ("observer", 300)]

# 1. scripted_gui：三栏动态列表，索引 + 值变量 + 变更刷新
sgui = ['scripted_gui = {\n\tTNW_SWI_members_gui = {\n\t\tcontext_type = decision_category\n\t\twindow_name = "TNW_SWI_members_gui_container"\n\t\tdirty = SWI_gui_version\n\n\t\tdynamic_lists = {\n']
for col, _ in COLS:
    sgui.append(f'''\t\t\tSWI_{col}_grid = {{
\t\t\t\tarray = SWI_{col}_array
\t\t\t\tindex = {col}_idx
\t\t\t\tvalue = SWI_party_value
\t\t\t\tchange_scope = no
\t\t\t\tentry_container = TNW_SWI_party_entry_{col}
\t\t\t}}
''')
sgui.append('\t\t}\n\t}\n}\n')
write_both("common/scripted_guis/TNW_SWI_gui.txt", "".join(sgui))

# 2. scripted_localisation：GetSWIPartyName 按 SWI_party_value 输出党名键
sloc = ['defined_text = {\n\tname = GetSWIPartyName\n']
for pid in range(1, 20):
    sloc.append(f'''\ttext = {{
\t\ttrigger = {{
\t\t\tcheck_variable = {{ SWI_party_value = {pid} }}
\t\t}}
\t\tlocalization_key = SWI_party_{pid}
\t}}
''')
sloc.append('\ttext = {\n\t\tlocalization_key = ""\n\t}\n}\n')
write_both("common/scripted_localisation/TNW_SWI_scripted_localisation.txt", "".join(sloc))

# 3. GUI：逐字对齐 TNW_welcome.gui 的 gridboxtype / entry 范式
gui = ['guiTypes = {\n\tcontainerWindowType = {\n\t\tname = "TNW_SWI_members_gui_container"\n\t\tposition = { x = 0 y = 0 }\n\t\tsize = { width = 450 height = 400 }\n\n']
for col, x in COLS:
    gui.append(f'''\t\tinstantTextBoxType = {{
\t\t\tname = "SWI_{col}_title"
\t\t\tposition = {{ x = {x} y = 0 }}
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "SWI_{col}_title"
\t\t\tmaxWidth = 150
\t\t\tmaxHeight = 24
\t\t\tformat = center
\t\t\talwaystransparent = yes
\t\t\tpdx_tooltip = "SWI_{col}_title_tt"
\t\t}}

\t\tgridboxtype = {{
\t\t\tname = "SWI_{col}_grid"
\t\t\tposition = {{ x = {x} y = 26 }}
\t\t\tsize = {{ width = 150 height = 100%% }}
\t\t\tslotsize = {{ width = 150 height = 28 }}
\t\t\tmax_slots_horizontal = 1
\t\t\tmax_slots_vertical = 114514
\t\t\tadd_horizontal = no
\t\t}}

''')
gui.append('\t}\n')
for col, _ in COLS:
    gui.append(f'''
\tcontainerWindowType = {{
\t\tname = "TNW_SWI_party_entry_{col}"
\t\tposition = {{ x = 0 y = 0 }}
\t\tsize = {{ width = 150 height = 28 }}

\t\tbackground = {{
\t\t\tquadTextureSprite = "GFX_tiled_paper_bg2"
\t\t}}

\t\tinstantTextboxType = {{
\t\t\tname = "SWI_party_entry_name_{col}"
\t\t\tposition = {{ x = 2 y = 2 }}
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "[GetSWIPartyName]"
\t\t\tmaxWidth = 146
\t\t\tmaxHeight = 24
\t\t\tformat = center
\t\t\talwaystransparent = yes
\t\t}}
\t}}
''')
gui.append('}\n')
write_both("interface/gui/TNW_SWI_GUI.gui", "".join(gui))

print("Dynamic lists restored (3 x dynamic_lists, welcome gridbox spec)")
