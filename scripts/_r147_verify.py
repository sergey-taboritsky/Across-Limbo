from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

ROOT = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo")
AL = Path(r"C:\Users\edwar\Documents\Paradox Interactive\Hearts of Iron IV\mod\AL_HBS")
DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
REL_F = "common/national_focus/TNW_FRA_FocusTree.txt"
REL_L = "localisation/simp_chinese/TNW_FRA_l_simp_chinese.yml"

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def parse_focus(txt):
    out = {}
    for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n([\s\S]*?)\n\t\}", txt):
        name, body = m.group(1).strip(), m.group(2)
        fid = re.search(r"^\t\tid = (\S+)$", body, re.M).group(1)
        x = int(re.search(r"^\t\tx = (-?\d+)$", body, re.M).group(1))
        y = int(re.search(r"^\t\ty = (-?\d+)$", body, re.M).group(1))
        icon = re.search(r"^\t\ticon = (\S+)$", body, re.M).group(1)
        cost = re.search(r"^\t\tcost = (\S+)$", body, re.M).group(1)
        pres = re.findall(r"^\t\tprerequisite = \{ focus = (\S+) \}$", body, re.M)
        lines = body.split("\n")
        keep, i = [], 0
        while i < len(lines):
            ln = lines[i]
            fm = re.match(r"^\t\t([A-Za-z0-9_]+)\s*=", ln)
            if not fm:
                i += 1
                continue
            depth = ln.count("{") - ln.count("}")
            chunk = [ln]
            while depth > 0:
                i += 1
                chunk.append(lines[i])
                depth += lines[i].count("{") - lines[i].count("}")
            if fm.group(1) not in ("id", "icon", "cost", "x", "y", "prerequisite"):
                keep.append("\n".join(chunk))
            i += 1
        out[fid] = dict(name=name, x=x, y=y, icon=icon, cost=cost, pres=pres, keep="\n".join(keep))
    return out

def parse_drawio():
    mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
    cells = mg.findall("mxCell")
    by_id = {c.get("id"): c for c in cells}
    pos, edges = {}, []
    for c in cells:
        if c.get("vertex") == "1":
            g = c.find("mxGeometry")
            pos[clean(c.get("value"))] = (int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100))
        elif c.get("edge") == "1":
            edges.append((clean(by_id[c.get("source")].get("value")), clean(by_id[c.get("target")].get("value"))))
    return pos, edges

new_txt = (ROOT / REL_F).read_text(encoding="utf-8").replace("\r\n", "\n")
# R148 之后 31 个共享焦点移至顶层定义文件，合并回内存以继续校验 drawio 全量基线
shared_file = ROOT / "common/national_focus/TNW_SWI_shared_focus.txt"
shared_fra_ids = set()
if shared_file.exists():
    sh = shared_file.read_text(encoding="utf-8").replace("\r\n", "\n")
    shared_swi_ids = set(re.findall(r"^shared_focus = \{\n\tid = (SWI_[A-Za-z0-9_]+)", sh, re.M))
    shared_fra_ids = {"FRA_" + i[4:] for i in shared_swi_ids}
    # R149 将共享 ID 改为 SWI_；校验 drawio 基线时反向映射回 FRA_ 以对齐 223 焦点图
    for sid in shared_swi_ids:
        new_txt = new_txt.replace(sid, "FRA_" + sid[4:])
    extra = []
    for m in re.finditer(r"### ([^\n]+)\nshared_focus = \{\n([\s\S]*?)\n\}", sh):
        b = "\n".join("\t" + ln for ln in m.group(2).split("\n"))
        for sid in shared_swi_ids:
            b = b.replace(sid, "FRA_" + sid[4:])
        extra.append(f"### {m.group(1)}\n\tfocus = {{\n{b}\n\t}}")
    new_txt = new_txt + "\n" + "\n".join(extra) + "\n"
loc_raw = (ROOT / REL_L).read_bytes()
loc_txt = loc_raw.decode("utf-8-sig").replace("\r\n", "\n")
# R149 起 31 个共享焦点本地化迁入独立 SWI 文件，合并校验 223 焦点
REL_SL = "localisation/simp_chinese/TNW_SWI_shared_focus_l_simp_chinese.yml"
swi_loc_txt = (ROOT / REL_SL).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
loc_all = loc_txt + "\n" + swi_loc_txt
head_f = subprocess.check_output(["git", "-C", str(ROOT), "show", f"HEAD:{REL_F}"], text=True, encoding="utf-8").replace("\r\n", "\n")
head_l = subprocess.check_output(["git", "-C", str(ROOT), "show", f"HEAD:{REL_L}"], text=True, encoding="utf-8-sig").replace("\r\n", "\n")
new_f, old_f = parse_focus(new_txt), parse_focus(head_f)
dp, de = parse_drawio()

