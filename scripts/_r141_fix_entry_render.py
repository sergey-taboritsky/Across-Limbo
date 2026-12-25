# -*- coding: utf-8 -*-
"""R141 诊断+修复：条目容器按已验证 welcome 链路对齐（直接方括号 defined_text + 可见浅色底板）"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUI = ROOT / "interface/gui/TNW_SWI_GUI.gui"
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

b = GUI.read_bytes()
assert not b.startswith(b"\xef\xbb\xbf")
s = b.decode("utf-8")
assert "\r\n" in s and "\n" not in s.replace("\r\n", "")

# 1. gridbox 上限与 welcome 已验证范例完全一致
assert s.count("max_slots_vertical = 13") == 3
s = s.replace("max_slots_vertical = 13", "max_slots_vertical = 114514")

# 2. 条目 text 从「本地化键间接引用」改为「直接方括号调用 defined_text」，对齐 welcome
assert s.count('text = "SWI_party_entry_name"') == 3
s = s.replace('text = "SWI_party_entry_name"', 'text = "[GetSWIPartyName]"')

# 3. 三个条目容器各加浅色底板，排除「黑字黑底」与「条目未生成」的混淆
old = '\t\tsize = { width = 150 height = 28 }\r\n\t\tclipping = yes\r\n\r\n\t\tinstantTextboxType = {'
new = ('\t\tsize = { width = 150 height = 28 }\r\n\t\tclipping = yes\r\n\r\n'
       '\t\tbackground = {\r\n\t\t\tname = "Background"\r\n'
       '\t\t\tquadTextureSprite = "GFX_tiled_paper_bg2"\r\n\t\t}\r\n\r\n'
       '\t\tinstantTextboxType = {')
assert s.count(old) == 3, s.count(old)
s = s.replace(old, new)

out = s.encode("utf-8")
assert not out.startswith(b"\xef\xbb\xbf")
assert out.count(b"\n") == out.count(b"\r\n")
GUI.write_bytes(out)
(AL / "interface/gui/TNW_SWI_GUI.gui").parent.mkdir(parents=True, exist_ok=True)
(AL / "interface/gui/TNW_SWI_GUI.gui").write_bytes(out)
print("OK: GUI 双写完成, bytes =", len(out))
