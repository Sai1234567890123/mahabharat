"""Study 062 demo: 8-angle clay + silhouette reference sheet for paintovers.
blender -b --factory-startup -P reference_sheet.py -- --model file.fbx|file.obj|file.glb|file.blend:Object --out DIR"""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--model", default="")
ap.add_argument("--out", default="refsheet")
ap.add_argument("--size", type=int, default=512)
a = ap.parse_args(argv)
os.makedirs(a.out, exist_ok=True)
sc = bpy.context.scene

# --- load ---
before = set(bpy.data.objects)
m = a.model
if m.lower().endswith(".fbx"):
    bpy.ops.import_scene.fbx(filepath=m)
elif m.lower().endswith(".obj"):
    bpy.ops.wm.obj_import(filepath=m)
elif m.lower().endswith((".glb", ".gltf")):
    bpy.ops.import_scene.gltf(filepath=m)
elif ".blend:" in m:
    path, name = m.split(".blend:")
    with bpy.data.libraries.load(path + ".blend") as (src, dst):
        dst.objects = [name]
    for o in dst.objects:
        sc.collection.objects.link(o)
else:
    bpy.ops.mesh.primitive_monkey_add()                    # placeholder so the script always runs
meshes = [o for o in set(bpy.data.objects) - before if o.type == "MESH"] or [o for o in sc.objects if o.type == "MESH"]
for o in sc.objects:                                       # drop the factory cube/light/camera
    if o not in meshes and o.type in {"MESH", "LIGHT", "CAMERA"}:
        bpy.data.objects.remove(o)

# --- bounds and centre ---
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
centre, size = (lo + hi) / 2, max((hi - lo).length, 0.01)

clay = bpy.data.materials.new("REF_clay"); clay.use_nodes = True
b = clay.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (0.62, 0.42, 0.33, 1); b.inputs["Roughness"].default_value = 0.65
black = bpy.data.materials.new("REF_black"); black.use_nodes = True
black.node_tree.nodes.clear()
o_ = black.node_tree.nodes.new("ShaderNodeOutputMaterial"); e_ = black.node_tree.nodes.new("ShaderNodeEmission")
e_.inputs["Color"].default_value = (0, 0, 0, 1); black.node_tree.links.new(e_.outputs[0], o_.inputs["Surface"])

def set_mat(mat):
    for o in meshes:
        o.data.materials.clear(); o.data.materials.append(mat)

# --- light: gold key + blue world ---
sun = bpy.data.objects.new("REF_key", bpy.data.lights.new("REF_key", "SUN"))
sun.data.energy, sun.data.color = 4.0, (1.0, 0.82, 0.55)
sun.rotation_euler = (math.radians(55), 0, math.radians(-40))
sc.collection.objects.link(sun)
world = bpy.data.worlds.new("REF_world"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.18, 0.24, 0.45, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6

cam = bpy.data.objects.new("REF_cam", bpy.data.cameras.new("REF_cam")); sc.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = size * 1.05; sc.camera = cam
engines = {e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items}
sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else "BLENDER_EEVEE"
sc.render.resolution_x = sc.render.resolution_y = a.size
sc.render.film_transparent = False

paths = []
for mode in ("clay", "sil"):
    set_mat(clay if mode == "clay" else black)
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.18, 0.24, 0.45, 1) if mode == "clay" else (1, 1, 1, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6 if mode == "clay" else 1.0
    for i in range(8):
        ang = math.radians(i * 45)
        cam.location = centre + Vector((math.sin(ang), -math.cos(ang), 0.35)).normalized() * size * 2
        d = centre - cam.location
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        p = os.path.join(a.out, f"{mode}_{i * 45:03d}.png")
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)

# --- tile 4 x 4 ---
S, cols, rows = a.size, 4, 4
sheet = bpy.data.images.new("ref_sheet", S * cols, S * rows)
px = [0.0] * (S * cols * S * rows * 4)
for i, p in enumerate(paths):
    src = list(bpy.data.images.load(p).pixels)
    cx, cy = i % cols, rows - 1 - i // cols
    for y in range(S):
        s = ((cy * S + y) * S * cols + cx * S) * 4
        px[s:s + S * 4] = src[y * S * 4:(y + 1) * S * 4]
sheet.pixels = px
sheet.filepath_raw = os.path.join(a.out, "ref_sheet.png"); sheet.file_format = "PNG"; sheet.save()
print("reference sheet ->", sheet.filepath_raw)
