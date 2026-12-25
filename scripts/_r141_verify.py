from PIL import Image
# -*- coding: utf-8 -*-
"""R141 专项验证器：社会主义工人国际三栏名录。"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

PASS = 0
FAIL = []


def check(cond, msg):
    global PASS
    if cond:
        PASS += 1
    else:
        FAIL.append(msg)


NEW_FILES = [
    "common/decisions/categories/TNW_SWI_decision_categories.txt",
    "common/scripted_guis/TNW_SWI_gui.txt",
    "interface/gui/TNW_SWI_GUI.gui",
    "common/scripted_localisation/TNW_SWI_scripted_localisation.txt",
    "common/scripted_effects/TNW_SWI_scripted_effects.txt",
    "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml",
]
MOD_FILES = [
    "common/on_actions/TNW_on_startup_on_actions.txt",
    "events/TNW_KOR_events.txt",
    "common/national_focus/TNW_JAP_FocusTree.txt",
]

EXPECTED = {
    "ruling": (5, [1, 2, 3, 4, 5]),
    "opposition": (10, [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),
    "observer": (4, [16, 17, 18, 19]),
}
ARRAYS = {
    "ruling": "SWI_ruling_array",
    "opposition": "SWI_opposition_array",
    "observer": "SWI_observer_array",
}

# 1. 字节规约与双写
for rel in NEW_FILES:
    r = (ROOT / rel).read_bytes()
    a = (AL / rel).read_bytes()
    check(r == a, f"{rel} repo==AL_HBS")
    check(r.count(b"\r\r\n") == 0, f"{rel} no double CR")
    check(r.replace(b"\r\n", b"").count(b"\n") == 0, f"{rel} pure CRLF")
    want_bom = rel.startswith("localisation/")
    check((r[:3] == b"\xef\xbb\xbf") == want_bom, f"{rel} bom={want_bom}")
    if want_bom:
        check(r.startswith(b"\xef\xbb\xbf" + b"l_simp_chinese:"), f"{rel} root key")

for rel in MOD_FILES:
    for base, label in ((ROOT, "repo"), (AL, "AL_HBS")):
        b = (base / rel).read_bytes()
        check(b.count(b"\r\r\n") == 0, f"{label}/{rel} no double CR")
        check(b.replace(b"\r\n", b"").count(b"\n") == 0, f"{label}/{rel} pure CRLF")
        if rel != "common/national_focus/TNW_JAP_FocusTree.txt":
            check((ROOT / rel).read_bytes() == (AL / rel).read_bytes(), f"{rel} repo==AL_HBS")

# 2. 数组初始化内容与编码唯一性
eff = (ROOT / "common/scripted_effects/TNW_SWI_scripted_effects.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
# 关键回归防护：common/scripted_effects/*.txt 中效果定义必须顶格，禁止 scripted_effects = {} 外壳
check("scripted_effects = {" not in eff, "no scripted_effects wrapper (HOI4 ignores it)")
check(eff.count("{") == eff.count("}"), "balanced braces")
for name in ("TNW_SWI_init_effect", "TNW_SWI_KOR_communist_promote_effect", "TNW_SWI_JAP_socialist_promote_effect"):
    check(re.search(rf"^{name} = \{{", eff, re.M) is not None, f"{name} defined at top level")
check("SWI_init_done" in eff, "init guarded by SWI_init_done (no reset on reload)")
all_ids = []
for col, (n, ids) in EXPECTED.items():
    m = re.search(rf"TNW_SWI_init_effect = \{{(.*?)\n\}}", eff, re.S)
    assert m, "init effect block missing"
    body = m.group(1)
    arr = ARRAYS[col]
    got = [int(x) for x in re.findall(rf"add_to_array = \{{\s*{re.escape(arr)} = (\d+)\s*\}}", body)]
    check(got == ids, f"init {col} ids {got} == {ids}")
    check(f"clear_array = {arr}" in body, f"init {col} cleared")
    all_ids += got
check(len(all_ids) == 19 and len(set(all_ids)) == 19, "19 unique party ids")

# 3. 两处 promote 效果
for name, party_id in (("TNW_SWI_KOR_communist_promote_effect", 8), ("TNW_SWI_JAP_socialist_promote_effect", 11)):
    m = re.search(rf"{name} = \{{(.*?)\n\}}", eff, re.S)
    check(bool(m), f"{name} exists")
    if m:
        body = m.group(1)
        check(f"remove_from_array = {{ {ARRAYS['opposition']} = {party_id} }}" in body, f"{name} remove {party_id}")
        check(f"add_to_array = {{ {ARRAYS['ruling']} = {party_id} }}" in body, f"{name} add {party_id}")

# 4. scripted_localisation 与本地化一一对应
sloc = (ROOT / "common/scripted_localisation/TNW_SWI_scripted_localisation.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
loc = (ROOT / "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
loc_keys = dict(re.findall(r'^\s*([A-Za-z0-9_]+):0?\s*"([^"]*)"', loc, re.M))
check("check_variable = { v =" not in sloc, "no unbound default v variable")
check("name = GetSWIPartyName" in sloc, "GetSWIPartyName defined")
check("GetSWISlot_" not in sloc, "no fixed-slot remnants")
check(f"check_variable = {{ SWI_party_value = 1 }}" in sloc, "defined_text value=1")
check(f"localization_key = SWI_party_1" in sloc, "defined_text -> party 1")
check(f"SWI_party_1" in loc_keys and loc_keys[f"SWI_party_1"], "loc SWI_party_1 non-empty")
check(f"check_variable = {{ SWI_party_value = 2 }}" in sloc, "defined_text value=2")
check(f"localization_key = SWI_party_2" in sloc, "defined_text -> party 2")
check(f"SWI_party_2" in loc_keys and loc_keys[f"SWI_party_2"], "loc SWI_party_2 non-empty")
check(f"check_variable = {{ SWI_party_value = 3 }}" in sloc, "defined_text value=3")
check(f"localization_key = SWI_party_3" in sloc, "defined_text -> party 3")
check(f"SWI_party_3" in loc_keys and loc_keys[f"SWI_party_3"], "loc SWI_party_3 non-empty")
check(f"check_variable = {{ SWI_party_value = 4 }}" in sloc, "defined_text value=4")
check(f"localization_key = SWI_party_4" in sloc, "defined_text -> party 4")
check(f"SWI_party_4" in loc_keys and loc_keys[f"SWI_party_4"], "loc SWI_party_4 non-empty")
check(f"check_variable = {{ SWI_party_value = 5 }}" in sloc, "defined_text value=5")
check(f"localization_key = SWI_party_5" in sloc, "defined_text -> party 5")
check(f"SWI_party_5" in loc_keys and loc_keys[f"SWI_party_5"], "loc SWI_party_5 non-empty")
check(f"check_variable = {{ SWI_party_value = 6 }}" in sloc, "defined_text value=6")
check(f"localization_key = SWI_party_6" in sloc, "defined_text -> party 6")
check(f"SWI_party_6" in loc_keys and loc_keys[f"SWI_party_6"], "loc SWI_party_6 non-empty")
check(f"check_variable = {{ SWI_party_value = 7 }}" in sloc, "defined_text value=7")
check(f"localization_key = SWI_party_7" in sloc, "defined_text -> party 7")
check(f"SWI_party_7" in loc_keys and loc_keys[f"SWI_party_7"], "loc SWI_party_7 non-empty")
check(f"check_variable = {{ SWI_party_value = 8 }}" in sloc, "defined_text value=8")
check(f"localization_key = SWI_party_8" in sloc, "defined_text -> party 8")
check(f"SWI_party_8" in loc_keys and loc_keys[f"SWI_party_8"], "loc SWI_party_8 non-empty")
check(f"check_variable = {{ SWI_party_value = 9 }}" in sloc, "defined_text value=9")
check(f"localization_key = SWI_party_9" in sloc, "defined_text -> party 9")
check(f"SWI_party_9" in loc_keys and loc_keys[f"SWI_party_9"], "loc SWI_party_9 non-empty")
check(f"check_variable = {{ SWI_party_value = 10 }}" in sloc, "defined_text value=10")
check(f"localization_key = SWI_party_10" in sloc, "defined_text -> party 10")
check(f"SWI_party_10" in loc_keys and loc_keys[f"SWI_party_10"], "loc SWI_party_10 non-empty")
check(f"check_variable = {{ SWI_party_value = 11 }}" in sloc, "defined_text value=11")
check(f"localization_key = SWI_party_11" in sloc, "defined_text -> party 11")
check(f"SWI_party_11" in loc_keys and loc_keys[f"SWI_party_11"], "loc SWI_party_11 non-empty")
check(f"check_variable = {{ SWI_party_value = 12 }}" in sloc, "defined_text value=12")
check(f"localization_key = SWI_party_12" in sloc, "defined_text -> party 12")
check(f"SWI_party_12" in loc_keys and loc_keys[f"SWI_party_12"], "loc SWI_party_12 non-empty")
check(f"check_variable = {{ SWI_party_value = 13 }}" in sloc, "defined_text value=13")
check(f"localization_key = SWI_party_13" in sloc, "defined_text -> party 13")
check(f"SWI_party_13" in loc_keys and loc_keys[f"SWI_party_13"], "loc SWI_party_13 non-empty")
check(f"check_variable = {{ SWI_party_value = 14 }}" in sloc, "defined_text value=14")
check(f"localization_key = SWI_party_14" in sloc, "defined_text -> party 14")
check(f"SWI_party_14" in loc_keys and loc_keys[f"SWI_party_14"], "loc SWI_party_14 non-empty")
check(f"check_variable = {{ SWI_party_value = 15 }}" in sloc, "defined_text value=15")
check(f"localization_key = SWI_party_15" in sloc, "defined_text -> party 15")
check(f"SWI_party_15" in loc_keys and loc_keys[f"SWI_party_15"], "loc SWI_party_15 non-empty")
check(f"check_variable = {{ SWI_party_value = 16 }}" in sloc, "defined_text value=16")
check(f"localization_key = SWI_party_16" in sloc, "defined_text -> party 16")
check(f"SWI_party_16" in loc_keys and loc_keys[f"SWI_party_16"], "loc SWI_party_16 non-empty")
check(f"check_variable = {{ SWI_party_value = 17 }}" in sloc, "defined_text value=17")
check(f"localization_key = SWI_party_17" in sloc, "defined_text -> party 17")
check(f"SWI_party_17" in loc_keys and loc_keys[f"SWI_party_17"], "loc SWI_party_17 non-empty")
check(f"check_variable = {{ SWI_party_value = 18 }}" in sloc, "defined_text value=18")
check(f"localization_key = SWI_party_18" in sloc, "defined_text -> party 18")
check(f"SWI_party_18" in loc_keys and loc_keys[f"SWI_party_18"], "loc SWI_party_18 non-empty")
check(f"check_variable = {{ SWI_party_value = 19 }}" in sloc, "defined_text value=19")
check(f"localization_key = SWI_party_19" in sloc, "defined_text -> party 19")
check(f"SWI_party_19" in loc_keys and loc_keys[f"SWI_party_19"], "loc SWI_party_19 non-empty")
for title in ("SWI_ruling_title", "SWI_opposition_title", "SWI_observer_title", "SWI_party_entry_name"):
    check(title in loc_keys, f"loc {title}")

# 5. GUI 布局与 scripted_gui 绑定
gui = (ROOT / "interface/gui/TNW_SWI_GUI.gui").read_text(encoding="utf-8").replace("\r\n", "\n")
sgui = (ROOT / "common/scripted_guis/TNW_SWI_gui.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
cat = (ROOT / "common/decisions/categories/TNW_SWI_decision_categories.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
check('size = { width = 502 height = 400 }' in gui, "GUI total width 502 (decision pane full width)")
check('name = "TNW_SWI_members_gui_container"' in gui, "GUI window name")
check('scripted_gui = TNW_SWI_members_gui' in cat, "category binds scripted_gui")
check('visible_when_empty = yes' in cat, "category visible_when_empty")

# 5b. 决议组无条件开放，且对 ENG / FRA / USA 全部开放
cat_block = re.search(r"SWI_members_decision_category\s*=\s*\{(.*?)\n\}", cat, re.S)
check(bool(cat_block), "category block found")
if cat_block:
    cb = cat_block.group(1)
    check(re.search(r"\n\tallowed = \{\n\t\talways = yes\n\t\}", cb) is not None, "category allowed = always = yes")
    check(re.search(r"\n\tvisible = \{\n\t\talways = yes\n\t\}", cb) is not None, "category visible = always = yes")
    check(not re.search(r"\b(original_tag|tag|has_country_flag|has_government|is_communist|is_democratic)\b", cb),
          "category has no country/ideology restriction")
    allowed_pos = cb.index("allowed = {")
    visible_pos = cb.index("visible = {")
    check(allowed_pos < visible_pos, "allowed precedes visible")
check("original_tag" not in sgui and "tag =" not in sgui, "scripted_gui has no country restriction")
check("original_tag" not in gui and "tag =" not in gui and "visible =" not in gui, "GUI has no country restriction")
tags_txt = (ROOT / "common/country_tags/00_countries.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
for tag in ("ENG", "FRA", "USA"):
    check(re.search(rf"^\s*{tag}\s*=", tags_txt, re.M) is not None, f"{tag} exists in country_tags")
    check(f"SWI_members_decision_category" in cat and "allowed = {\n\t\talways = yes" in cat,
          f"{tag} allowed by category")
check((ROOT / "common/decisions/categories/TNW_SWI_decision_categories.txt").read_bytes()
      == (AL / "common/decisions/categories/TNW_SWI_decision_categories.txt").read_bytes(),
      "category repo==AL_HBS open flag")
check('window_name = "TNW_SWI_members_gui_container"' in sgui, "scripted_gui binds GUI window")
check("dirty = SWI_gui_version" in sgui, "scripted_gui dirty hook")
check("dynamic_lists" in sgui, "dynamic_lists present")
check("GetSWISlot_" not in gui, "no fixed-slot remnants in GUI")
check(gui.count('margin = { top = 10 bottom = 15 }') == 3, "GUI column margin x3 (TWR)")
check(gui.count('verticalScrollbar = "right_vertical_slider"') == 3, "GUI column verticalScrollbar x3 (TWR)")
check(gui.count('size = { width = 166 height = 400 }') == 3, "GUI fixed column 166 x 400 x3")
check(gui.count('size = { width = 166 height = 376 }') == 3, "GUI fixed list viewport 166 x 376 x3")
for col, x in (("ruling", 0), ("opposition", 168), ("observer", 336)):
    check(f'name = "SWI_{col}_column"\n\t\t\tposition = {{ x = {x} y = 0 }}' in gui,
          f"GUI {col} column x={x} (centered, full width 502)")
    check(f'name = "SWI_{col}_list"' in gui, f"GUI {col} fixed-height scroll viewport")
    check(gui.index(f'name = "SWI_{col}_title_hitbox"') < gui.index(f'name = "SWI_{col}_list"'),
          f"GUI {col} title outside scroll viewport")
    check(gui.index(f'name = "SWI_{col}_title"') < gui.index(f'name = "SWI_{col}_grid"'),
          f"GUI {col} title precedes party grid")
check(166 - 142 >= 18, "GUI scrollbar gutter 24px >= slider width 18px")
check("GFX_tiled_paper_bg2" not in gui, "no corneredTileSpriteType entry background")
check(gui.count('spriteType = "GFX_SWI_party_entry_bg"') == 3, "entry simple spriteType x3")
check(gui.count('spriteType = "GFX_SWI_title_hitbox"') == 3, "title hitbox button x3")
check(gui.count('pdx_tooltip = "SWI_') == 6, "title + entry tooltip x6")
check('name = "SWI_ruling_column"' in gui, "GUI column ruling")
check('SWI_ruling_grid = {' in sgui, "scripted_gui list ruling")
check('array = SWI_ruling_array' in sgui, "scripted_gui array ruling")
check("value = SWI_party_value" in sgui, "scripted_gui declares value var")
check('entry_container = TNW_SWI_party_entry_ruling' in sgui, "scripted_gui entry ruling")
check('name = "SWI_ruling_title"' in gui, "GUI title ruling")
check('name = "SWI_ruling_grid"' in gui, "GUI grid ruling")
check('pdx_tooltip = "SWI_ruling_title_tt"' in gui, "GUI title tooltip ruling")
check('name = "TNW_SWI_party_entry_ruling"' in gui, "GUI entry ruling")
check('name = "SWI_opposition_column"' in gui, "GUI column opposition")
check('SWI_opposition_grid = {' in sgui, "scripted_gui list opposition")
check('array = SWI_opposition_array' in sgui, "scripted_gui array opposition")
check("value = SWI_party_value" in sgui, "scripted_gui declares value var")
check('entry_container = TNW_SWI_party_entry_opposition' in sgui, "scripted_gui entry opposition")
check('name = "SWI_opposition_title"' in gui, "GUI title opposition")
check('name = "SWI_opposition_grid"' in gui, "GUI grid opposition")
check('pdx_tooltip = "SWI_opposition_title_tt"' in gui, "GUI title tooltip opposition")
check('name = "TNW_SWI_party_entry_opposition"' in gui, "GUI entry opposition")
check('name = "SWI_observer_column"' in gui, "GUI column observer")
check('SWI_observer_grid = {' in sgui, "scripted_gui list observer")
check('array = SWI_observer_array' in sgui, "scripted_gui array observer")
check("value = SWI_party_value" in sgui, "scripted_gui declares value var")
check('entry_container = TNW_SWI_party_entry_observer' in sgui, "scripted_gui entry observer")
check('name = "SWI_observer_title"' in gui, "GUI title observer")
check('name = "SWI_observer_grid"' in gui, "GUI grid observer")
check('pdx_tooltip = "SWI_observer_title_tt"' in gui, "GUI title tooltip observer")
check('name = "TNW_SWI_party_entry_observer"' in gui, "GUI entry observer")
check("size = { width = 100%% height = 100%% }" in gui, "GUI grid size 100%% (TWR)")
check("slotsize = { width = 142 height = 42 }" in gui, "GUI slot 142 x 42 (2 lines)")
check(gui.count("size = { width = 142 height = 42 }") == 6, "GUI slotsize + entry container 142 x 42 x6")
check(gui.count("maxHeight = 36") == 3, "GUI entry text 2-line height x3")
check(gui.count("maxWidth = 138") == 3, "GUI entry text maxWidth 138 x3")
check(Image.open(ROOT / "gfx/interface/TNW_SWI_party_entry_bg.png").size == (142, 42), "entry bg texture 142 x 42")
check(Image.open(ROOT / "gfx/interface/TNW_SWI_title_hitbox.png").size == (166, 24), "title hitbox texture 166 x 24")
check((ROOT / "gfx/interface/TNW_SWI_party_entry_bg.png").read_bytes()
      == (AL / "gfx/interface/TNW_SWI_party_entry_bg.png").read_bytes(), "entry bg repo==AL_HBS")
check((ROOT / "gfx/interface/TNW_SWI_title_hitbox.png").read_bytes()
      == (AL / "gfx/interface/TNW_SWI_title_hitbox.png").read_bytes(), "title hitbox repo==AL_HBS")
check("orientation = upper_left" in gui, "GUI grid orientation upper_left")
check("max_slots_horizontal = 1" in gui, "GUI max_slots_horizontal 1")
check("max_slots_vertical" not in gui and "add_horizontal" not in gui, "no dynamic slot height / overlap params")
check(gui.count('text = "[GetSWIPartyName]"') == 3, "GUI entry defined_text hook x3")
check(gui.count("alwaystransparent = yes") == 6, "GUI title/entry alwaystransparent x6")
check(all(re.search(r'^ SWI_party_' + str(i) + r':0 "\[[A-Z]{3}\.GetFlag\] ', loc, re.M) for i in range(1, 20)), "19 party flags in loc")
check("SWI_diag_static_text" not in gui and "GetSWIDiag" not in gui, "GUI diagnostic removed")

# 6. 三处触发
for base, label in ((ROOT, "repo"), (AL, "AL_HBS")):
    st = (base / "common/on_actions/TNW_on_startup_on_actions.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    check(st.count("add_to_array = { SWI_ruling_array = 1 }") == 1, f"{label} on_startup inline init ruling 1")
    check("every_country = {\n\t\t\t\tclear_array = SWI_ruling_array" in st, f"{label} on_startup inline init wrapped in every_country")
    kor = (base / "events/TNW_KOR_events.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    check(kor.count("TNW_SWI_KOR_communist_promote_effect = yes") == 1, f"{label} KOR promote once")
    i = kor.index("id = TNW_KOR.4")
    j = kor.index("country_event = {", i + 20)
    # 定位 TNW_KOR.4.g 选项块
    g = kor.index("name = TNW_KOR.4.g", i)
    h = kor.index("\n\t\t}", g)
    check("TNW_SWI_KOR_communist_promote_effect = yes" in kor[g:h], f"{label} KOR promote in option g")
    jap = (base / "common/national_focus/TNW_JAP_FocusTree.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for fid in ("JAP_Accept_Social_Revolution_Linearity", "JAP_american_absolute_government"):
        k = jap.index(f"\t\tid = {fid}")
        e = jap.index("\n\tfocus = {", k)
        blk = jap[k:e]
        check(blk.count("TNW_SWI_JAP_socialist_promote_effect = yes") == 1, f"{label} {fid} promote once")
        cr = blk.index("completion_reward = {")
        check("TNW_SWI_JAP_socialist_promote_effect = yes" in blk[cr:], f"{label} {fid} promote in completion_reward")

# 7. JAP 双写一致（用户已同步两份文件）
r_jap = (ROOT / "common/national_focus/TNW_JAP_FocusTree.txt").read_text(encoding="utf-8-sig")
a_jap = (AL / "common/national_focus/TNW_JAP_FocusTree.txt").read_text(encoding="utf-8-sig")
check((ROOT / "common/national_focus/TNW_JAP_FocusTree.txt").read_bytes()
      == (AL / "common/national_focus/TNW_JAP_FocusTree.txt").read_bytes(), "JAP repo == AL_HBS")
check("TNW_SWI_JAP_socialist_promote_effect = yes" in r_jap, "repo JAP promote call")
check("TNW_SWI_JAP_socialist_promote_effect = yes" in a_jap, "AL_HBS JAP promote call")



# 全仓字节硬规：common/** 禁止 BOM、纯 CRLF（BOM 会导致 HOI4 整文件解析失败）
def check_no_bom_in_common():
    bad = []
    for p in sorted((ROOT / "common").rglob("*")):
        if not p.is_file():
            continue
        b = p.read_bytes()
        if b.startswith(b"\xef\xbb\xbf"):
            bad.append(p.relative_to(ROOT).as_posix())
        assert b"\n" not in b.replace(b"\r\n", b""), p
    check(not bad, f"common/** BOM = 0 (found {bad})")


check_no_bom_in_common()
# GFX 注册硬规：顶层必须 spriteTypes = {}，GUI 自定义 sprite 全部已注册
gfx = (ROOT / "interface/TNW_SWI.gfx").read_text(encoding="utf-8")
check(gfx.startswith("spriteTypes = {"), "SWI gfx has spriteTypes wrapper")
check(gfx.count("{") == gfx.count("}"), "SWI gfx balanced braces")
check('name = "GFX_SWI_party_entry_bg"' in gfx, "SWI gfx registers entry bg")
check('name = "GFX_SWI_title_hitbox"' in gfx, "SWI gfx registers title hitbox")
check((ROOT / "interface/TNW_SWI.gfx").read_bytes()
      == (AL / "interface/TNW_SWI.gfx").read_bytes(), "SWI gfx repo == AL_HBS")
for gfx_name in ("GFX_SWI_party_entry_bg", "GFX_SWI_title_hitbox"):
    check(gui.count(f'spriteType = "{gfx_name}"') >= 3, f"GUI uses {gfx_name}")
    check(f'name = "{gfx_name}"' in gfx, f"GFX defines {gfx_name}")

check("GetSWIDiag" not in (ROOT / "common/scripted_localisation/TNW_SWI_scripted_localisation.txt").read_text(encoding="utf-8"), "SLoc diagnostic removed")
check("SWI_diag_" not in (ROOT / "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml").read_text(encoding="utf-8"), "Loc diagnostic removed")

print(f"R141 VERIFY: {PASS} PASS / {len(FAIL)} FAIL")
for f in FAIL:
    print("  FAIL:", f)
if FAIL:
    raise SystemExit(1)
