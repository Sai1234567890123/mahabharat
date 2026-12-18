# Study 092 demo: lay out kit pieces along a path ("old street map" pattern). Blender 5.x.
# blender -b set.blend -P path_scatter.py -- --source Hut_Small --path VillagePath [--count 9] [--offset 2.5] [--seed 7] [--save out.blend]
import bpy, sys, random, math, os
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d=None):
    return argv[argv.index(n) + 1] if n in argv else d
src = bpy.data.objects[opt("--source", "Hut_Small")]
path = bpy.data.objects[opt("--path", "VillagePath")]
COUNT, OFFSET = int(opt("--count", 9)), float(opt("--offset", 2.5))
random.seed(int(opt("--seed", 7)))

# Sample the curve by converting an evaluated copy to a mesh polyline.
dg = bpy.context.evaluated_depsgraph_get()
mesh = path.evaluated_get(dg).to_mesh()
pts = [path.matrix_world @ v.co for v in mesh.vertices]
path.evaluated_get(dg).to_mesh_clear()
seg = [(pts[i + 1] - pts[i]).length for i in range(len(pts) - 1)]
total = sum(seg)

def at(d):
    for i, L in enumerate(seg):
        if d <= L:
            t = d / L if L else 0
            return pts[i].lerp(pts[i + 1], t), (pts[i + 1] - pts[i]).normalized()
        d -= L
    return pts[-1], (pts[-1] - pts[-2]).normalized()

col = bpy.data.collections.get("D092_scatter") or bpy.data.collections.new("D092_scatter")
if col.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(col)

for i in range(COUNT):
    d = total * (i + 0.5) / COUNT + random.uniform(-0.2, 0.2) * total / COUNT
    p, tan = at(d)
    side = 1 if i % 2 == 0 else -1
    normal = Vector((-tan.y, tan.x, 0)).normalized()
    o = src.copy()  # linked duplicate: shares mesh, light on memory
    o.location = p + normal * OFFSET * side
    o.rotation_euler.z = math.atan2(-normal.y * side, -normal.x * side) + random.uniform(-0.25, 0.25)  # face the path
    s = random.uniform(0.9, 1.1)
    o.scale = (s, s, s)
    o.name = f"D092_{src.name}_{i:02d}"
    col.objects.link(o)

print(f"D092: placed {COUNT} copies of {src.name} along {path.name} ({total:.1f} m)")
if opt("--save"):
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save")))
