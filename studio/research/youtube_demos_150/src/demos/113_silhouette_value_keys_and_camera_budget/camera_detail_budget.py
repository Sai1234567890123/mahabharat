"""'Only design what the camera sees': list set objects no shot camera ever frames. Blender 5.x, headless.

Kenny Vo (study 113, 2:56): in film and animation, unlike games, the camera decides what needs designing; a corner the
camera never reaches never needs detail. This checks every mesh against every CAM_* camera's frustum (sampled at the
bounding box corners and centre) and prints three lists: never seen (no detail), only far (silhouette detail only),
seen close (full detail). Read-only.

  blender -b world\\hermitage\\hermitage_set.blend -P camera_detail_budget.py -- [--prefix CAM_] [--close 6]
"""
import sys
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d

PREFIX = opt("--prefix", "CAM_"); CLOSE = float(opt("--close", 6.0))
sc = bpy.context.scene
cams = [o for o in sc.objects if o.type == "CAMERA" and o.name.startswith(PREFIX)]
meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
seen = {}
for o in meshes:
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]; pts.append(sum(pts, Vector()) / 8)
    best = None
    for cam in cams:
        for p in pts:
            v = world_to_camera_view(sc, cam, p)
            if 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0:
                best = v.z if best is None else min(best, v.z)
    seen[o.name] = best
never = sorted(n for n, d in seen.items() if d is None)
far = sorted(n for n, d in seen.items() if d is not None and d > CLOSE)
close = sorted(n for n, d in seen.items() if d is not None and d <= CLOSE)
print(f"{len(cams)} cameras, {len(meshes)} meshes")
print(f"NEVER SEEN ({len(never)}): no detail, consider hiding:", ", ".join(never[:60]))
print(f"FAR ONLY > {CLOSE} m ({len(far)}): silhouette + texture suggestion:", ", ".join(far[:60]))
print(f"SEEN CLOSE ({len(close)}): full detail:", ", ".join(close[:60]))
