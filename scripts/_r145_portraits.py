# -*- coding: utf-8 -*-
"""R145：安装 3 张新头像 + 卡布拉尔/斯莫尔/莱昂·姆巴三向头像轮换。
按 SKILL §9：PNG 文件名 = 角色 key，GFX sprite 名 = GFX_portrait_large_<key>，
角色 portraits 块引用同名 sprite；三处完全一致；common/** 与 picture_gfx/*.gfx 无 BOM + CRLF；
仓库与 AL_HBS 双写字节一致。
"""
from pathlib import Path

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
DL = Path("C:/Users/edwar/Downloads")
QQ = Path("C:/Users/edwar/Documents/Tencent Files/3925428364/nt_qq/nt_data/Pic/2026-12/Ori")

SRC_NEW = {
    "CZE_edvard_benesh": DL / "Edward Benes.png",
    "NGR_Hamani_Diori": DL / "Hamani Diori.png",
    "ZNB_Khalifa_bin_Harub": DL / "Khalifa Bin Harub.png",
}
SRC_CABRAL_NEW = QQ / "099221cf7354373f71f8e12b2b18c816.png"

GFX = "interface/picture_gfx/TNW_characters_portraits.gfx"
CHARS = {
    "CZE_edvard_benesh": "common/characters/TNW_CZE_characters.txt",
    "NGR_Hamani_Diori": "common/characters/TNW_NGR_characters.txt",
    "ZNB_Khalifa_bin_Harub": "common/characters/TNW_ZNB_characters.txt",
}

# 1. 读取轮换前原始字节
old_cabral = (ROOT / "gfx/characters/GNB_Amilcar_Cabral.png").read_bytes()
old_small = (ROOT / "gfx/characters/GAM_EF_Small.png").read_bytes()
assert old_cabral != old_small, "Cabral and Small portraits already identical"

# 2. 落图（轮换 + 三张新图），双写
pngs = {
    "GAM_EF_Small": old_cabral,        # 卡布拉尔旧头像 -> EF斯莫尔
    "GAB_Leon_Mba": old_small,         # 斯莫尔旧头像 -> 莱昂·姆巴
    "GNB_Amilcar_Cabral": SRC_CABRAL_NEW.read_bytes(),  # 用户提供新图 -> 卡布拉尔
}
for key, src in SRC_NEW.items():
    pngs[key] = src.read_bytes()

for key, data in pngs.items():
    assert data[:8] == b"\x89PNG\r\n\x1a\n", key
    for base in (ROOT, AL):
        (base / "gfx/characters" / f"{key}.png").write_bytes(data)
print("PNG installed:", ", ".join(pngs))

# 3. GFX 注册（4 个新增：3 张新头像 + 莱昂·姆巴此前缺注册）
NEW_SPRITES = [
    ("捷克斯洛伐克", "爱德华·贝奈斯", "CZE_edvard_benesh"),
    ("尼日尔", "哈马尼·迪奥里", "NGR_Hamani_Diori"),
    ("桑给巴尔", "哈里法·本·哈鲁卜", "ZNB_Khalifa_bin_Harub"),
    ("加蓬", "莱昂·姆巴", "GAB_Leon_Mba"),
]
block = "\r\n".join(
    f"\t#{country}\r\n\t#{person}\r\n\tspriteType = {{\r\n"
    f'\t\tname = "GFX_portrait_large_{key}"\r\n'
    f'\t\ttexturefile = "gfx/characters/{key}.png"\r\n\t}}'
    for country, person, key in NEW_SPRITES
)
for base in (ROOT, AL):
    p = base / GFX
    txt = p.read_bytes().decode("utf-8")
    assert txt.startswith("spriteTypes = {")
    assert txt.rstrip().endswith("}")
    for _, _, key in NEW_SPRITES:
        assert f'name = "GFX_portrait_large_{key}"' not in txt, f"duplicate sprite {key}"
    idx = txt.rindex("}")
    txt = txt[:idx] + "\r\n" + block + "\r\n" + txt[idx:]
    p.write_bytes(txt.encode("utf-8"))

# 4. 三个角色补 portraits 块（GAB_Leon_Mba 已有 portraits 块，无需重复）
for key, rel in CHARS.items():
    for base in (ROOT, AL):
        p = base / rel
        txt = p.read_bytes().decode("utf-8")
        needle = f"\t\tname = {key}\r\n"
        assert needle in txt, f"{rel} missing {needle!r}"
        assert "portraits = {" not in txt, f"{rel} already has portraits"
        portrait = (
            "\t\tportraits = {\r\n"
            "\t\t\tcivilian = {\r\n"
            f"\t\t\t\tlarge = GFX_portrait_large_{key}\r\n"
            "\t\t\t}\r\n"
            "\t\t}\r\n"
        )
        txt = txt.replace(needle, needle + portrait, 1)
        p.write_bytes(txt.encode("utf-8"))

# 5. 硬校验
ALL_KEYS = list(pngs)
for base, label in ((ROOT, "repo"), (AL, "AL_HBS")):
    gfx_txt = (base / GFX).read_bytes()
    assert gfx_txt.count(b"{") == gfx_txt.count(b"}"), f"{label} gfx braces"
    for key in ALL_KEYS:
        assert (base / "gfx/characters" / f"{key}.png").read_bytes() == pngs[key], f"{label} {key} png"
        assert f'name = "GFX_portrait_large_{key}"'.encode() in gfx_txt, f"{label} {key} sprite"
        assert f'texturefile = "gfx/characters/{key}.png"'.encode() in gfx_txt, f"{label} {key} texture"
    for key, rel in CHARS.items():
        assert f"GFX_portrait_large_{key}".encode() in (base / rel).read_bytes(), f"{label} {key} portraits ref"
    for key, rel in (("GAB_Leon_Mba", "common/characters/TNW_GAB_characters.txt"),
                     ("GAM_EF_Small", "common/characters/TNW_GAM_characters.txt"),
                     ("GNB_Amilcar_Cabral", "common/characters/TNW_GNB_characters.txt")):
        assert f"GFX_portrait_large_{key}".encode() in (base / rel).read_bytes(), f"{label} {key} portraits ref"

print("R145 VERIFY: 6 PNG / 4 new GFX sprite / 3 portraits block / dual-write PASS")