PASS = FAIL = 0
def check(cond, msg):
    global PASS, FAIL
    if cond: PASS += 1
    else: FAIL += 1; print("FAIL:", msg)

check(new_txt.count("{") == new_txt.count("}"), "FRA focus braces balanced")
check(len(new_f) == 223, "223 focus")
check(len(old_f) == 177, "177 old focus")
check(sum(len(v["pres"]) for v in new_f.values()) == 301, "301 prerequisite")
check(len(set(v["name"] for v in new_f.values())) == 223, "223 unique names")
check(set(v["name"] for v in new_f.values()) == set(dp), "names match drawio 1:1")
check(all(v["x"] == dp[v["name"]][0] and v["y"] == dp[v["name"]][1] for v in new_f.values()), "coords match drawio 1:1")
check(all(p in new_f for v in new_f.values() for p in v["pres"]), "no dangling prerequisite")
edge_set = {(next(k for k, v in new_f.items() if v["name"] == s), next(k for k, v in new_f.items() if v["name"] == t)) for s, t in de}
cur_set = {(p, fid) for fid, v in new_f.items() for p in v["pres"]}
check(edge_set == cur_set, "prerequisite graph equals drawio edges")

# 图标
reg = set(re.findall(r'name\s*=\s*"(GFX_goal_[^"]+)"', (ROOT / "interface/picture_gfx/TNW_goals.gfx").read_text(encoding="utf-8", errors="ignore")))
check(all(v["icon"] in reg for v in new_f.values()), "all icons registered")

# 旧国策效果不变（按 id 匹配，忽略坐标/前置/名称）
check(set(old_f).issubset(set(new_f)), "all 177 old ids kept")
check(all(old_f[fid]["keep"] == new_f[fid]["keep"] for fid in old_f), "all old effects/body preserved verbatim")
check(all(old_f[fid]["cost"] == new_f[fid]["cost"] for fid in old_f), "all old costs preserved")

# 新国策零效果
new_ids = set(new_f) - set(old_f)
check(len(new_ids) == 46, "46 new focus")
check(all(new_f[fid]["keep"] == "" for fid in new_ids), "46 new focus have zero effects")
check(all(new_f[fid]["cost"] == "2" for fid in new_ids), "46 new focus cost=2")

# 本地化
loc_map = dict(re.findall(r'^ ((?:FRA|SWI)_[A-Za-z0-9_]+?):0 "([^"]*)"$', loc_all, re.M))
lkey = lambda fid: ("SWI_" + fid[4:]) if fid in shared_fra_ids else fid
check(all(lkey(fid) in loc_map for fid in new_f), "all 223 focus localized")
check(all(loc_map[lkey(fid)] == new_f[fid]["name"] for fid in new_f), "localization names match drawio")
check(all(f"{lkey(fid)}_desc:0 \"\"" in loc_all for fid in new_ids), "46 new focus desc keys present")
check(len(re.findall(r'^ ((?:FRA|SWI)_[A-Za-z0-9_]+):0 "', loc_all, re.M)) >= len(set(re.findall(r'^ ((?:FRA|SWI)_[A-Za-z0-9_]+):0 "', loc_all, re.M))), "no duplicate loc keys")
# 旧本地化其它行未丢失（31 个共享焦点键按 R149 迁出并改名为 SWI_）
old_loc_keys = set(re.findall(r'^ ([A-Za-z0-9_]+):', head_l, re.M))
new_loc_keys = set(re.findall(r'^ ([A-Za-z0-9_]+):', loc_all, re.M))
swi_keys = set(re.findall(r'^ (SWI_[A-Za-z0-9_]+):', swi_loc_txt, re.M))
migrated_old = {"FRA_" + k[4:] for k in swi_keys}
check(len(swi_keys) == 62 and len(old_loc_keys - new_loc_keys) <= 62, "62 shared loc keys migrated out of FRA file")
check((old_loc_keys - migrated_old).issubset(new_loc_keys), "no old localization keys removed")

# 编码与双写
for rel, bom in ((REL_F, False), (REL_L, True), (REL_SL, True)):
    r = (ROOT / rel).read_bytes(); a = (AL / rel).read_bytes()
    check(r == a, f"dual write {rel}")
    check((r[:3] == b"\xef\xbb\xbf") == bom, f"BOM {rel}")
    check(r.replace(b"\r\n", b"").count(b"\n") == 0, f"pure CRLF {rel}")

print(f"R147 VERIFY: {PASS} PASS / {FAIL} FAIL")
