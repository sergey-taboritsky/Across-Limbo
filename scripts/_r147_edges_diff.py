from pathlib import Path
import xml.etree.ElementTree as ET
import re

DRAWIO = Path(r"C:\Users\edwar\Downloads\AL法国.drawio")
FRA = Path(r"C:\Users\edwar\Documents\GitHub\Across-Limbo\common\national_focus\TNW_FRA_FocusTree.txt")

mg = ET.parse(DRAWIO).getroot().find("diagram/mxGraphModel/root")
cells = mg.findall("mxCell")
by_id = {c.get("id"): c for c in cells}

def clean(v):
    v = (v or "").replace("<br>", "").replace("\n", " ")
    return re.sub(r"<[^>]+>", "", v).strip()

def pos(c):
    g = c.find("mxGeometry")
    return int(float(g.get("x", 0)) / 120), int(float(g.get("y", 0)) / 100)

draw_edges = set()
for c in cells:
    if c.get("edge") == "1":
        s, t = by_id[c.get("source")], by_id[c.get("target")]
        draw_edges.add((clean(s.get("value")), clean(t.get("value"))))

t = FRA.read_text(encoding="utf-8")
foc = {}
for m in re.finditer(r"### ([^\n]+)\n\tfocus = \{\n\t\tid = ([^\n]+)([\s\S]*?)\n\t\}", t):
    cmt, fid, body = m.groups()
    pres = re.findall(r"prerequisite = \{ focus = ([^ }]+) \}", body)
    foc[cmt.strip()] = (fid, pres)

cur_edges = set()
for name, (fid, pres) in foc.items():
    for p in pres:
        pname = next((n for n, (i, _) in foc.items() if i == p), "??" + p)
        cur_edges.add((pname, name))

print("drawio edges", len(draw_edges), "existing edges", len(cur_edges))
print("\n=== NEW EDGES (in drawio, not existing) ===")
for s, d in sorted(draw_edges - cur_edges, key=lambda e: (pos(by_id[next(k for k,v in by_id.items() if clean(v.get('value'))==e[0])])[1], e[0])):
    print(f"  {s} -> {d}")
print("count", len(draw_edges - cur_edges))
print("\n=== REMOVED EDGES (existing, not drawio) ===")
for s, d in sorted(cur_edges - draw_edges):
    print(f"  {s} -> {d}")
print("count", len(cur_edges - draw_edges))
