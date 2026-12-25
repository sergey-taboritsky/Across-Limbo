# -*- coding: utf-8 -*-
"""R141 四次修正：global 整数数组 -> country scope 整数数组，完全对齐 TNW_welcome_* 已验证链路。"""
from pathlib import Path

ROOT = Path(r"C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path(r"C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

def write_both(rel, text):
    data = text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    assert b"\n" not in data.replace(b"\r\n", b"")
    for base in (ROOT, AL):
        p = base / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    print("written", rel, len(data))

# 1. scripted_effects：去 global. 前缀；promote 效果包 every_country 保持全国家同步
eff = (ROOT / "common/scripted_effects/TNW_SWI_scripted_effects.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
eff = eff.replace("global.SWI_", "SWI_")
for name, pid in (("TNW_SWI_KOR_communist_promote_effect", 8), ("TNW_SWI_JAP_socialist_promote_effect", 11)):
    old = (
        f"{name} = {{\n"
        f"\tremove_from_array = {{ SWI_opposition_array = {pid} }}\n"
        f"\tadd_to_array = {{ SWI_ruling_array = {pid} }}\n"
        "}"
    )
    new = (
        f"{name} = {{\n"
        "\tevery_country = {\n"
        f"\t\tremove_from_array = {{ SWI_opposition_array = {pid} }}\n"
        f"\t\tadd_to_array = {{ SWI_ruling_array = {pid} }}\n"
        "\t}\n"
        "}"
    )
    assert old in eff, name
    eff = eff.replace(old, new)
write_both("common/scripted_effects/TNW_SWI_scripted_effects.txt", eff)

# 2. scripted_gui：去 global. 前缀
sgui = (ROOT / "common/scripted_guis/TNW_SWI_gui.txt").read_text(encoding="utf-8").replace("\r\n", "\n")
assert sgui.count("array = global.SWI_") == 3
sgui = sgui.replace("array = global.SWI_", "array = SWI_")
write_both("common/scripted_guis/TNW_SWI_gui.txt", sgui)

# 3. 同步 _r141_apply.py 与 _r141_verify.py
for name in ("_r141_apply.py", "_r141_verify.py"):
    p = ROOT / "scripts" / name
    s = p.read_text(encoding="utf-8")
    s = s.replace("global.SWI_", "SWI_")
    p.write_text(s, encoding="utf-8")
    print("updated", name)
