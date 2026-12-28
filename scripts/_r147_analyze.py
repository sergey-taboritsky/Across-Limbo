from pathlib import Path
import xml.etree.ElementTree as ET
import re

DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
FRA = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo\common\national_focus\TNW_FRA_FocusTree.txt")
GFX = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo\interface\picture_gfx\TNW_goals.gfx")

mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
by_id = {c.get("id"): c for c in cells}

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def pos(c):
    g = c.find("mxGeometry")
    return int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100)

t = FRA.read_text(encoding="utf-8")
foc = {}
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n\t\tid = ([^\n]+)([\s\S]*?)\n\t\}", t):
    cmt, fid, body = m.groups()
    xm = re.search(r"^\t\tx = ([-\d]+)", body, re.M)
    ym = re.search(r"^\t\ty = ([-\d]+)", body, re.M)
    ic = re.search(r"^\t\ticon = (\S+)", body, re.M)
    cost = re.search(r"^\t\tcost = (\S+)", body, re.M)
    pres = re.findall(r"prerequisite = \{ focus = ([^ }]+) \}", body)
    foc[cmt.strip()] = dict(id=fid, x=int(xm.group(1)), y=int(ym.group(1)),
                            icon=ic.group(1) if ic else None, cost=cost.group(1) if cost else None,
                            pres=pres, has_reward="completion_reward" in body)

draw = {}
for c in cells:
    if c.get("vertex") == "1":
        draw[clean(c.get("value"))] = dict(pos=pos(c), cid=c.get("id"))

print("=== COORD MISMATCHES ===")
mis = []
for name, d in foc.items():
    if name not in draw:
        continue
    px, py = draw[name]["pos"]
    if (d["x"], d["y"]) != (px, py):
        mis.append((name, d["id"], (d["x"], d["y"]), (px, py)))
print("mismatch", len(mis), "of", len(draw))
for name, fid, old, new in mis[:40]:
    print(" ", name, fid, old, "->", new)

print("\n=== COST / ICON STATS ===")
from collections import Counter
print("costs", Counter(d["cost"] for d in foc.values()))
print("icons unique", len(set(d["icon"] for d in foc.values())))
gfx = GFX.read_text(encoding="utf-8", errors="ignore")
reg = set(re.findall(r'name\s*=\s*"(GFX_goal_[^"]+)"', gfx))
print("registered icons", len(reg))
print("unregistered used", set(d["icon"] for d in foc.values()) - reg)
print("has_reward", sum(d["has_reward"] for d in foc.values()), "of", len(foc))
