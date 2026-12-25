# -*- coding: utf-8 -*-
"""R141: 社会主义工人国际三栏名录（执政党 / 在野党 / 观察员）实装。
按字节规约双写仓库与 AL_HBS；仅原位插入三处触发，不覆盖既有差异。
"""
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

# 固定政党编码表（1-19）
PARTIES = [
    (1,  "SWI_party_1",  "法兰西共产党",               "FRA", "ruling"),
    (2,  "SWI_party_2",  "工党",                       "ENG", "ruling"),
    (3,  "SWI_party_3",  "挪威工党",                   "NOR", "ruling"),
    (4,  "SWI_party_4",  "伊比利亚工人社会党",         "SPR", "ruling"),
    (5,  "SWI_party_5",  "菲律宾工人党",               "PHI", "ruling"),
    (6,  "SWI_party_6",  "法兰西社会党",               "FRA", "opposition"),
    (7,  "SWI_party_7",  "中国共产党",                 "CHI", "opposition"),
    (8,  "SWI_party_8",  "韩国共产党",                 "KOR", "opposition"),
    (9,  "SWI_party_9",  "俄罗斯共产党（布尔什维克）", "RUS", "opposition"),
    (10, "SWI_party_10", "日本共产党",                 "JAP", "opposition"),
    (11, "SWI_party_11", "日本社会党",                 "JAP", "opposition"),
    (12, "SWI_party_12", "日本共产主义劳动党",         "JAP", "opposition"),
    (13, "SWI_party_13", "马来亚共产主义革命联盟",     "MAL", "opposition"),
    (14, "SWI_party_14", "印度尼西亚共产主义工人党",   "INS", "opposition"),
    (15, "SWI_party_15", "印度斯坦社会主义共和协会",   "RAJ", "opposition"),
    (16, "SWI_party_16", "中国民主劳动党",             "CHI", "observer"),
    (17, "SWI_party_17", "中国国民党",                 "CHI", "observer"),
    (18, "SWI_party_18", "印度尼西亚社会民主工人党",   "INS", "observer"),
    (19, "SWI_party_19", "印度国民大会党",             "RAJ", "observer"),
]

ARRAYS = {
    "ruling": "SWI_ruling_array",
    "opposition": "SWI_opposition_array",
    "observer": "SWI_observer_array",
}

FILES = {}


def add(rel, text, bom=False):
    """统一 LF 文本 -> CRLF 字节，按需加单 BOM。"""
    data = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    FILES[rel] = data


# ---------------------------------------------------------------- 1. 决议分类
add(
    "common/decisions/categories/TNW_SWI_decision_categories.txt",
    """SWI_members_decision_category = {
	icon = GFX_decision_category_SOV_permanent_revolution
	visible = {
		always = yes
	}
	visible_when_empty = yes
	scripted_gui = TNW_SWI_members_gui
	priority = 200
}
""",
)

# ---------------------------------------------------------------- 2. scripted_gui
add(
    "common/scripted_guis/TNW_SWI_gui.txt",
    """scripted_gui = {
	TNW_SWI_members_gui = {
		context_type = decision_category
		window_name = "TNW_SWI_members_gui_container"

		dynamic_lists = {
			SWI_ruling_grid = {
				array = SWI_ruling_array
				index = SWI_ruling_index
				value = SWI_party_value
				change_scope = no
				entry_container = TNW_SWI_party_entry_ruling
			}
			SWI_opposition_grid = {
				array = SWI_opposition_array
				index = SWI_opposition_index
				value = SWI_party_value
				change_scope = no
				entry_container = TNW_SWI_party_entry_opposition
			}
			SWI_observer_grid = {
				array = SWI_observer_array
				index = SWI_observer_index
				value = SWI_party_value
				change_scope = no
				entry_container = TNW_SWI_party_entry_observer
			}
		}
	}
}
""",
)

