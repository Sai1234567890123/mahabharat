"""Study 071 demo: test a hero mesh "for animation", not as a statue. Poses the Rigify FK controls through a
range-of-motion set (shoulder raise, elbow bend, knee bend, finger curl, head turn), measures how much every edge
stretches or squashes against rest, and writes the worst value per vertex into a colour attribute STRETCH
(green ok, yellow 10-20 %, red over 20 %). Prints the 10 worst vertex groups, so the repair list for step 5
("fix hands, faces and finger skin stretch") comes from numbers.

  blender -b C:\\Users\\dharm\\MahabharatBuild\\cast\\karna\\karna_rigged.blend -P stretch_map.py -- ^
      --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\071_deform_stretch_map\\out_karna --render

Control names follow studio/tools/blender/hero_rig.py (Rigify: upper_arm_fk.L, forearm_fk.L, thigh_fk.L ...).
Missing controls are skipped. The rig file is not saved; a copy with the STRETCH attribute goes to --out.
"""
import argparse
import math
import pathlib
import sys
from collections import defaultdict

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--mesh", default="", help="mesh object name; default = every mesh with an Armature modifier")
ap.add_argument("--render", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene

# range-of-motion set: (label, [(control, axis, degrees), ...]); both sides where it matters
ROM = [
    ("arms_up", [("upper_arm_fk.L", "X", -100), ("upper_arm_fk.R", "X", -100)]),
    ("arms_fwd", [("upper_arm_fk.L", "Z", 80), ("upper_arm_fk.R", "Z", -80)]),
    ("elbows_130", [("forearm_fk.L", "X", -130), ("forearm_fk.R", "X", -130)]),
    ("knees_120", [("shin_fk.L", "X", 120), ("shin_fk.R", "X", 120), ("thigh_fk.L", "X", -60), ("thigh_fk.R", "X", -60)]),
    ("bow_draw", [("upper_arm_fk.R", "X", -85), ("forearm_fk.R", "X", -140), ("hand_fk.R", "Z", 20), ("upper_arm_fk.L", "Z", 85)]),
    ("fist", [(f"f_{f}.0{i}.{s}", "X", 75) for f in ("index", "middle", "ring", "pinky") for i in (1, 2, 3) for s in "LR"]
             + [(f"thumb.0{i}.{s}", "X", 40) for i in (2, 3) for s in "LR"]),
    ("head_turn", [("head", "Z", 60), ("neck", "X", 25)]),
]

meshes = [bpy.data.objects[a.mesh]] if a.mesh else [o for o in scene.objects if o.type == "MESH"
                                                    and any(m.type == "ARMATURE" for m in o.modifiers)]
for ob in meshes:  # measure the cage: subdivision would change the edge count
    for m in ob.modifiers:
        if m.type in {"SUBSURF", "MULTIRES"}:
            m.show_viewport = False
rig = next(m.object for m in meshes[0].modifiers if m.type == "ARMATURE")
pb = rig.pose.bones
for b in pb:
    b.rotation_mode = "XYZ"

def reset():
    for b in pb:
        b.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()

def edge_lengths(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    L = [(me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length for e in ob.data.edges]
    ob.evaluated_get(dg).to_mesh_clear()
    return L

reset()
rest = {ob.name: edge_lengths(ob) for ob in meshes}
worst = {ob.name: [0.0] * len(ob.data.vertices) for ob in meshes}
per_pose = {}
for label, moves in ROM:
    reset()
    for name, axis, deg in moves:
        if name in pb:
            r = list(pb[name].rotation_euler); r["XYZ".index(axis)] += math.radians(deg); pb[name].rotation_euler = r
    bpy.context.view_layer.update()
    top = 0.0
    for ob in meshes:
        L = edge_lengths(ob)
        for e, l0, l1 in zip(ob.data.edges, rest[ob.name], L):
            s = abs(l1 / l0 - 1.0) if l0 > 1e-6 else 0.0
            top = max(top, s)
            for v in e.vertices:
                if s > worst[ob.name][v]:
                    worst[ob.name][v] = s
    per_pose[label] = top
reset()

report = ["# Stretch report", "", "| Pose | Worst edge change |", "|---|---|"]
report += [f"| {k} | {v * 100:.0f} % |" for k, v in per_pose.items()]
for ob in meshes:
    attr = ob.data.color_attributes.get("STRETCH") or ob.data.color_attributes.new("STRETCH", "FLOAT_COLOR", "POINT")
    for i, s in enumerate(worst[ob.name]):
        attr.data[i].color = (0.1, 0.7, 0.2, 1) if s < 0.10 else (1.0, 0.8, 0.1, 1) if s < 0.20 else (1.0, 0.1, 0.1, 1)
    # rank vertex groups by the mean stretch of the vertices they mostly own
    acc = defaultdict(list)
    for v in ob.data.vertices:
        if v.groups:
            g = max(v.groups, key=lambda g: g.weight)
            acc[ob.vertex_groups[g.group].name].append(worst[ob.name][v.index])
    ranked = sorted(((sum(x) / len(x), n, len(x)) for n, x in acc.items()), reverse=True)[:10]
    report += ["", f"## {ob.name}: 10 worst groups (mean worst stretch)", ""] + [f"- {n}: {m * 100:.0f} % over {c} verts" for m, n, c in ranked]
    ob.data.color_attributes.active_color = attr

(out / "stretch_report.md").write_text("\n".join(report) + "\n")
print("\n".join(report))
if a.render:  # solid view colours do not render; use an attribute node in a temporary material
    m = bpy.data.materials.new("STRETCH_view"); m.use_nodes = True
    nt = m.node_tree; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "STRETCH"
    nt.links.new(at.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    for ob in meshes:
        ob.data.materials.clear(); ob.data.materials.append(m)
    scene.render.resolution_x, scene.render.resolution_y = 720, 960
    scene.render.filepath = str(out / "stretch_rest.png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "stretch_map.blend"), copy=True)
