# -*- coding: utf-8 -*-
"""R144：按用户提供的三政党列表重编社工国际 73 个政党。
ID 连续编号：执政 1..23，在野 24..51，观察员 52..73。
同步四份文件 + 双写 AL_HBS + 更新 R141 校验器基线。
"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
SRC = Path("C:/Users/edwar/Desktop/三政党列表.txt")
VERIFY = ROOT / "scripts/_r141_verify.py"

lines = SRC.read_text(encoding="utf-8-sig").splitlines()
roster = {}
for ln in lines:
    if "：" not in ln:
        continue
    cat, body = ln.split("：", 1)
    items = [x.strip() for x in body.rstrip("，, ").split("，") if x.strip()]
    roster[cat] = items

assert set(roster) == {"执政党", "在野党", "观察员"}, roster.keys()
parties = []
for cat in ("执政党", "在野党", "观察员"):
    for it in roster[cat]:
        tag, name = it[:3], it[3:]
        assert re.fullmatch(r"[A-Z]{3}", tag), it
        assert name and '"' not in name, it
        parties.append((cat, tag, name))

N = len(parties)
assert N == 73, N
id_of = {}
for i, (cat, tag, name) in enumerate(parties, 1):
    key = f"{tag}{name}"
    assert key not in id_of, f"duplicate party {key}"
    id_of[key] = i
print("roster:", {c: len(v) for c, v in roster.items()}, "total", N)
kor_id = id_of["KOR韩国共产党"]
jap_id = id_of["JAP日本社会党"]
print("KOR 韩国共产党 =", kor_id, "; JAP 日本社会党 =", jap_id)


def crlf(text):
    return text.replace("\r\n", "\n").replace("\n", "\r\n")


def write_both(rel, text, bom=False):
    data = crlf(text).encode("utf-8")
    if bom:
        data = b"\xef\xbb\xbf" + data
    for base in (ROOT, AL):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def arrays_init_block(indent):
    out = []
    for cat, arr in (("执政党", "SWI_ruling_array"), ("在野党", "SWI_opposition_array"), ("观察员", "SWI_observer_array")):
        ids = list(range(1, len(roster["执政党"]) + 1)) if cat == "执政党" else (
            list(range(len(roster["执政党"]) + 1, len(roster["执政党"]) + len(roster["在野党"]) + 1)) if cat == "在野党" else
            list(range(len(roster["执政党"]) + len(roster["在野党"]) + 1, N + 1)))
        out.append(f"{indent}# {cat}: {ids[0]}..{ids[-1]}")
        for i in ids:
            out.append(f"{indent}add_to_array = {{ {arr} = {i} }}")
    return "\r\n".join(out)


# 1. on_startup 内联初始化
rel = "common/on_actions/TNW_on_startup_on_actions.txt"
for base in (ROOT, AL):
    p = base / rel
    txt = p.read_bytes().decode("utf-8-sig")
    start = txt.index("clear_array = SWI_ruling_array")
    end = txt.index("set_variable = { SWI_init_done = 1 }", start)
    indent = "\t\t\t\t"
    new = ("clear_array = SWI_ruling_array\r\n"
           "clear_array = SWI_opposition_array\r\n"
           "clear_array = SWI_observer_array\r\n"
           + arrays_init_block(indent) + "\r\n")
    txt = txt[:start] + new + txt[end:]
    p.write_bytes(txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))

# 2. scripted_effects（顶格定义，无外层 wrapper）
eff = f"""# 社会主义工人国际 · 三栏名录初始化与席位变动

TNW_SWI_init_effect = {{
\tif = {{
\t\tlimit = {{
\t\t\tNOT = {{ check_variable = {{ SWI_init_done = 1 }} }}
\t\t}}
\t\tclear_array = SWI_ruling_array
\t\tclear_array = SWI_opposition_array
\t\tclear_array = SWI_observer_array

{arrays_init_block(chr(9) * 2)}
\t\tset_variable = {{ SWI_init_done = 1 }}
\t\tadd_to_variable = {{ SWI_gui_version = 1 }}
\t}}
}}

# 韩共上台（TNW_KOR.4.g / KOR_path_park）：韩国共产党 {kor_id} 在野党 -> 执政党
TNW_SWI_KOR_communist_promote_effect = {{
\tevery_country = {{
\t\tremove_from_array = {{ SWI_opposition_array = {kor_id} }}
\t\tadd_to_array = {{ SWI_ruling_array = {kor_id} }}
\t\tadd_to_variable = {{ SWI_gui_version = 1 }}
\t}}
}}