# ---------------------------------------------------------------- 3. GUI 布局（450 宽，三列各 150）
cols = [
    ("ruling", "SWI_ruling_title", 0),
    ("opposition", "SWI_opposition_title", 150),
    ("observer", "SWI_observer_title", 300),
]
gui_head = """guiTypes = {
	containerWindowType = {
		name = "TNW_SWI_members_gui_container"
		position = { x = 0 y = 0 }
		size = { width = 450 height = 400 }

		background = {
			name = "Background"
			quadTextureSprite = "GFX_tiled_paper_bg2"
		}
"""
gui_mid = ""
for col, title, x in cols:
    gui_mid += f"""
		instantTextBoxType = {{
			name = "{title}"
			position = {{ x = {x} y = 4 }}
			font = "hoi_16mbs"
			text = "{title}"
			maxWidth = 150
			maxHeight = 20
			format = center
			pdx_tooltip = "{title}_tt"
		}}

		gridboxtype = {{
			name = "SWI_{col}_grid"
			position = {{ x = {x} y = 28 }}
			size = {{ width = 150 height = 360 }}
			slotsize = {{ width = 150 height = 28 }}
			max_slots_horizontal = 1
			max_slots_vertical = 13
			format = "UPPER_LEFT"
			add_horizontal = no
		}}
"""
gui_tail = "\t}\n"
for col, _, _ in cols:
    gui_tail += f"""
	containerWindowType = {{
		name = "TNW_SWI_party_entry_{col}"
		position = {{ x = 0 y = 0 }}
		size = {{ width = 150 height = 28 }}
		clipping = yes

		background = {{
			name = "Background"
			quadTextureSprite = "GFX_tiled_paper_bg2"
		}}

		instantTextboxType = {{
			name = "SWI_party_entry_name_{col}"
			position = {{ x = 2 y = 2 }}
			font = "hoi_16mbs"
			text = "[GetSWIPartyName]"
			maxWidth = 146
			maxHeight = 24
			format = center
			pdx_tooltip = "SWI_party_entry_name"
		}}
	}}
"""
gui_tail += "}\n"
add("interface/gui/TNW_SWI_GUI.gui", gui_head + gui_mid + gui_tail)

# ---------------------------------------------------------------- 4. scripted_localisation
lines = ["defined_text = {", "\tname = GetSWIPartyName"]
for pid, key, name, tag, col in PARTIES:
    lines += [
        "\ttext = {",
        "\t\ttrigger = {",
        f"\t\t\tcheck_variable = {{ SWI_party_value = {pid} }}",
        "\t\t}",
        f"\t\tlocalization_key = {key}",
        "\t}",
    ]
lines += [
    "\ttext = {",
    '\t\tlocalization_key = ""',
    "\t}",
    "}",
    "",
]
add("common/scripted_localisation/TNW_SWI_scripted_localisation.txt", "\n".join(lines))

# ---------------------------------------------------------------- 5. scripted_effects
eff_lines = ["scripted_effects = {", "\t# 社会主义工人国际三栏名录初始化（执政党 / 在野党 / 观察员）", "\tTNW_SWI_init_effect = {"]
for col in ARRAYS:
    eff_lines.append(f"\t\tclear_array = {ARRAYS[col]}")
eff_lines.append("")
for col in ARRAYS:
    ids = [str(p[0]) for p in PARTIES if p[4] == col]
    eff_lines.append(f"\t\t# {col}: {', '.join(ids)}")
    for pid in ids:
        eff_lines.append(f"\t\tadd_to_array = {{ {ARRAYS[col]} = {pid} }}")
    eff_lines.append("")
eff_lines += [
    "\t}",
    "",
    "\t# 韩共上台（TNW_KOR.4.g / KOR_path_park）：韩国共产党 8 在野党 -> 执政党",
    "\tTNW_SWI_KOR_communist_promote_effect = {",
    f"\t\tremove_from_array = {{ {ARRAYS['opposition']} = 8 }}",
    f"\t\tadd_to_array = {{ {ARRAYS['ruling']} = 8 }}",
    "\t}",
    "",
    "\t# 南日本完成首次选举（米山提携政府 / 社会革命一段论）：日本社会党 11 在野党 -> 执政党",
    "\tTNW_SWI_JAP_socialist_promote_effect = {",
    f"\t\tremove_from_array = {{ {ARRAYS['opposition']} = 11 }}",
    f"\t\tadd_to_array = {{ {ARRAYS['ruling']} = 11 }}",
    "\t}",
    "}",
    "",
]
add("common/scripted_effects/TNW_SWI_scripted_effects.txt", "\n".join(eff_lines))

