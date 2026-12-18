# Study 092 demo: find set pieces that no shot camera sees. Blender 5.x, run with -b -P.
# blender -b set.blend -P camera_cull.py -- [--margin 0.15] [--hide] [--save out.blend]
import bpy, sys, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default
MARGIN = float(opt("--margin", 0.15))
HIDE = "--hide" in argv
SAVE = opt("--save")

scene = bpy.context.scene
cams = [o for o in scene.objects if o.type == "CAMERA" and o.name.startswith("CAM_S")] or \
       [o for o in scene.objects if o.type == "CAMERA"]

def seen_by(obj, cam):
    # Any bbox corner (or the centre) inside the frustum, with margin, in front of the camera.
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    pts.append(sum(pts, Vector()) / len(pts))
    for p in pts:
        x, y, z = world_to_camera_view(scene, cam, p)
        if z > 0 and -MARGIN <= x <= 1 + MARGIN and -MARGIN <= y <= 1 + MARGIN:
            return True
    return False

report, unseen = {}, []
for obj in scene.objects:
    if obj.type != "MESH":
        continue
    shots = [c.name for c in cams if seen_by(obj, c)]
    report[obj.name] = shots
    if not shots:
        unseen.append(obj)

out_dir = os.path.dirname(bpy.data.filepath) or os.getcwd()
with open(os.path.join(out_dir, "cull_report.json"), "w") as f:
    json.dump({"cameras": [c.name for c in cams], "objects": report}, f, indent=1)

if HIDE and unseen:
    col = bpy.data.collections.get("D092_unseen") or bpy.data.collections.new("D092_unseen")
    if col.name not in scene.collection.children:
        scene.collection.children.link(col)
    for o in unseen:
        o.hide_render = True
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)

print(f"D092: {len(cams)} cameras, {len(report)} meshes, {len(unseen)} unseen")
if SAVE:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(SAVE))
