from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")
DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
RELS = [
    "common/national_focus/TNW_SWI_shared_focus.txt",
    "common/national_focus/TNW_FRA_FocusTree.txt",
    "common/national_focus/TNW_ENG_FocusTree.txt",
    "common/national_focus/TNW_USA_FocusTree.txt",
]

def norm(p):
    return p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")

def clean(v):
    return re.sub(r"<[^>]+>", "", (v or "").replace("<br>", "").strip())

sh = norm(ROOT / RELS[0])
fra = norm(ROOT / RELS[1])
eng = norm(ROOT / RELS[2])
usa = norm(ROOT / RELS[3])

# 顶层 shared_focus 定义
shared = {}
for m in re.finditer(r"### ([^\n]+)\nshared_focus = \{\n([\s\S]*?)\n\}", sh):
    b = m.group(2)
    fid = re.search(r"^\tid = (\S+)$", b, re.M).group(1)
    icon = re.search(r"^\ticon = (\S+)$", b, re.M).group(1)
    x = int(re.search(r"^\tx = (-?\d+)$", b, re.M).group(1))
    y = int(re.search(r"^\ty = (-?\d+)$", b, re.M).group(1))
    pres = re.findall(r"^\tprerequisite = \{ focus = (\S+) \}$", b, re.M)
    mex = [z for g in re.findall(r"mutually_exclusive = \{([^}]*)\}", b, re.S) for z in re.findall(r"focus = (\S+)", g)]
    shared[fid] = dict(name=m.group(1), icon=icon, x=x, y=y, pres=pres, mex=mex, body=b)

# 各国树挂载与 focus 块
def mounts(t):
    return re.findall(r"^\tshared_focus = (\S+)$", t, re.M)

def local_focus(t):
    out = {}
    for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n([\s\S]*?)\n\t\}", t):
        b = m.group(2)
        fid = re.search(r"^\t\tid = (\S+)$", b, re.M).group(1)
        x = int(re.search(r"^\t\tx = (-?\d+)$", b, re.M).group(1))
        y = int(re.search(r"^\t\ty = (-?\d+)$", b, re.M).group(1))
        pres = re.findall(r"^\t\tprerequisite = \{ focus = (\S+) \}$", b, re.M)
        out[fid] = dict(name=m.group(1), x=x, y=y, pres=pres)
    return out

f_foc = local_focus(fra)
assert len(mounts(fra)) == 31 and len(mounts(eng)) == 31 and len(mounts(usa)) == 31

# drawio 基线
mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
by = {c.get("id"): c for c in cells}
dp, de = {}, []
for c in cells:
    if c.get("vertex") == "1":
        g = c.find("mxGeometry")
        dp[clean(c.get("value"))] = (int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100))
    elif c.get("edge") == "1":
        de.append((clean(by[c.get("source")].get("value")), clean(by[c.get("target")].get("value"))))

PASS = FAIL = 0
def check(cond, msg):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print("FAIL:", msg)

check(len(shared) == 31, "31 shared_focus definitions")
check(set(mounts(fra)) == set(mounts(eng)) == set(mounts(usa)) == set(shared), "all 3 trees mount identical 31 shared ids")
check(sh.count("\nshared_focus = {") == 31, "no extra/missing top-level blocks")
check(len(set(mounts(eng))) == 31 and len(set(mounts(usa))) == 31, "no duplicate mounts in ENG/USA")
check(all(p in shared for v in shared.values() for p in v["pres"]), "shared prerequisite inside shared set")
check(all(p in shared for v in shared.values() for p in v["mex"]), "shared mutually_exclusive inside shared set")
check(all(not re.search(r"^\t(completion_reward|available|allow_branch|custom_effect_tooltip|bypass|ai_will_do)\s*=", v["body"], re.M) for v in shared.values()), "shared focus zero effects")
reg = set(re.findall(r'name\s*=\s*"(GFX_goal_[^"]+)"', (ROOT / "interface/picture_gfx/TNW_goals.gfx").read_text(encoding="utf-8", errors="ignore")))
check(all(v["icon"] in reg for v in shared.values()), "all shared icons registered")

check(len(f_foc) == 192, "FRA 192 ordinary focus")
check(eng.count("\n\tfocus = {") == 0 and usa.count("\n\tfocus = {") == 0, "ENG/USA have no ordinary focus yet")
combined = {**{fid: dict(name=v["name"], x=v["x"], y=v["y"], pres=v["pres"]) for fid, v in f_foc.items()},
            **{fid: dict(name=v["name"], x=v["x"], y=v["y"], pres=v["pres"]) for fid, v in shared.items()}}
check(len(combined) == 223, "combined 223 focus")
check(set(v["name"] for v in combined.values()) == set(dp), "combined names match drawio")
check(all(v["x"] == dp[v["name"]][0] and v["y"] == dp[v["name"]][1] for v in combined.values()), "combined coords match drawio")
check(all(p in combined for v in combined.values() for p in v["pres"]), "no dangling prerequisite")
name2id = {v["name"]: fid for fid, v in combined.items()}
check({(name2id[s], name2id[t]) for s, t in de} == {(p, fid) for fid, v in combined.items() for p in v["pres"]}, "combined prerequisite graph equals drawio edges")

# 树头
for t, tag, rid in ((eng, "ENG", "ENG_initial"), (usa, "USA", "USA_initial")):
    check(f"id = {rid}" in t and f"tag = {tag}" in t and "\tdefault = yes" in t, f"{tag} tree header")
    check("focus_tree = {" in t and t.rstrip().endswith("}"), f"{tag} focus_tree wrapper")

check(all(fid.startswith("SWI_") for fid in shared), "all shared ids use SWI_ prefix")
check("FRA_" not in sh + eng + usa, "no FRA_ residue in shared definitions or ENG/USA trees")
check(not re.search(r"shared_focus = FRA_|prerequisite = \{ focus = FRA_internationale \}", fra), "no FRA_ shared mount/prerequisite in FRA tree")

# 本地化（R149 起独立 SWI 文件）
REL_SL = "localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml"
loc = norm(ROOT / REL_SL)
loc_map = {k: v for k, v in re.findall(r'^ (SWI_[A-Za-z0-9_]+):0 "([^"]*)"$', loc, re.M) if not k.endswith("_desc")}
check(all(fid in loc_map and loc_map[fid] == v["name"] for fid, v in shared.items()), "31 shared focus localized with drawio names")
check(len(loc_map) == 31 and loc.count("_desc:0 \"\"") == 31, "31 shared loc name + desc keys")

# 编码与双写
for rel in RELS + [REL_SL, "localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml"]:
    r = (ROOT / rel).read_bytes(); a = (AL / rel).read_bytes()
    check(r == a, f"dual write {rel}")
    bom = (rel.startswith("localisation/"))
    check((r[:3] == b"\xef\xbb\xbf") == bom, f"BOM policy {rel}")
    check(r.replace(b"\r\n", b"").count(b"\n") == 0, f"pure CRLF {rel}")
    check(r.count(b"{") == r.count(b"}"), f"braces balanced {rel}")

print(f"R148 VERIFY: {PASS} PASS / {FAIL} FAIL")
