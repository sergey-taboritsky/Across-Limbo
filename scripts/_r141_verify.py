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
check("name = GetSWIPartyName" in sloc, "GetSWIPartyName defined")
check("check_variable = { v =" not in sloc, "no unbound default v variable")
check((ROOT / "common/scripted_guis/TNW_SWI_gui.txt").read_text(encoding="utf-8").count("value = SWI_party_value") == 3,
      "all 3 dynamic_lists declare value = SWI_party_value")
for pid in range(1, 20):
    key = f"SWI_party_{pid}"
    check(f"check_variable = {{ SWI_party_value = {pid} }}" in sloc, f"defined_text SWI_party_value={pid}")
    check(f"localization_key = {key}" in sloc, f"defined_text -> {key}")
    check(key in loc_keys and loc_keys[key], f"loc {key} non-empty")
for title in ("SWI_ruling_title", "SWI_opposition_title", "SWI_observer_title", "SWI_party_entry_name"):
    check(title in loc_keys, f"loc {title}")

# 5. GUI 布局与 scripted_gui 绑定
gui = (ROOT / "interface/gui/TNW_SWI_GUI.gui").read_text(encoding="utf-8").replace("\r\n", "\n")
sgui = (ROOT / "common/scripted_guis/TNW_SWI_gui.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
cat = (ROOT / "common/decisions/categories/TNW_SWI_decision_categories.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
check('size = { width = 450 height = 400 }' in gui, "GUI total width 450")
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
for col in EXPECTED:
    check(f"name = \"SWI_{col}_grid\"" in gui, f"GUI grid {col}")
    check(f"slotsize = {{ width = 150 height = 28 }}" in gui, f"GUI {col} slot width 150")
    check("size = { width = 150 height = 100%% }" in gui, "GUI grid width 150")
    check("max_slots_horizontal = 1" in gui, "GUI grid max_slots_horizontal 1")
    check("max_slots_vertical = 13" in gui, "GUI grid max_slots_vertical 13")
    check("add_horizontal = no" in gui, "GUI grid add_horizontal no")
    check(f"array = {ARRAYS[col]}" in sgui, f"scripted_gui array {col}")
    check("value = SWI_party_value" in sgui, f"scripted_gui {col} declares value var")
    check(f"entry_container = TNW_SWI_party_entry_{col}" in sgui, f"scripted_gui entry {col}")
    check(f'name = "TNW_SWI_party_entry_{col}"' in gui, f"GUI entry {col}")
check('text = "SWI_party_entry_name"' in gui, "GUI entry text hook")

# 6. 三处触发
for base, label in ((ROOT, "repo"), (AL, "AL_HBS")):
    st = (base / "common/on_actions/TNW_on_startup_on_actions.txt").read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    check(st.count("TNW_SWI_init_effect = yes") == 1, f"{label} on_startup init once")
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

print(f"R141 VERIFY: {PASS} PASS / {len(FAIL)} FAIL")
for f in FAIL:
    print("  FAIL:", f)
if FAIL:
    raise SystemExit(1)
