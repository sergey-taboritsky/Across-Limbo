from pathlib import Path
import xml.etree.ElementTree as ET
import re

DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
FRA = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo\common\national_focus\TNW_FRA_FocusTree.txt")

mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
verts = [c for c in cells if c.get("vertex") == "1"]
edges = [c for c in cells if c.get("edge") == "1"]

def pos(c):
    g = c.find("mxGeometry")
    x = float(g.get("x", 0)) if g is not None else 0.0
    y = float(g.get("y", 0)) if g is not None else 0.0
    return x, y

def clean(v):
    v = (v or "").replace("<br>", " / ").replace("\n", " ")
    v = re.sub(r"<[^>]+>", "", v)
    return v.strip()

print("=== VERTEX COUNTS ===", len(verts), "edges", len(edges))
xs = [pos(c)[0] for c in verts]
ys = [pos(c)[1] for c in verts]
print("x", min(xs), max(xs), "y", min(ys), max(ys))
for i, c in enumerate(sorted(verts, key=lambda c: (pos(c)[1], pos(c)[0]))):
    x, y = pos(c)
    print(f"V{i:3d} gx={x/120:7.2f} gy={y/100:7.2f} x={x:7.1f} y={y:7.1f} id={c.get('id')} | {clean(c.get('value'))[:120]}")

print("\n=== EDGE LABELS / STYLES ===")
for c in edges:
    v = clean(c.get("value"))
    st = c.get("style", "")
    if v or ("dashed" in st) or ("exitX" not in st):
        print("E", c.get("id"), "src", c.get("source"), "tgt", c.get("target"), "val", v[:80], "style", st[:120])

print("\n=== EXISTING FRA FOCUS ===")
t = FRA.read_text(encoding="utf-8")
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n\t\tid = ([^\n]+)([\s\S]*?)\n\t\}", t):
    cmt, fid, body = m.groups()
    xm = re.search(r"x = ([-\d]+)", body)
    ym = re.search(r"y = ([-\d]+)", body)
    print(f"F {fid:55s} x={xm.group(1) if xm else '?':>4s} y={ym.group(1) if ym else '?':>4s} | {cmt}")
