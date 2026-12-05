"""Write scene.json (camera, sun) next to a saved city .blend.

blender -b <World.blend> -P scene_from_blend.py
"""
import json
import os

import bpy
from mathutils import Vector

sc = bpy.context.scene
cam = sc.camera
out = {"world": os.path.splitext(os.path.basename(bpy.data.filepath))[0], "exposure": sc.view_settings.exposure}
fwd = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
out["camera"] = {"loc": list(cam.location), "fwd": list(fwd), "lens": cam.data.lens}
sun = bpy.data.objects.get("Sun")
if sun:
    to_sun = -(sun.matrix_world.to_3x3() @ Vector((0, 0, -1)))
    out["sun"] = {"dir_to_sun": list(to_sun), "rgb": list(sun.data.color), "energy": sun.data.energy}
path = os.path.join(os.path.dirname(bpy.data.filepath), "scene.json")
json.dump(out, open(path, "w"), indent=1)
print("SCENE", json.dumps(out))
