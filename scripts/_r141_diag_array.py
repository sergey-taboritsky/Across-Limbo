# -*- coding: utf-8 -*-
"""R141 二层诊断：显示数组初始化状态 + 补 dirty 刷新钩子"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def rw(rel: str, text: str, bom: bool = False):
    p = ROOT / rel
    b = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    if bom:
        b = b"\xef\xbb\xbf" + b
    else:
        assert not b.startswith(b"\xef\xbb\xbf")
    assert b.count(b"\n") == b.count(b"\r\n")
    p.write_bytes(b)
    (AL / rel).parent.mkdir(parents=True, exist_ok=True)
    (AL / rel).write_bytes(b)
    return len(b)


# 1. scripted_gui 加 dirty，对齐 welcome 与原版 MTG
sgui = "common/scripted_guis/TNW_SWI_gui.txt"
s = (ROOT / sgui).read_bytes().decode("utf-8").replace("\r\n", "\n")
assert 'window_name = "TNW_SWI_members_gui_container"' in s
assert "dirty = SWI_gui_version" not in s
s = s.replace(
    '\t\twindow_name = "TNW_SWI_members_gui_container"\n',
    '\t\twindow_name = "TNW_SWI_members_gui_container"\n'
    '\t\tdirty = SWI_gui_version\n'
)
print("SGUI", rw(sgui, s))

# 2. 初始化与 promote 效果中都刷新 dirty 计数器
eff = "common/scripted_effects/TNW_SWI_scripted_effects.txt"
e = (ROOT / eff).read_bytes().decode("utf-8").replace("\r\n", "\n")
assert "SWI_gui_version" not in e
e = e.replace(
    "\t\tset_variable = { SWI_init_done = 1 }\n",
    "\t\tset_variable = { SWI_init_done = 1 }\n"
    "\t\tadd_to_variable = { SWI_gui_version = 1 }\n"
)
e = e.replace(
    "\t\tadd_to_array = { SWI_ruling_array = 8 }\n",
    "\t\tadd_to_array = { SWI_ruling_array = 8 }\n"
    "\t\tadd_to_variable = { SWI_gui_version = 1 }\n"
)
e = e.replace(
    "\t\tadd_to_array = { SWI_ruling_array = 11 }\n",
    "\t\tadd_to_array = { SWI_ruling_array = 11 }\n"
    "\t\tadd_to_variable = { SWI_gui_version = 1 }\n"
)
assert e.count("SWI_gui_version") == 3
print("EFF", rw(eff, e))

# 3. GUI 静态诊断文字改为 [GetSWIDiag]，实时显示数组初始化状态
gui = "interface/gui/TNW_SWI_GUI.gui"
g = (ROOT / gui).read_bytes().decode("utf-8").replace("\r\n", "\n")
assert 'text = "SWI_diag_static_text"' in g
g = g.replace('text = "SWI_diag_static_text"', 'text = "[GetSWIDiag]"')
print("GUI", rw(gui, g))

# 4. defined_text 检测 SWI_init_done + is_in_array
sloc = "common/scripted_localisation/TNW_SWI_scripted_localisation.txt"
t = (ROOT / sloc).read_bytes().decode("utf-8").replace("\r\n", "\n")
diag_dt = '''
defined_text = {
	name = GetSWIDiag
	text = {
		trigger = {
			check_variable = { SWI_init_done = 1 }
			is_in_array = { SWI_ruling_array = 1 }
		}
		localization_key = SWI_diag_init_ok
	}
	text = {
		localization_key = SWI_diag_init_missing
	}
}
'''
t = t.rstrip("\n") + "\n" + diag_dt
print("SLOC", rw(sloc, t))

# 5. 本地化追加两条诊断键
loc = "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
l = (ROOT / loc).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")
l = l.replace(
    ' SWI_diag_static_text:0 "§WDIAG SWI STATIC TEXT OK"\n',
    ' SWI_diag_init_ok:0 "§GDIAG INIT OK / ARRAY HAS 1"\n'
    ' SWI_diag_init_missing:0 "§RDIAG INIT MISSING / ARRAY EMPTY"\n'
)
assert "SWI_diag_static_text" not in l and "SWI_diag_init_ok" in l
print("LOC", rw(loc, l, bom=True))
