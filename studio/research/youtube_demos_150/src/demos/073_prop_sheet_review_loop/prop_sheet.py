"""Prop sheet: lay out every prop of a collection on a black studio floor and render one showcase image.
Blender 5.x headless:  blender -b hermitage_set.blend -P prop_sheet.py -- --collection Props --out sheets/hermitage
Not run in the study container (no Blender here)."""
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument("--collection", default="Props")
ap.add_argument("--out", default="//prop_sheet")
ap.add_argument("--max-size", type=float, default=2.5, help="fallback: meshes smaller than this (m)")
ap.add_argument("--cols", type=int, default=6)
a = ap.parse_args(argv)
out = bpy.path.abspath(a.out); os.makedirs(out, exist_ok=True)

def size(ob):
    return max(ob.dimensions) if ob.dimensions else 0.0

col = bpy.data.collections.get(a.collection)
src = [o for o in (col.all_objects if col else bpy.data.objects) if o.type == "MESH"]
if not col:  # fallback: small meshes only (skip terrain, river, trees)
    src = [o for o in src if 0.05 < size(o) < a.max_size]
src.sort(key=size, reverse=True)
print(f"prop_sheet: {len(src)} props")

# fresh scene so the set itself is untouched
sc = bpy.data.scenes.new("PropSheet")
if bpy.context.window: bpy.context.window.scene = sc
root = bpy.data.collections.new("SHEET"); sc.collection.children.link(root)

# black floor
bpy.ops.mesh.primitive_plane_add(size=200)
floor = bpy.context.active_object
for c in floor.users_collection: c.objects.unlink(floor)
root.objects.link(floor)
m = bpy.data.materials.new("SheetBlack"); m.use_nodes = True
m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.01, 0.01, 0.012, 1)
m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
floor.data.materials.append(m)

# grid: row pitch from the biggest prop in that row
y, names = 0.0, []
cell = lambda o: max(0.4, size(o) * 1.25)
rows = [src[i:i + a.cols] for i in range(0, len(src), a.cols)]
for r_i, r in enumerate(rows):
    pitch = max(cell(o) for o in r)
    xs = sum(cell(o) for o in r); x = -xs / 2
    for o in r:
        c = o.copy(); c.data = o.data  # linked duplicate, keeps materials
        c.parent = None; c.animation_data_clear()
        root.objects.link(c)
        c.matrix_world = o.matrix_world.copy()
        bb = [c.matrix_world @ Vector(v) for v in o.bound_box]
        ctr = sum(bb, Vector()) / 8; zmin = min(v.z for v in bb)
        c.location += Vector((x + cell(o) / 2 - ctr.x, y - ctr.y, -zmin))
        x += cell(o); names.append(f"row{r_i + 1}: {o.name}")
    y -= pitch  # next row nearer the camera

# camera: three-quarter high angle framing the whole grid
span = max(6.0, max(sum(cell(o) for o in r) for r in rows), abs(y))
cam = bpy.data.objects.new("SheetCam", bpy.data.cameras.new("SheetCam")); root.objects.link(cam)
cam.data.lens = 50
target = Vector((0, y / 2, 0.3))
cam.location = target + Vector((0, -span * 1.6, span * 1.1))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam

def sun(name, rgb_hex, energy, rot):
    L = bpy.data.lights.new(name, "SUN"); L.energy = energy
    L.color = tuple(int(rgb_hex[i:i + 2], 16) / 255 for i in (0, 2, 4))
    ob = bpy.data.objects.new(name, L); ob.rotation_euler = [math.radians(v) for v in rot]
    root.objects.link(ob)
sun("Key_gold", "FFC27A", 4.0, (50, 0, -40))    # bible key
sun("Fill_blue", "3E5A86", 1.2, (60, 0, 140))   # bible shadow fill
sc.world = bpy.data.worlds.new("SheetWorld"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0, 0, 0, 1)

sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.render.filepath = os.path.join(out, "prop_sheet.png")
bpy.ops.render.render(write_still=True, scene=sc.name)
open(os.path.join(out, "prop_sheet_names.txt"), "w").write("\n".join(names))
print("prop_sheet: wrote", sc.render.filepath)
