# -*- coding: utf-8 -*-
"""R141 最终根因修复：on_startup 作用域为 none，初始化必须包 every_country"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")
rel = "common/on_actions/TNW_on_startup_on_actions.txt"
p = ROOT / rel

b = p.read_bytes()
assert b.startswith(b"\xef\xbb\xbf")
s = b.decode("utf-8-sig").replace("\r\n", "\n")

old = ("\t\t\t# R141: 社会主义工人国际三栏名录初始化\n"
       "\t\t\tTNW_SWI_init_effect = yes\n")
new = ("\t\t\t# R141: 社会主义工人国际三栏名录初始化（on_startup 作用域为 none，须包 every_country）\n"
       "\t\t\tevery_country = {\n"
       "\t\t\t\tTNW_SWI_init_effect = yes\n"
       "\t\t\t}\n")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)

out = b"\xef\xbb\xbf" + s.replace("\n", "\r\n").encode("utf-8")
assert out.count(b"\xef\xbb\xbf") == 1 and out.count(b"\n") == out.count(b"\r\n")
p.write_bytes(out)
(AL / rel).parent.mkdir(parents=True, exist_ok=True)
(AL / rel).write_bytes(out)
print("OK: on_startup every_country 包裹完成, bytes =", len(out))
