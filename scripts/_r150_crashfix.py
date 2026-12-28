# -*- coding: utf-8 -*-
"""R150: 修复开局崩溃的两处解析错误（scripted_localisation 括号不配平 + 新本地化缺语言头）。"""
from pathlib import Path

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")

SL = "common/scripted_localisation/TNW_SWI_scripted_localisation.txt"
LOC = "localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml"


def write_common(rel, txt):
    b = txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    assert not b.startswith(b"\xef\xbb\xbf")
    for base in (ROOT, AL):
        (base / rel).write_bytes(b)


def write_loc(rel, txt):
    b = b"\xef\xbb\xbf" + txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    for base in (ROOT, AL):
        (base / rel).write_bytes(b)


# 1) scripted_localisation 末尾兜底块缺 text/trigger 外壳，导致多一个 }
sl = (ROOT / SL).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
tail_bad = '\t\tlocalization_key = ""\n\t}\n}\n'
tail_ok = (
    '\ttext = {\n'
    '\t\ttrigger = {\n'
    '\t\t\talways = yes\n'
    '\t\t}\n'
    '\t\tlocalization_key = ""\n'
    '\t}\n'
    '}\n'
)
if sl.endswith(tail_bad):
    sl = sl[:-len(tail_bad)] + tail_ok
    write_common(SL, sl)
assert sl.count("{") == sl.count("}"), f"SL braces {sl.count('{')}/{sl.count('}')}"
assert sl.endswith(tail_ok)

# 2) 新建共享本地化文件缺 l_simp_chinese: 语言根键
loc = (ROOT / LOC).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
if not loc.startswith("l_simp_chinese:"):
    loc = "l_simp_chinese:\n" + loc
    write_loc(LOC, loc)
assert loc.startswith("l_simp_chinese:")

# 3) 全量复核：本轮所有改动文件双写 + 编码 + 花括号
for rel in (SL, LOC):
    r, a = (ROOT / rel).read_bytes(), (AL / rel).read_bytes()
    assert r == a, f"dual mismatch {rel}"
    assert r.replace(b"\r\n", b"").count(b"\n") == 0, f"CRLF {rel}"
    want_bom = rel.startswith("localisation/")
    assert (r[:3] == b"\xef\xbb\xbf") == want_bom, f"BOM {rel}"
    if want_bom:
        assert r.startswith(b"\xef\xbb\xbf" + b"l_simp_chinese:"), f"root key {rel}"

print(f"OK: {SL} braces {sl.count('{')}/{sl.count('}')}; {LOC} root key restored; dual-write verified")
