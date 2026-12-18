"""Study 147 demo: put turnaround views behind a generated mesh and render a 4-up silhouette check (Blender 5.x).

blender -b -P ref_board.py -- --glb mesh.glb --views views --out refcheck.png
"""
import math
import os
import sys

import bpy
from mathutils import Vector


def arg(name, default=None):
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    return a[a.index(name) + 1] if name in a else default


GLB, VIEWS, OUT = arg("--glb"), arg("--views", "views"), arg("--out", "refcheck.png")
# view name -> camera direction (camera sits on this axis looking at the origin); Blender front = -Y
AXES = {"front": Vector((0, -1, 0)), "back": Vector((0, 1, 0)), "left": Vector((1, 0, 0)), "right": Vector((-1, 0, 0))}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "BLENDER_WORKBENCH"
sc.display.shading.light = "FLAT"
sc.display.shading.color_type = "SINGLE"
sc.display.shading.single_color = (1, 1, 1)
sc.render.film_transparent = True
sc.render.resolution_x = sc.render.resolution_y = 1024

bpy.ops.import_scene.gltf(filepath=GLB)
meshes = [o for o in sc.objects if o.type == "MESH"]
pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
height = hi.z - lo.z
centre = (lo + hi) / 2

cam = bpy.data.objects.new("RefCam", bpy.data.cameras.new("RefCam"))
sc.collection.objects.link(cam)
cam.data.type = "ORTHO"
cam.data.ortho_scale = height / 0.9  # figure fills 90 % like split_sheet.py
sc.camera = cam

tiles = []
for name, d in AXES.items():
    path = os.path.join(VIEWS, f"{name}.png")
    if not os.path.exists(path):
        continue
    # reference image empty behind the mesh, facing the camera, 50 % opacity
    ref = bpy.data.objects.new(f"REF_{name}", None)
    ref.empty_display_type = "IMAGE"
    ref.data = bpy.data.images.load(path)
    ref.empty_display_size = cam.data.ortho_scale
    ref.color[3] = 0.5
    ref.location = centre - d * (height * 2)
    ref.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    ref.show_in_front = False
    sc.collection.objects.link(ref)

    cam.location = centre + d * (height * 3)
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(os.path.dirname(os.path.abspath(OUT)), f"_tile_{name}.png")
    bpy.ops.render.render(write_still=True)  # Workbench renders headless
    tiles.append(sc.render.filepath)
    print(f"[d147] {name} rendered")

# simple 4-up: composite tiles with the matching view under each (needs Pillow in Blender's Python, else keep tiles)
try:
    from PIL import Image
    board = Image.new("RGBA", (2048, 2048), (40, 40, 40, 255))
    for i, t in enumerate(tiles):
        n = os.path.basename(t)[6:-4]
        base = Image.open(os.path.join(VIEWS, f"{n}.png")).convert("RGBA").resize((1024, 1024))
        over = Image.open(t).convert("RGBA")
        over.putalpha(over.getchannel("A").point(lambda a: a // 2))
        base.alpha_composite(over)
        board.alpha_composite(base, ((i % 2) * 1024, (i // 2) * 1024))
    board.save(OUT)
    print(f"[d147] board -> {OUT}")
except ImportError:
    print("[d147] Pillow not in Blender Python: compare the _tile_*.png files with views/ by eye")
