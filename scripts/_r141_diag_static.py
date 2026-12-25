# -*- coding: utf-8 -*-
"""R141 二分诊断：在主容器加静态文字与图标，同时 gridbox/entry_container 对齐原版 MTG 规范"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUI = ROOT / "interface/gui/TNW_SWI_GUI.gui"
SGUI = ROOT / "common/scripted_guis/TNW_SWI_gui.txt"
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def rw(path: Path, text: str):
    b = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    assert not b.startswith(b"\xef\xbb\xbf")
    assert b.count(b"\n") == b.count(b"\r\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b)
    (AL / path.relative_to(ROOT)).parent.mkdir(parents=True, exist_ok=True)
    (AL / path.relative_to(ROOT)).write_bytes(b)
    return len(b)


# --- GUI ---
s = GUI.read_bytes().decode("utf-8").replace("\r\n", "\n")

# 1. background 去掉可选 name 字段，对齐 welcome 已验证写法
assert s.count('\t\t\tname = "Background"\n') == 4
s = s.replace('\t\t\tname = "Background"\n', '')

# 2. 三栏 gridbox 用绝对高度 + 原版 format，去掉 100%% 百分比不确定性
old_grid = ('\t\t\tsize = { width = 150 height = 100%% }\n'
            '\t\t\tslotsize = { width = 150 height = 28 }\n'
            '\t\t\tmax_slots_horizontal = 1\n'
            '\t\t\tmax_slots_vertical = 114514\n'
            '\t\t\tadd_horizontal = no')
new_grid = ('\t\t\tsize = { width = 150 height = 360 }\n'
            '\t\t\tslotsize = { width = 150 height = 28 }\n'
            '\t\t\tmax_slots_horizontal = 1\n'
            '\t\t\tmax_slots_vertical = 13\n'
            '\t\t\tadd_horizontal = no\n'
            '\t\t\tformat = "UPPER_LEFT"')
assert s.count(old_grid) == 3, s.count(old_grid)
s = s.replace(old_grid, new_grid)

# 3. 主容器底部加静态诊断元素（不依赖任何数组/defined_text）
diag = '''
		instantTextBoxType = {
			name = "SWI_diag_static_text"
			position = { x = 0 y = 26 }
			font = "hoi_16mbs"
			text = "SWI_diag_static_text"
			maxWidth = 450
			maxHeight = 20
			format = left
		}
'''
anchor = '\t}\n\n\tcontainerWindowType = {\n\t\tname = "TNW_SWI_party_entry_ruling"'
assert s.count(anchor) == 1
s = s.replace(anchor, diag + anchor)

print("GUI bytes =", rw(GUI, s))

# --- scripted_gui ---
t = SGUI.read_bytes().decode("utf-8").replace("\r\n", "\n")
for col in ("ruling", "opposition", "observer"):
    a = f'entry_container = TNW_SWI_party_entry_{col}'
    b = f'entry_container = "TNW_SWI_party_entry_{col}"'
    assert t.count(a) == 1
    t = t.replace(a, b)
print("SGUI bytes =", rw(SGUI, t))

# --- 本地化加诊断文字 ---
LOC = ROOT / "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
lb = LOC.read_bytes()
ls = lb.decode("utf-8-sig").replace("\r\n", "\n")
assert "SWI_diag_static_text" not in ls
ls = ls.rstrip("\n") + '\n SWI_diag_static_text:0 "§WDIAG SWI STATIC TEXT OK"\n'
out = b"\xef\xbb\xbf" + ls.replace("\n", "\r\n").encode("utf-8")
assert out.count(b"\xef\xbb\xbf") == 1 and out.count(b"\n") == out.count(b"\r\n")
LOC.write_bytes(out)
(AL / LOC.relative_to(ROOT)).write_bytes(out)
print("LOC bytes =", len(out))
