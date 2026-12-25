"""R141 十四次修正：interface/TNW_SWI.gfx 缺少 spriteTypes 外层导致贴图未注册。

HOI4 所有 .gfx 文件必须顶层 spriteTypes = { spriteType = { ... } }；
此前写成裸 spriteType = { ... }，引擎静默忽略整个文件，
buttonType 引用 GFX_SWI_party_entry_bg / GFX_SWI_title_hitbox 时
回退到麦克阿瑟头像占位图（error.log 实锤 Could not find sprite type）。
"""
from pathlib import Path

ROOT = Path(".")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
REL = "interface/TNW_SWI.gfx"

old = '''spriteType = {
\tname = "GFX_SWI_party_entry_bg"
\ttextureFile = "gfx/interface/TNW_SWI_party_entry_bg.png"
}

spriteType = {
\tname = "GFX_SWI_title_hitbox"
\ttextureFile = "gfx/interface/TNW_SWI_title_hitbox.png"
}
'''

new = '''spriteTypes = {
\tspriteType = {
\t\tname = "GFX_SWI_party_entry_bg"
\t\ttextureFile = "gfx/interface/TNW_SWI_party_entry_bg.png"
\t}

\tspriteType = {
\t\tname = "GFX_SWI_title_hitbox"
\t\ttextureFile = "gfx/interface/TNW_SWI_title_hitbox.png"
\t}
}
'''

for base in (ROOT, AL):
    p = base / REL
    b = p.read_bytes()
    assert b"\n" not in b.replace(b"\r\n", b""), p
    s = b.decode("utf-8").replace("\r\n", "\n")
    assert s == old, (base, repr(s))
    p.write_bytes(new.replace("\n", "\r\n").encode("utf-8"))

# 同步验证器：新增 GFX 顶层结构与注册完整性断言
vp = ROOT / "scripts/_r141_verify.py"
vs = vp.read_bytes().decode("utf-8").replace("\r\n", "\n")
marker = 'check("GetSWIDiag" not in'
assert marker in vs
addition = '''# GFX 注册硬规：顶层必须 spriteTypes = {}，GUI 自定义 sprite 全部已注册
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

'''
vs = vs.replace(marker, addition + marker, 1)
vp.write_bytes(vs.replace("\n", "\r\n").encode("utf-8"))
print("GFX wrapper fixed in repo + AL_HBS; verifier updated")
