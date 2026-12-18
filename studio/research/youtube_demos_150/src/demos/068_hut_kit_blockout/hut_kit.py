"""Study 068 demo: the video's "boxes first, then cut in detail" low-poly house workflow, rebuilt as a small
modular kit for our hermitage huts (S1E01 sc01 S01 extreme wide, background huts behind Vyasa's hut).

Builds, from primitives only (no downloads, no paid tools):
  plinth   earthen plinth slab (scaled cube, bevel 1 segment)
  wall     wattle-and-daub wall ring with a door opening (cube, inset + delete door faces)
  post     sal-timber verandah post (8-sided cylinder)
  roof     kusa-thatch conical roof (low-poly cone, 10 sides) + a ring of eave tufts (array of small cones)
Then assembles three hut variants (small / medium / store) from the same parts, names every object
HUTKIT_<variant>_<part>, puts them in a HUT_KIT collection and (optionally) a clay preview render.

Run (render PC):
  blender -b -P hut_kit.py -- --out C:\\Users\\dharm\\MahabharatBuild\\youtube-study\\demos\\068_hut_kit_blockout\\out
  blender -b world\\hermitage\\hermitage_set.blend -P hut_kit.py -- --origin 6,9,0 --out ...\\out --no-save
Options: --origin x,y,z (where the row of huts starts), --render (clay EEVEE still), --no-save.
"""
import argparse
import math
import pathlib
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--origin", default="0,0,0")
ap.add_argument("--render", action="store_true")
ap.add_argument("--no-save", action="store_true")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
out = pathlib.Path(a.out)
out.mkdir(parents=True, exist_ok=True)
origin = Vector(float(v) for v in a.origin.split(","))

col = bpy.data.collections.get("HUT_KIT") or bpy.data.collections.new("HUT_KIT")
if col.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col)

# Our palette as flat clay colours (bible.md): earth, timber, thatch.
def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1.0)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb, 1.0)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.9
    return m

EARTH, TIMBER, THATCH = mat("HUTKIT_earth", (0.72, 0.45, 0.24)), mat("HUTKIT_timber", (0.30, 0.18, 0.10)), mat("HUTKIT_thatch", (0.80, 0.64, 0.36))

def obj_from_bm(name, bm, material):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.data.materials.append(material)
    col.objects.link(ob)
    return ob

def plinth(name, r):  # step 1 of the video: one scaled box per mass
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(r * 2.4, r * 2.4, 0.25), verts=bm.verts)
    bmesh.ops.translate(bm, vec=(0, 0, 0.125), verts=bm.verts)
    ob = obj_from_bm(name, bm, EARTH)
    bev = ob.modifiers.new("bevel", "BEVEL"); bev.width = 0.04; bev.segments = 1
    return ob

def wall(name, r, h):  # step 2: cut detail into the box (door = inset + delete, like his window recesses)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=r, radius2=r, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2 + 0.25), verts=bm.verts)
    bm.faces.ensure_lookup_table()
    door = max(bm.faces, key=lambda f: -f.calc_center_median().y)  # face pointing -Y (towards camera S01)
    bmesh.ops.inset_region(bm, faces=[door], thickness=0.12, use_even_offset=True)
    bmesh.ops.delete(bm, geom=[door], context="FACES")
    ob = obj_from_bm(name, bm, EARTH)
    sol = ob.modifiers.new("solidify", "SOLIDIFY"); sol.thickness = 0.12  # wall thickness, non-destructive
    return ob

def post(name, at, h):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.06, radius2=0.05, depth=h)
    bmesh.ops.translate(bm, vec=(at.x, at.y, h / 2 + 0.25), verts=bm.verts)
    return obj_from_bm(name, bm, TIMBER)

def roof(name, r, h, z):  # step 3: secondary shapes (roof, eaves) as their own named parts
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=r * 1.35, radius2=0.05, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, z + h / 2), verts=bm.verts)
    ob = obj_from_bm(name, bm, THATCH)
    # eave tufts: one small cone repeated around the rim (the video repeats window frames the same way)
    for i in range(14):
        ang = i / 14 * math.tau
        tb = bmesh.new()
        bmesh.ops.create_cone(tb, cap_ends=True, segments=4, radius1=0.09, radius2=0.0, depth=0.22)
        bmesh.ops.rotate(tb, verts=tb.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi, 3, "X"))
        bmesh.ops.translate(tb, vec=(math.cos(ang) * r * 1.33, math.sin(ang) * r * 1.33, z - 0.05), verts=tb.verts)
        t = obj_from_bm(f"{name}_tuft{i:02d}", tb, THATCH)
        t.parent = ob
    return ob

VARIANTS = {"small": (1.1, 1.6, 1.3), "medium": (1.5, 1.9, 1.7), "store": (0.9, 1.3, 1.0)}  # radius, wall h, roof h
x = 0.0
for v, (r, wh, rh) in VARIANTS.items():
    root = bpy.data.objects.new(f"HUTKIT_{v}_root", None)
    col.objects.link(root)
    root.location = origin + Vector((x, 0, 0))
    parts = [plinth(f"HUTKIT_{v}_plinth", r), wall(f"HUTKIT_{v}_wall", r, wh), roof(f"HUTKIT_{v}_roof", r, rh, wh + 0.25)]
    for side in (-1, 1):  # verandah posts either side of the door
        parts.append(post(f"HUTKIT_{v}_post{'L' if side < 0 else 'R'}", Vector((side * 0.45, -r * 1.25, 0)), wh))
    for p in parts:
        p.parent = root
    x += r * 3.2

if a.render:
    sc = bpy.context.scene
    cam = bpy.data.objects.new("HUTKIT_cam", bpy.data.cameras.new("HUTKIT_cam"))
    col.objects.link(cam)
    cam.location = origin + Vector((x / 2, -14, 4)); cam.rotation_euler = (math.radians(78), 0, 0)
    sun = bpy.data.objects.new("HUTKIT_sun", bpy.data.lights.new("HUTKIT_sun", "SUN"))
    sun.data.color = (1.0, 0.76, 0.48); sun.data.energy = 3.0  # gold key, #FFC27A
    sun.rotation_euler = (math.radians(70), 0, math.radians(-40)); col.objects.link(sun)
    sc.world = sc.world or bpy.data.worlds.new("HUTKIT_world")
    sc.world.color = (0.25, 0.35, 0.52)  # blue shadow fill, #3E5A86
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1280, 540
    sc.render.filepath = str(out / "hut_kit_clay.png")
    bpy.ops.render.render(write_still=True)

if not a.no_save:
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "hut_kit.blend"), copy=True)
print("HUT_KIT built:", [o.name for o in col.objects if o.name.endswith("_root")])
