"""Sinh cac file batch JSON cho SolidCraft MCP tu layout.py (he truc Z len, mm)."""
import os, json, sys
from collections import OrderedDict, defaultdict
import numpy as np
import layout
D = sys.argv[1]                       # thu muc SolidCraft duoc phep dung
STL = D.replace("\\", "/") + "/stl"
inst, prims = layout.build()
groups = OrderedDict()
for name, R, t, col in inst:
    groups.setdefault(name, []).append((R, t, col))
steps = [{"command": "new_design", "params": {}}]
colors = defaultdict(list)
for name, items in groups.items():
    steps.append({"command": "file.insert_mesh", "params": {"path": f"{STL}/{name}.stl", "name": name}})
    for k, (R, t, col) in enumerate(items, 1):
        occ = f"{name}:{k}"
        if k > 1:
            steps.append({"command": "occurrence.copy", "params": {"component": name}})
        m = [round(float(v), 5) for v in np.hstack([R, t[:, None]]).ravel()]
        steps.append({"command": "occurrence.move", "params": {"occurrence": occ, "move_grounded": True, "tolerance": 1e-4, "to_matrix": m}})
        colors[col].append((name, occ))
# mau: neu ca part cung 1 mau thi gan theo component, nguoc lai theo tung occurrence
part_cols = defaultdict(set)
for col, lst in colors.items():
    for name, occ in lst: part_cols[name].add(col)
asg = defaultdict(set)
for col, lst in colors.items():
    for name, occ in lst:
        asg[col].add(name if len(part_cols[name]) == 1 else occ)
for col, targets in asg.items():
    rgb = [int(round(c * 255)) for c in layout.COL[col]]
    steps.append({"command": "appearance.assign", "params": {"components": sorted(targets), "color": rgb}})
# chia nho de loi o dau thi biet o do
n = 500
chunks = [steps[i:i + n] for i in range(0, len(steps), n)]
for i, ch in enumerate(chunks):
    json.dump({"commands": ch}, open(os.path.join(D, f"robot_{i:02d}.json"), "w"), indent=0)
print(len(steps), "steps in", len(chunks), "files;", len(inst), "instances,", len(groups), "parts;",
      "multi-color parts:", [k for k, v in part_cols.items() if len(v) > 1])