# 南日本完成首次选举（米山提携政府 / 社会革命一段论）：日本社会党 {jap_id} 在野党 -> 执政党
TNW_SWI_JAP_socialist_promote_effect = {{
\tevery_country = {{
\t\tremove_from_array = {{ SWI_opposition_array = {jap_id} }}
\t\tadd_to_array = {{ SWI_ruling_array = {jap_id} }}
\t\tadd_to_variable = {{ SWI_gui_version = 1 }}
\t}}
}}
"""
write_both("common/scripted_effects/TNW_SWI_scripted_effects.txt", eff)

# 3. scripted_localisation
sloc = ["defined_text = {", "\tname = GetSWIPartyName", "\ttext = {"]
for i in range(1, N + 1):
    sloc += [
        "\t\ttrigger = {",
        f"\t\t\tcheck_variable = {{ SWI_party_value = {i} }}",
        "\t\t}",
        f"\t\tlocalization_key = SWI_party_{i}",
        "\t}",
        "\ttext = {" if i < N else "",
    ]
sloc += ["\t\tlocalization_key = \"\"", "\t}", "}"]
sloc = [s for s in sloc if s != ""]
write_both("common/scripted_localisation/TNW_SWI_scripted_localisation.txt", "\n".join(sloc) + "\n")

# 4. 本地化（单 BOM + 纯 CRLF，[TAG.GetFlag] 与中文之间必须有 1 个空格）
rel = "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
loc_path = ROOT / rel
head = loc_path.read_text(encoding="utf-8-sig").splitlines()
head = [ln for ln in head if not re.match(r"^\s*SWI_party_\d+:", ln)]
body = [f" SWI_party_{i}:0 \"[{tag}.GetFlag] {name}\"" for i, (_, tag, name) in enumerate(parties, 1)]
write_both(rel, "\n".join(head + body) + "\n", bom=True)

# 5. 更新 _r141_verify.py 基线
v = VERIFY.read_text(encoding="utf-8")
n_r, n_o, n_b = len(roster["执政党"]), len(roster["在野党"]), len(roster["观察员"])
v = v.replace(
    'EXPECTED = {\n    "ruling": (5, [1, 2, 3, 4, 5]),\n    "opposition": (10, [6, 7, 8, 9, 10, 11, 12, 13, 14, 15]),\n    "observer": (4, [16, 17, 18, 19]),\n}',
    'EXPECTED = {\n'
    f'    "ruling": ({n_r}, list(range(1, {n_r + 1}))),\n'
    f'    "opposition": ({n_o}, list(range({n_r + 1}, {n_r + n_o + 1}))),\n'
    f'    "observer": ({n_b}, list(range({n_r + n_o + 1}, {N + 1}))),\n'
    '}'
)
v = v.replace('check(len(all_ids) == 19 and len(set(all_ids)) == 19, "19 unique party ids")',
              f'check(len(all_ids) == {N} and len(set(all_ids)) == {N}, "{N} unique party ids")')
v = v.replace('("TNW_SWI_KOR_communist_promote_effect", 8), ("TNW_SWI_JAP_socialist_promote_effect", 11)',
              f'("TNW_SWI_KOR_communist_promote_effect", {kor_id}), ("TNW_SWI_JAP_socialist_promote_effect", {jap_id})')
# 替换 19 条硬编码的 defined_text / loc 检查为 1..N 循环
start = v.index('check(f"check_variable = {{ SWI_party_value = 1 }}" in sloc')
end = v.index('for title in ("SWI_ruling_title"', start)
v = v[:start] + (
    'for i in range(1, ' + str(N + 1) + '):\n'
    '    check(f"check_variable = {{ SWI_party_value = {i} }}" in sloc, f"defined_text value={i}")\n'
    '    check(f"localization_key = SWI_party_{i}" in sloc, f"defined_text -> party {i}")\n'
    '    check(f"SWI_party_{i}" in loc_keys and loc_keys[f"SWI_party_{i}"], f"loc SWI_party_{i} non-empty")\n'
) + v[end:]
v = v.replace('for i in range(1, 20)), "19 party flags in loc")',
              f'for i in range(1, {N + 1})), "{N} party flags in loc")')
VERIFY.write_bytes(v.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
print("R144 applied; verify baseline updated")
