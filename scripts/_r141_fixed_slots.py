# -*- coding: utf-8 -*-
"""R141 终版：放弃 gridbox/dynamic_lists 自动排布，改用绝对坐标固定槽位 + defined_text 检查数组成员。"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def write_both(rel: str, s: str) -> None:
    b = s.replace("\n", "\r\n").encode("utf-8")
    assert not b.startswith(b"\xef\xbb\xbf")
    (REPO / rel).write_bytes(b)
    (GAME / rel).write_bytes(b)


# 每栏固定槽位对应的政党编码（韩共 8 / 日本社会党 11 在 promote 后会进入执政党栏）
SLOTS = {
    "ruling": (0, [1, 2, 3, 4, 5, 8, 11]),
    "opposition": (150, [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
    "observer": (300, [16, 17, 18, 19]),
}
TITLE_KEY = {"ruling": "SWI_ruling_title", "opposition": "SWI_opposition_title", "observer": "SWI_observer_title"}

# 1. GUI：主容器 + 3 标题 + 21 个固定槽位（底板 + 文本）
gui = ['guiTypes = {\n\tcontainerWindowType = {\n\t\tname = "TNW_SWI_members_gui_container"\n\t\tposition = { x = 0 y = 0 }\n\t\tsize = { width = 450 height = 400 }\n\n']
for col, (x, pids) in SLOTS.items():
    gui.append(f'''\t\tinstantTextBoxType = {{
\t\t\tname = "{TITLE_KEY[col]}"
\t\t\tposition = {{ x = {x} y = 0 }}
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "{TITLE_KEY[col]}"
\t\t\tmaxWidth = 150
\t\t\tmaxHeight = 24
\t\t\tformat = center
\t\t\talwaystransparent = yes
\t\t\tpdx_tooltip = "{TITLE_KEY[col]}_tt"
\t\t}}

''')
    for i, pid in enumerate(pids):
        y = 26 + 28 * i
        gui.append(f'''\t\ticonType = {{
\t\t\tname = "SWI_slot_bg_{col}_{pid}"
\t\t\tposition = {{ x = {x} y = {y} }}
\t\t\tsize = {{ width = 150 height = 26 }}
\t\t\tquadTextureSprite = "GFX_tiled_paper_bg2"
\t\t}}

\t\tinstantTextBoxType = {{
\t\t\tname = "SWI_slot_text_{col}_{pid}"
\t\t\tposition = {{ x = {x + 2} y = {y + 1} }}
\t\t\tfont = "hoi_16mbs"
\t\t\ttext = "[GetSWISlot_{col}_{pid}]"
\t\t\tmaxWidth = 146
\t\t\tmaxHeight = 24
\t\t\tformat = center
\t\t\talwaystransparent = yes
\t\t}}

''')
gui.append('\t}\n}\n')
write_both("interface/gui/TNW_SWI_GUI.gui", "".join(gui))

# 2. scripted_localisation：每槽位一个 defined_text，检查该党是否在对应数组
sloc = []
for col, (_, pids) in SLOTS.items():
    for pid in pids:
        sloc.append(f'''defined_text = {{
\tname = GetSWISlot_{col}_{pid}
\ttext = {{
\t\ttrigger = {{
\t\t\tis_in_array = {{ SWI_{col}_array = {pid} }}
\t\t}}
\t\tlocalization_key = SWI_party_{pid}
\t}}
\ttext = {{
\t\tlocalization_key = ""
\t}}
}}

''')
write_both("common/scripted_localisation/TNW_SWI_scripted_localisation.txt", "".join(sloc))

# 3. scripted_gui：仅保留 dirty 刷新钩子，移除 dynamic_lists
sgui = '''scripted_gui = {
\tTNW_SWI_members_gui = {
\t\tcontext_type = decision_category
\t\twindow_name = "TNW_SWI_members_gui_container"
\t\tdirty = SWI_gui_version
\t}
}
'''
write_both("common/scripted_guis/TNW_SWI_gui.txt", sgui)

print("Fixed-slot GUI written: 3 titles + %d slots" % sum(len(p) for _, p in SLOTS.values()))
