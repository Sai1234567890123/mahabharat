"""Re-render the preview of a ceiling-type piece from below (front | under three-quarter | straight up),
because the standard ipk views look down on its plain top.

    python3 preview_under.py NAME [NAME ...]      (reads glb/NAME.glb, writes previews/NAME.jpg)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "lib"))
import ipk  # noqa: E402
import bpy  # noqa: E402

for name in [a for a in ipk.argv() if not a.startswith("--")]:
    ipk.reset()
    bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "glb", name + ".glb"))
    bpy.data.objects.new("IPK_Ground", None)          # suppress the ground plane (it would hide the underside)
    fill = bpy.data.lights.new("Under", "SUN")
    fill.energy = 2.0
    fill.color = (1.0, 0.85, 0.65)
    fo = bpy.data.objects.new("Under", fill)
    fo.rotation_euler = (math.radians(200), math.radians(15), math.radians(30))
    bpy.context.scene.collection.objects.link(fo)
    ipk.render_views(os.path.join(HERE, "previews", name + ".jpg"), 360, 12,
                     views=(("front", -8, 0), ("under3q", -30, 35), ("under", -89.9, 0)))
    print("[under]", name)
