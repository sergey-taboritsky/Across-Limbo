from pathlib import Path
import xml.etree.ElementTree as ET
import re

DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
by_id = {c.get("id"): c for c in cells}

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def pos(c):
    g = c.find("mxGeometry")
    return int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100)

for c in cells:
    if c.get("edge") != "1":
        continue
    s = by_id.get(c.get("source"))
    t = by_id.get(c.get("target"))
    if s is None or t is None:
        print("BROKEN", c.get("id"), c.get("source"), c.get("target"))
        continue
    sx, sy = pos(s)
    tx, ty = pos(t)
    print(f"({sx:3d},{sy:2d}) {clean(s.get('value'))[:24]:24s} -> ({tx:3d},{ty:2d}) {clean(t.get('value'))[:24]:24s}")
