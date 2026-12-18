"""Study 066 demo: weigh a Blender scene before it gets too heavy for the GTX 1650.

In the video a learner modelled every brick and shingle (20-30 million vertices), the PC crawled, and he had to
restart halfway; the other learner used a brick shader and finished. This script reports, per object, the evaluated
triangle count (modifiers applied), whether the mesh data is shared (instanced) or a unique copy, and image memory,
and flags what to turn into instances, a shader, or a lower subdivision level.

  blender -b C:\\Users\\dharm\\MahabharatBuild\\world\\hermitage\\hermitage_set.blend -P scene_budget.py -- ^
      --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\066_scene_weight_budget\\hermitage_budget.md

Options: --total 3000000 (scene triangle budget), --object 400000 (per-object budget), --camera CAM_S07
(only count objects inside that camera's view, rough bounding-box test). Read-only: never saves the .blend.
"""
import argparse
import pathlib
import sys
from collections import Counter

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--total", type=int, default=3_000_000)
ap.add_argument("--object", type=int, default=400_000)
ap.add_argument("--camera", default="")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()
cam = bpy.data.objects.get(a.camera) if a.camera else None


def in_view(ob):
    if cam is None:
        return True
    for c in ob.bound_box:
        p = world_to_camera_view(scene, cam, ob.matrix_world @ Vector(c))
        if 0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0:
            return True
    return False


users = Counter(ob.data.name for ob in scene.objects if ob.type == "MESH")
rows, total = [], 0
for ob in scene.objects:
    if ob.type != "MESH" or ob.hide_render or not in_view(ob):
        continue
    ev = ob.evaluated_get(deps)
    me = ev.to_mesh()
    tris = sum(len(p.vertices) - 2 for p in me.polygons)
    ev.to_mesh_clear()
    subs = [m for m in ob.modifiers if m.type == "SUBSURF"]
    arrays = [m for m in ob.modifiers if m.type == "ARRAY"]
    total += tris
    hint = []
    if tris > a.object:
        if subs:
            hint.append(f"lower subdiv render level ({subs[0].render_levels})")
        if arrays:
            hint.append("array of real geometry: try a shader or geometry-nodes instances")
        if not subs and not arrays:
            hint.append("decimate a copy or bake detail to a normal map")
    if users[ob.data.name] == 1 and ob.data.name.rstrip(".0123456789") in {
            o.data.name.rstrip(".0123456789") for o in scene.objects if o.type == "MESH" and o is not ob}:
        hint.append("looks like a copied mesh: link duplicate (Alt+D) to share data")
    rows.append((tris, ob.name, users[ob.data.name], "; ".join(hint)))

rows.sort(reverse=True)
img_mb = sum(i.size[0] * i.size[1] * 4 for i in bpy.data.images if i.size[0]) / 1024 ** 2

lines = [f"# Scene weight: {pathlib.Path(bpy.data.filepath).name}" + (f" (in view of {a.camera})" if cam else ""), "",
         f"Triangles: {total:,} (budget {a.total:,}) {'OVER' if total > a.total else 'ok'}",
         f"Image memory if all loaded as 8-bit RGBA: {img_mb:.0f} MB (the GTX 1650 has 4 GB for everything)", "",
         "| Triangles | Object | Mesh users | Hint |", "|---|---|---|---|"]
for tris, name, n, hint in rows[:40]:
    flag = " **over**" if tris > a.object else ""
    lines.append(f"| {tris:,}{flag} | {name} | {n} | {hint} |")
if len(rows) > 40:
    lines.append(f"| ... | {len(rows) - 40} more objects | | |")
text = "\n".join(lines) + "\n"
pathlib.Path(a.out).write_text(text, encoding="utf-8")
print(text)
