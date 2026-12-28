from pathlib import Path
import xml.etree.ElementTree as ET
import re

DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
FRA = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo\common\national_focus\TNW_FRA_FocusTree.txt")

mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
verts = [c for c in cells if c.get("vertex") == "1"]
edges = [c for c in cells if c.get("edge") == "1"]

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def pos(c):
    g = c.find("mxGeometry")
    return int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100)

t = FRA.read_text(encoding="utf-8")
existing = {}
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n\t\tid = ([^\n]+)([\s\S]*?)\n\t\}", t):
    cmt, fid, body = m.groups()
    existing[cmt.strip()] = fid

vnames = {clean(c.get("value")): c for c in verts}
print("drawio vertices", len(verts), "unique names", len(vnames), "existing focus", len(existing))
print("\n=== ONLY IN DRAWIO (new) ===")
new = []
for name, c in vnames.items():
    if name not in existing:
        new.append((pos(c)[1], pos(c)[0], name, c.get("id")))
for y, x, name, cid in sorted(new):
    print(f"  gx={x:3d} gy={y:3d} | {name} | {cid}")
print("count", len(new))
print("\n=== ONLY IN EXISTING FOCUS ===")
for name, fid in existing.items():
    if name not in vnames:
        print(" ", name, "::", fid)
