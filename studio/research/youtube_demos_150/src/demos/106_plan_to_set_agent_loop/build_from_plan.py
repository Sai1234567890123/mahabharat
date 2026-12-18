"""Study 106 demo: build a set piece from a dimensioned plan file (Blender 5.x).

blender -b -P build_from_plan.py -- --plan hut_plan.json --out DIR [--no-render]
Writes DIR/SM_<name>.fbx and DIR/check_*.png. Never touches repo .blend files.
"""
import sys, os, json, math, argparse
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--plan", required=True)
ap.add_argument("--out", default="demo106")
ap.add_argument("--no-render", action="store_true")
a = ap.parse_args(argv)
P = json.load(open(a.plan))
os.makedirs(a.out, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
W, D = P["footprint"]["width_x"], P["footprint"]["depth_y"]
wall = P["wall"]; H, T = wall["height"], wall["thickness"]
mats = {}


def mat(name):
    if name not in mats:
        m = bpy.data.materials.new(name)
        m.diffuse_color = {"MAT_Sandstone": (0.62, 0.45, 0.28, 1), "MAT_Wood": (0.35, 0.22, 0.12, 1),
                           "MAT_Saffron": (0.78, 0.6, 0.3, 1), "MAT_Red": (0.5, 0.15, 0.08, 1)}.get(name, (0.5, 0.5, 0.5, 1))
        mats[name] = m
    return mats[name]


def box(name, loc, size, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = "HUT_" + name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(mat(material))
    return o


# walls: front (-Y), back (+Y), left (-X), right (+X)
walls = {
    "front": box("wall_front", (0, -D / 2, H / 2), (W, T, H), wall["material"]),
    "back": box("wall_back", (0, D / 2, H / 2), (W, T, H), wall["material"]),
    "left": box("wall_left", (-W / 2, 0, H / 2), (T, D, H), wall["material"]),
    "right": box("wall_right", (W / 2, 0, H / 2), (T, D, H), wall["material"]),
}


def cut(wall_name, along, width, height, bottom):
    """Boolean an opening into a wall; 'along' is the offset along the wall's length."""
    w = walls[wall_name]
    if wall_name in ("front", "back"):
        loc, size = (along, w.location.y, bottom + height / 2), (width, T * 3, height)
    else:
        loc, size = (w.location.x, along, bottom + height / 2), (T * 3, width, height)
    c = box(f"cut_{wall_name}_{along:+.2f}", loc, size, wall["material"])
    mod = w.modifiers.new("open", "BOOLEAN"); mod.operation = "DIFFERENCE"; mod.object = c
    bpy.context.view_layer.objects.active = w
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(c)


d = P["door"]; cut(d["wall"], d["offset_x"], d["width"], d["height"], 0.0)
for wdw in P["windows"]:
    cut(wdw["wall"], wdw["offset"], wdw["width"], wdw["height"], wdw["sill"])

# corner posts
po = P["posts"]
for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
    bpy.ops.mesh.primitive_cylinder_add(radius=po["radius"], depth=po["height"],
                                        location=(sx * (W / 2 + 0.05), sy * (D / 2 + 0.05), po["height"] / 2))
    o = bpy.context.active_object; o.name = f"HUT_post_{i}"; o.data.materials.append(mat(po["material"]))

# hip roof: a 4-sided pyramid frustum from the eaves (with overhang) to a short ridge
r = P["roof"]; ow = W / 2 + r["overhang"]; od = D / 2 + r["overhang"]; ridge = max(0.0, (W - D) / 2)
verts = [(-ow, -od, H), (ow, -od, H), (ow, od, H), (-ow, od, H), (-ridge, 0, H + r["rise"]), (ridge, 0, H + r["rise"])]
faces = [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)]
me = bpy.data.meshes.new("HUT_roof"); me.from_pydata(verts, [], faces); me.update()
roof = bpy.data.objects.new("HUT_roof", me); scn.collection.objects.link(roof)
roof.data.materials.append(mat(r["material"]))
sol = roof.modifiers.new("thick", "SOLIDIFY"); sol.thickness = r["thickness"]

box("floor", (0, 0, P["floor"]["raise"] / 2), (W, D, P["floor"]["raise"]), P["floor"]["material"])
for pr in P["props"]:
    if pr["type"] == "ring":
        bpy.ops.mesh.primitive_torus_add(major_radius=pr["radius"], minor_radius=0.06,
                                         location=(pr["pos"][0], pr["pos"][1], P["floor"]["raise"] + 0.05))
        o = bpy.context.active_object; o.name = "HUT_" + pr["name"]; o.data.materials.append(mat(pr["material"]))
    else:
        sz = pr["size"]
        box(pr["name"], (pr["pos"][0], pr["pos"][1], P["floor"]["raise"] + sz[2] / 2), sz, pr["material"])

# DIM_ empties: the agent (or sai) reads these back to compare with the plan, like the video's DIMENSION_* empties
for name, loc, val in (("DIM_width", (0, -D / 2 - 0.6, 0), W), ("DIM_depth", (W / 2 + 0.6, 0, 0), D),
                       ("DIM_wall_h", (-W / 2 - 0.6, -D / 2, H), H)):
    e = bpy.data.objects.new(name, None); e.location = loc; e["metres"] = val; scn.collection.objects.link(e)

# check stills: front, three-quarter, interior
if not a.no_render:
    bpy.ops.object.light_add(type="SUN", rotation=(math.radians(55), 0, math.radians(-35)))
    bpy.context.active_object.data.color = (1.0, 0.85, 0.6)       # gold key
    scn.world = bpy.data.worlds.new("w"); scn.world.color = (0.35, 0.45, 0.65)   # blue fill
    scn.render.resolution_x, scn.render.resolution_y = 960, 540
    for tag, loc, tgt, lens in (("front", (0, -9, 1.6), (0, 0, 1.4), 35),
                                ("34", (6.5, -7, 3.2), (0, 0, 1.3), 35),
                                ("interior", (1.5, -1.1, 1.2), (-1.0, 1.0, 0.5), 18)):
        cam = bpy.data.objects.new("CHK_" + tag, bpy.data.cameras.new("CHK_" + tag))
        cam.data.lens = lens; cam.location = loc
        cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        scn.collection.objects.link(cam); scn.camera = cam
        scn.render.filepath = os.path.join(a.out, f"check_{tag}.png")
        bpy.ops.render.render(write_still=True)

# FBX: one asset per file, house rules from world/ASSEMBLY_METHOD.md section 4
bpy.ops.object.select_all(action="DESELECT")
for o in scn.objects:
    if o.type == "MESH" and o.name.startswith("HUT_"):
        o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(a.out, f"SM_{P['name']}.fbx"), use_selection=True,
                         object_types={"MESH"}, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS",
                         axis_forward="-Y", axis_up="Z", mesh_smooth_type="FACE", use_mesh_modifiers=True)
print("[demo106] built", P["name"], "->", a.out)
