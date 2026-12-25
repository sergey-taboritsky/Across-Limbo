"""R141 十五次修正：条目改为可容纳两行文字的高度（42px），同步底板贴图与文本区。"""
from pathlib import Path
from PIL import Image

ROOT = Path(".")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL_GUI = "interface/gui/TNW_SWI_GUI.gui"
REL_PNG = "gfx/interface/TNW_SWI_party_entry_bg.png"

W, H = 132, 42
TEXT_MAX_H = 36
TEXT_Y = 3

# 1. 重绘底板贴图：沿用原 132x26 的边框/纸色样式，仅加高至 42
im = Image.new("RGBA", (W, H), (62, 56, 46, 255))
for y in range(1, H - 1):
    for x in range(1, W - 1):
        if y == 1:
            c = (224, 216, 196, 255)
        elif y == H - 2:
            c = (110, 102, 88, 255)
        else:
            c = (186, 178, 158, 255)
        im.putpixel((x, y), c)
for base in (ROOT, AL):
    im.save(base / REL_PNG)

# 2. GUI：slotsize / entry size / 文本区全部加高
for base in (ROOT, AL):
    p = base / REL_GUI
    b = p.read_bytes()
    assert b"\n" not in b.replace(b"\r\n", b""), p
    s = b.decode("utf-8").replace("\r\n", "\n")
    assert s.count("slotsize = { width = 132 height = 26 }") == 3
    assert s.count("size = { width = 132 height = 26 }") == 6  # 3 slotsize + 3 entry
    assert s.count("maxHeight = 22") == 3
    assert s.count("position = { x = 2 y = 1 }") == 3
    s = s.replace("size = { width = 132 height = 26 }",
                  f"size = {{ width = {W} height = {H} }}")
    s = s.replace("maxHeight = 22", f"maxHeight = {TEXT_MAX_H}")
    s = s.replace("position = { x = 2 y = 1 }", f"position = {{ x = 2 y = {TEXT_Y} }}")
    p.write_bytes(s.replace("\n", "\r\n").encode("utf-8"))

# 3. 验证器同步断言
vp = ROOT / "scripts/_r141_verify.py"
vs = vp.read_bytes().decode("utf-8").replace("\r\n", "\n")
assert 'check("slotsize = { width = 132 height = 26 }" in gui, "GUI slot 132 x 26")' in vs
vs = vs.replace(
    'check("slotsize = { width = 132 height = 26 }" in gui, "GUI slot 132 x 26")',
    'check("slotsize = { width = 132 height = 42 }" in gui, "GUI slot 132 x 42 (2 lines)")\n'
    'check(gui.count("size = { width = 132 height = 42 }") == 6, "GUI slotsize + entry container 132 x 42 x6")\n'
    'check(gui.count("maxHeight = 36") == 3, "GUI entry text 2-line height x3")\n'
    'check(Image.open(ROOT / "gfx/interface/TNW_SWI_party_entry_bg.png").size == (132, 42), "entry bg texture 132 x 42")'
)
vs = "from PIL import Image\n" + vs
vp.write_bytes(vs.replace("\n", "\r\n").encode("utf-8"))
print("entry height -> 42 (2 lines), texture + GUI + verifier synced in repo + AL_HBS")
