# -*- coding: utf-8 -*-
"""R141 最终根因修复：清理 common/** BOM + 移除 SWI 临时诊断文字（仓库 + AL_HBS 双写）。"""
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
GAME = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")


def write_both(rel: str, data: bytes) -> None:
    (REPO / rel).write_bytes(data)
    (GAME / rel).write_bytes(data)


# 1. 全仓 common/** 去 BOM（铁律：common/** 无 BOM、纯 CRLF）
bom_files = []
for p in sorted((REPO / "common").rglob("*")):
    if not p.is_file():
        continue
    b = p.read_bytes()
    if b.startswith(b"\xef\xbb\xbf"):
        rel = p.relative_to(REPO).as_posix()
        b2 = b[3:]
        assert b"\n" not in b2.replace(b"\r\n", b""), rel
        al = GAME / rel
        assert al.exists() and al.read_bytes() == b, rel
        write_both(rel, b2)
        bom_files.append(rel)
print("BOM removed (%d):" % len(bom_files))
for f in bom_files:
    print("  ", f)

# 2. 移除 SWI 临时诊断文字，恢复干净界面
gui_rel = "interface/gui/TNW_SWI_GUI.gui"
gui = (REPO / gui_rel).read_bytes()
diag_gui = (
    b'\t\tinstantTextBoxType = {\r\n'
    b'\t\t\tname = "SWI_diag_static_text"\r\n'
    b'\t\t\tposition = { x = 0 y = 26 }\r\n'
    b'\t\t\tfont = "hoi_16mbs"\r\n'
    b'\t\t\ttext = "[GetSWIDiag]"\r\n'
    b'\t\t\tmaxWidth = 450\r\n'
    b'\t\t\tmaxHeight = 20\r\n'
    b'\t\t\tformat = left\r\n'
    b'\t\t}\r\n'
)
assert gui.count(diag_gui) == 1
write_both(gui_rel, gui.replace(diag_gui, b""))

sloc_rel = "common/scripted_localisation/TNW_SWI_scripted_localisation.txt"
sloc = (REPO / sloc_rel).read_bytes()
start = sloc.index(b"defined_text = {\r\n\tname = GetSWIDiag")
assert sloc.count(b"name = GetSWIDiag") == 1
write_both(sloc_rel, sloc[:start])

loc_rel = "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml"
loc = (REPO / loc_rel).read_bytes()
lines = loc.split(b"\r\n")
lines = [l for l in lines if not l.startswith((b" SWI_diag_init_ok:", b" SWI_diag_done_no_array:", b" SWI_diag_init_missing:"))]
write_both(loc_rel, b"\r\n".join(lines))
assert loc.startswith(b"\xef\xbb\xbfl_simp_chinese:")

# 3. 验证器：移除诊断断言，新增全仓 BOM 硬规回归
v_rel = "scripts/_r141_verify.py"
v = (REPO / v_rel).read_text(encoding="utf-8")
v = v.replace(
    'check(\'name = "SWI_diag_static_text"\' in gui, "GUI static diagnostic textbox")',
    'check("SWI_diag_static_text" not in gui and "GetSWIDiag" not in gui, "GUI diagnostic removed")',
)
assert "GUI diagnostic removed" in v
if "common/** BOM" not in v:
    v += '''

# 全仓字节硬规：common/** 禁止 BOM、纯 CRLF（BOM 会导致 HOI4 整文件解析失败）
def check_no_bom_in_common():
    bad = []
    for p in sorted((ROOT / "common").rglob("*")):
        if not p.is_file():
            continue
        b = p.read_bytes()
        if b.startswith(b"\\xef\\xbb\\xbf"):
            bad.append(p.relative_to(ROOT).as_posix())
        assert b"\\n" not in b.replace(b"\\r\\n", b""), p
    check(not bad, f"common/** BOM = 0 (found {bad})")


check_no_bom_in_common()
check("GetSWIDiag" not in (ROOT / "common/scripted_localisation/TNW_SWI_scripted_localisation.txt").read_text(encoding="utf-8"), "SLoc diagnostic removed")
check("SWI_diag_" not in (ROOT / "localisation/simp_chinese/TNW_Socialist_Workers_International_l_simp_chinese.yml").read_text(encoding="utf-8"), "Loc diagnostic removed")
'''
(REPO / v_rel).write_bytes(v.replace("\n", "\r\n").encode("utf-8"))
print("DONE")
