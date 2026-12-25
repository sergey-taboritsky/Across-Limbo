# -*- coding: utf-8 -*-
"""R141 内联初始化（与 TNW_welcome_on_startup 完全同构）+ 三级数组诊断"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def rw(rel: str, text: str, bom: bool = False):
    p = ROOT / rel
    b = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if bom:
        b = b"\xef\xbb\xbf" + b
    assert b.count(b"\n") == b.count(b"\r\n")
    p.write_bytes(b)
    (AL / rel).parent.mkdir(parents=True, exist_ok=True)
    (AL / rel).write_bytes(b)
    return len(b)


# 1. on_startup：把 scripted_effect 调用替换为与 welcome 完全同构的内联初始化
rel = "common/on_actions/TNW_on_startup_on_actions.txt"
s = (ROOT / rel).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
old = ("\t\t\t# R141: 社会主义工人国际三栏名录初始化（on_startup 作用域为 none，须包 every_country）\n"
       "\t\t\tevery_country = {\n"
       "\t\t\t\tTNW_SWI_init_effect = yes\n"
       "\t\t\t}\n")
assert s.count(old) == 1
lines = [
    "\t\t\t# R141: 社会主义工人国际三栏名录初始化（on_startup 作用域为 none，内联 every_country，对齐 welcome）",
    "\t\t\tevery_country = {",
    "\t\t\t\tif = {",
    "\t\t\t\t\tlimit = {",
    "\t\t\t\t\t\tNOT = { check_variable = { SWI_init_done = 1 } }",
    "\t\t\t\t\t}",
    "\t\t\t\t\tclear_array = SWI_ruling_array",
    "\t\t\t\t\tclear_array = SWI_opposition_array",
    "\t\t\t\t\tclear_array = SWI_observer_array",
]
for i in range(1, 6):
    lines.append(f"\t\t\t\t\tadd_to_array = {{ SWI_ruling_array = {i} }}")
for i in range(6, 16):
    lines.append(f"\t\t\t\t\tadd_to_array = {{ SWI_opposition_array = {i} }}")
for i in range(16, 20):
    lines.append(f"\t\t\t\t\tadd_to_array = {{ SWI_observer_array = {i} }}")
lines += [
    "\t\t\t\t\tset_variable = { SWI_init_done = 1 }",
    "\t\t\t\t\tadd_to_variable = { SWI_gui_version = 1 }",
    "\t\t\t\t}",
    "\t\t\t}",
]
s = s.replace(old, "\n".join(lines) + "\n")
print("ON_STARTUP", rw(rel, s, bom=True))

# 2. scripted_effects 的 limit 去掉 is_in_array，仅保留变量守卫
rel = "common/scripted_effects/TNW_SWI_scripted_effects.txt"
e = (ROOT / rel).read_bytes().decode("utf-8").replace("\r\n", "\n")
old_limit = ("\t\tlimit = {\n"
             "\t\t\tOR = {\n"
             "\t\t\t\tNOT = { check_variable = { SWI_init_done = 1 } }\n"
             "\t\t\t\tNOT = { is_in_array = { SWI_ruling_array = 1 } }\n"
             "\t\t\t}\n"
             "\t\t}")
assert e.count(old_limit) == 1
e = e.replace(old_limit, "\t\tlimit = {\n\t\t\tNOT = { check_variable = { SWI_init_done = 1 } }\n\t\t}")
print("EFF", e.count("SWI_"), rw(rel, e))

# 3. GetSWIDiag 三级诊断
rel = "common/scripted_localisation/TNW_SWI_scripted_localisation.txt"
t = (ROOT / rel).read_bytes().decode("utf-8").replace("\r\n", "\n")
idx = t.index("defined_text = {\n\tname = GetSWIDiag")
t = t[:idx] + '''defined_text = {
	name = GetSWIDiag
	text = {
		trigger = {
			check_variable = { SWI_init_done = 1 }
			is_in_array = { SWI_ruling_array = 1 }
		}
		localization_key = SWI_diag_init_ok
	}
	text = {
		trigger = {
			check_variable = { SWI_init_done = 1 }
		}
		localization_key = SWI_diag_done_no_array
	}
	text = {
		localization_key = SWI_diag_init_missing
	}
}
'''
print("SLOC", rw(rel, t))

# 4. 本地化补第三级
rel = "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
l = (ROOT / rel).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
assert "SWI_diag_done_no_array" not in l
l = l.replace(
    ' SWI_diag_init_missing:0 "§RDIAG INIT MISSING / ARRAY EMPTY"\n',
    ' SWI_diag_done_no_array:0 "§YDIAG DONE=1 BUT ARRAY EMPTY"\n'
    ' SWI_diag_init_missing:0 "§RDIAG INIT MISSING / ARRAY EMPTY"\n'
)
print("LOC", rw(rel, l, bom=True))