# ---------------------------------------------------------------- 6. 本地化（单 BOM + CRLF）
loc_lines = [
    "l_simp_chinese:",
    "# 社会主义工人国际 · 三栏名录",
    ' SWI_members_decision_category: "社会主义工人国际"',
    ' SWI_members_decision_category_desc: "各国工人政党的国际名录，按执政党、在野党与观察员分列。成员身份随各国政局变动手动调整。"',
    ' SWI_ruling_title: "§G执政党§!"',
    ' SWI_ruling_title_tt: "在各自国家执政的社会主义工人国际成员党。"',
    ' SWI_opposition_title: "§Y在野党§!"',
    ' SWI_opposition_title_tt: "尚未执政的社会主义工人国际成员党。"',
    ' SWI_observer_title: "§7观察员§!"',
    ' SWI_observer_title_tt: "列席代表大会、暂不具正式成员资格的工人政党。"',
    ' SWI_party_entry_name: "[GetSWIPartyName]"',
]
for _, key, name, tag, col in PARTIES:
    loc_lines.append(f' {key}:0 "{name}"')
add("localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml", "\n".join(loc_lines) + "\n", bom=True)


# ---------------------------------------------------------------- 双写与原位插入
def patch_inplace(rel, anchor, insert, expect=1):
    for base in (ROOT, AL):
        p = base / rel
        raw = p.read_bytes()
        assert raw.count(anchor) == expect, f"{base.name}/{rel} anchor count={raw.count(anchor)} expect={expect}"
        assert raw.count(insert.rstrip(b"\r\n")) == 0, f"{base.name}/{rel} already patched"
        out = raw.replace(anchor, anchor + insert, expect)
        assert out.replace(b"\r\n", b"").count(b"\n") == 0, f"{base.name}/{rel} stray LF"
        p.write_bytes(out)
        print("patched", base.name, rel)


for rel, data in FILES.items():
    for base in (ROOT, AL):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    print("written", rel, len(data), "bytes")

# on_startup：只插入一次，保持原 BOM
patch_inplace(
    "common/on_actions/TNW_on_startup_on_actions.txt",
    "\ton_startup = {\n\t\teffect = {\n".replace("\n", "\r\n").encode("utf-8"),
    "\t\t\t# R141: 社会主义工人国际三栏名录初始化\r\n\t\t\tTNW_SWI_init_effect = yes\r\n".encode("utf-8"),
)

# 韩共上台：TNW_KOR.4.g
patch_inplace(
    "events/TNW_KOR_events.txt",
    "\t\t\tset_country_flag = KOR_path_park\r\n\t\t\tadd_ideas = phalanstere_aligned_nation\r\n\t\t\tremove_ideas = moscow_aligned_nation\r\n".encode("utf-8"),
    "\t\t\tTNW_SWI_KOR_communist_promote_effect = yes\r\n".encode("utf-8"),
)

# 日本两条互斥路线：在各自 completion_reward 末尾插入（双份文件各自保留历史差异）
for fid in ("JAP_Accept_Social_Revolution_Linearity", "JAP_american_absolute_government"):
    for base in (ROOT, AL):
        p = base / "common/national_focus/TNW_JAP_FocusTree.txt"
        raw = p.read_bytes()
        text = raw.decode("utf-8-sig").replace("\r\n", "\n")
        marker = f"\t\tid = {fid}"
        assert text.count(marker) == 1, f"{base.name}/{fid} count={text.count(marker)}"
        i = text.index(marker)
        j = text.index("\n\tfocus = {", i)
        blk = text[i:j]
        tail = "\t\t}\n\t}"
        assert blk.endswith(tail), f"{base.name}/{fid} unexpected tail"
        ins = "\t\t\tTNW_SWI_JAP_socialist_promote_effect = yes\n"
        assert "TNW_SWI_JAP_socialist_promote_effect" not in blk
        newblk = blk[: -len(tail)] + ins + tail
        newtext = text[:i] + newblk + text[j:]
        out = newtext.replace("\n", "\r\n").encode("utf-8")
        if raw[:3] == b"\xef\xbb\xbf":
            out = b"\xef\xbb\xbf" + out
        assert out.replace(b"\r\n", b"").count(b"\n") == 0
        p.write_bytes(out)
        print("patched", base.name, "TNW_JAP_FocusTree.txt", fid)
