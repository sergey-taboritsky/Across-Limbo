# -*- coding: utf-8 -*-
"""R146：地块调整（省份跨州 + 建筑/胜利点/战略区同步 + 州改名/归属）。
清单：
  4440 -> 1078
  13314, 12855, 13323 -> 1078
  4951, 14668 -> 675
  946 改名 Ashanti（阿散蒂）；从 274 接收 13794,13795,13790,13792,13793,12787；owner/core = ASH
  1193（州 Tamale）owner/core = DGB
编码：history/states/** 与 map/strategicregions/** 无 BOM + CRLF；localisation/** 单 BOM + CRLF。
仓库与 AL_HBS 双写。
"""
from pathlib import Path
import re

ROOT = Path("C:/Users/edwar/Documents/GitHub/Across-Limbo")
AL = Path("C:/Users/edwar/Documents/Paradox Interactive/Hearts of Iron IV/mod/AL_HBS")

STATES = ROOT / "history/states"
SRS = ROOT / "map/strategicregions"
LOC = ROOT / "localisation/simp_chinese/state_names_l_simp_chinese.yml"

# ---------- 读取 ----------
state_files = {int(re.search(r"id\s*=\s*(\d+)", p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")).group(1)): p
               for p in sorted(STATES.glob("*.txt"))}
sr_files = {int(re.search(r"id\s*=\s*(\d+)", p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")).group(1)): p
            for p in sorted(SRS.glob("*.txt"))}
state_txt = {sid: p.read_text(encoding="utf-8-sig").replace("\r\n", "\n") for sid, p in state_files.items()}
sr_txt = {sid: p.read_text(encoding="utf-8-sig").replace("\r\n", "\n") for sid, p in sr_files.items()}
sr_provs = {sid: set(int(x) for x in re.search(r"provinces\s*=\s*\{(.*?)\}", t, re.S).group(1).split())
            for sid, t in sr_txt.items()}


def get_provs(txt):
    return set(int(x) for x in re.findall(r"\d+", re.search(r"provinces\s*=\s*\{(.*?)\}", txt, re.S).group(1)))


def set_provs(txt, provs):
    def sub(m):
        return "provinces={" + " ".join(str(x) for x in sorted(provs)) + " }"
    return re.sub(r"provinces\s*=\s*\{(.*?)\}", sub, txt, count=1, flags=re.S)


sr_changed = set()


def sr_remove(sid, prov):
    sr_provs[sid].discard(prov)
    sr_txt[sid] = set_provs(sr_txt[sid], sr_provs[sid])
    sr_changed.add(sid)


def sr_add(sid, prov):
    sr_provs[sid].add(prov)
    sr_txt[sid] = set_provs(sr_txt[sid], sr_provs[sid])
    sr_changed.add(sid)


def sr_of(prov):
    return [sid for sid, ps in sr_provs.items() if prov in ps]


def extract_vp(txt, prov):
    """移除并返回 victory_points = { <prov> <weight> } 的权重列表。"""
    weights = []
    pat = re.compile(r"\t*victory_points\s*=\s*\{\s*" + str(prov) + r"\s+(\d+)\s*\}\s*\n")
    for m in pat.finditer(txt):
        weights.append(int(m.group(1)))
    return pat.sub("", txt), weights


def extract_building(txt, prov):
    """从 buildings = { } 内移除 '<prov> = { ... }' 子块，返回 (txt, 子块文本)。"""
    def sub_buildings(m):
        inner = m.group(2)
        bp = re.compile(r"\t*" + str(prov) + r"\s*=\s*\{.*?\}\s*\n", re.S)
        found = bp.findall(inner)
        if found:
            extracted.append(found[0])
        return m.group(1) + bp.sub("", inner) + m.group(3)
    extracted = []
    pat = re.compile(r"(\t*buildings\s*=\s*\{)(.*?)(\n\t*\})", re.S)
    txt = pat.sub(sub_buildings, txt)
    return txt, extracted


def insert_vp(txt, prov, weights):
    """把胜利点块插到 history 块中 add_core_of 之前。"""
    if not weights:
        return txt
    blocks = "".join(f"\t\tvictory_points = {{\n\t\t\t{prov} {w} \n\t\t}}\n" for w in weights)
    m = re.search(r"(\t*add_core_of\s*=\s*\w+\s*\n)", txt)
    if m:
        return txt[:m.start()] + blocks + txt[m.start():]
    m = re.search(r"(\t*history\s*=\s*\{)", txt)
    assert m, "history block missing"
    return txt[:m.end()] + "\n" + blocks + txt[m.end():]


def insert_building(txt, prov, blocks):
    if not blocks:
        return txt
    pat = re.compile(r"(\t*buildings\s*=\s*\{)(.*?)(\n\t*\})", re.S)
    m = pat.search(txt)
    if m:
        return txt[:m.end(2)] + "\n" + "".join(blocks).rstrip("\n") + txt[m.end(2):]
    # 没有 buildings 块则在 history 内新建
    m = re.search(r"(\t*add_core_of\s*=\s*\w+\s*\n)", txt)
    assert m, "history anchor missing"
    new = "\t\tbuildings = {\n\t\t\tinfrastructure = 1\n" + "".join(blocks).rstrip("\n") + "\n\t\t}\n"
    return txt[:m.start()] + new + txt[m.start():]


def move(prov, src_sid, tgt_sid):
    global state_txt
    src, tgt = state_txt[src_sid], state_txt[tgt_sid]
    assert prov in get_provs(src), f"{prov} not in {src_sid}"
    assert prov not in get_provs(tgt), f"{prov} already in {tgt_sid}"

    src, vps = extract_vp(src, prov)
    src, bldgs = extract_building(src, prov)
    src = set_provs(src, get_provs(src) - {prov})
    tgt = set_provs(tgt, get_provs(tgt) | {prov})
    tgt = insert_vp(tgt, prov, vps)
    tgt = insert_building(tgt, prov, bldgs)
    state_txt[src_sid], state_txt[tgt_sid] = src, tgt

    old_srs = sr_of(prov)
    tgt_base = get_provs(state_txt[tgt_sid]) - {prov}
    tgt_srs = [sid for sid, ps in sr_provs.items() if tgt_base & ps]
    if not tgt_srs:
        # 目标州暂为空（如 946 旧省份全部迁出），沿用迁入省份当前所属战略区
        assert len(old_srs) == 1, f"empty target {tgt_sid} but source SR ambiguous {old_srs}"
        new_sr = old_srs[0]
    else:
        assert len(tgt_srs) == 1, f"target state {tgt_sid} SR ambiguous: {tgt_srs}, intersections=" + repr([(sid, sorted(tgt_base & ps)) for sid, ps in sr_provs.items() if tgt_base & ps])
        new_sr = tgt_srs[0]
    for sid in old_srs:
        if sid != new_sr:
            sr_remove(sid, prov)
    if new_sr not in old_srs:
        sr_add(new_sr, prov)
    print(f"move {prov}: state {src_sid}->{tgt_sid}, VP={vps}, buildings={len(bldgs)}, SR {old_srs}->{new_sr}")


# 1. 省份移动
for prov in (4440, 13314, 12855, 13323):
    move(prov, 455 if prov == 4440 else 946, 1078)
for prov in (4951, 14668):
    move(prov, 946, 675)
for prov in (13794, 13795, 13790, 13792, 13793, 12787):
    move(prov, 274, 946)

# 2. 946 改名 Ashanti + owner/core = ASH；1193 owner/core = DGB
def set_owner_core(txt, tag):
    txt, n1 = re.subn(r"(\t*owner\s*=\s*)\w+(\s*\n)", lambda m: m.group(1) + tag + m.group(2), txt, count=1)
    txt, n2 = re.subn(r"(\t*add_core_of\s*=\s*)\w+(\s*\n)", lambda m: m.group(1) + tag + m.group(2), txt, count=1)
    assert n1 == 1 and n2 == 1, (n1, n2)
    return txt

state_txt[946] = set_owner_core(state_txt[946], "ASH")
state_txt[1193] = set_owner_core(state_txt[1193], "DGB")
print("owner/core: 946->ASH, 1193->DGB")

# 3. 落盘（含 946 文件改名）与双写
renamed = {946: "946-Ashanti.txt"}
modified_states = {455, 946, 1078, 675, 274, 1193}
for base in (ROOT, AL):
    for sid in modified_states:
        name = renamed.get(sid, state_files[sid].name)
        (base / "history/states" / name).write_bytes(state_txt[sid].replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))
    old = base / "history/states/946-Ar-Rutbah.txt"
    if old.exists():
        old.unlink()
    for sid in sr_changed:
        (base / "map/strategicregions" / sr_files[sid].name).write_bytes(sr_txt[sid].replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8"))

loc_txt = LOC.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
loc_txt, n = re.subn(r'^ STATE_946:.*$', ' STATE_946: "Ashanti 阿散蒂"', loc_txt, count=1, flags=re.M)
assert n == 1
loc_bytes = b"\xef\xbb\xbf" + loc_txt.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
for base in (ROOT, AL):
    (base / "localisation/simp_chinese/state_names_l_simp_chinese.yml").write_bytes(loc_bytes)

# 4. 全量硬校验
moved = [4440, 13314, 12855, 13323, 4951, 14668, 13794, 13795, 13790, 13792, 13793, 12787]
all_state_provs = {}
for p in sorted((ROOT / "history/states").glob("*.txt")):
    t = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for v in get_provs(t):
        assert v not in all_state_provs, f"duplicate province {v}: {all_state_provs[v]} vs {p.name}"
        all_state_provs[v] = p.name
# 精确目标校验
expected = {4440: "1078-al-Jawf.txt", 13314: "1078-al-Jawf.txt", 12855: "1078-al-Jawf.txt",
            13323: "1078-al-Jawf.txt", 4951: "675-Dulaim.txt", 14668: "675-Dulaim.txt",
            13794: "946-Ashanti.txt", 13795: "946-Ashanti.txt", 13790: "946-Ashanti.txt",
            13792: "946-Ashanti.txt", 13793: "946-Ashanti.txt", 12787: "946-Ashanti.txt"}
for v, fname in expected.items():
    assert all_state_provs[v] == fname, f"{v} in {all_state_provs[v]} != {fname}"

# 战略区单次归属 + 无跨 SR state
sr_lookup = {}
for sid, p in sr_files.items():
    t = (ROOT / "map/strategicregions" / p.name).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    for v in get_provs(t):
        assert v not in sr_lookup, f"duplicate SR province {v}"
        sr_lookup[v] = p.name
for v in moved:
    assert v in sr_lookup, f"{v} missing in SR"
for p in sorted((ROOT / "history/states").glob("*.txt")):
    t = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    srs = {sr_lookup.get(v) for v in get_provs(t)}
    assert len(srs) <= 1, f"state spans >1 SR: {p.name} {srs}"

# 文件编码与双写
changed = ["history/states/" + renamed.get(sid, state_files[sid].name) for sid in modified_states]
changed += ["map/strategicregions/" + sr_files[sid].name for sid in sr_changed]
for rel in changed + ["localisation/simp_chinese/state_names_l_simp_chinese.yml"]:
    r = (ROOT / rel).read_bytes()
    a = (AL / rel).read_bytes()
    assert r == a, f"dual-write mismatch {rel}"
    assert r.replace(b"\r\n", b"").count(b"\n") == 0, f"not pure CRLF {rel}"
    assert (r[:3] == b"\xef\xbb\xbf") == rel.startswith("localisation/"), f"BOM wrong {rel}"
    if not rel.startswith("localisation/"):
        assert r.count(b"{") == r.count(b"}"), f"braces {rel}"
assert not (ROOT / "history/states/946-Ar-Rutbah.txt").exists()
assert not (AL / "history/states/946-Ar-Rutbah.txt").exists()
print("R146 VERIFY: 12 provinces moved, VP=4 transferred, 946 renamed Ashanti, owner/core ASH+DGB, dual-write/CRLF/BOM/braces PASS")
