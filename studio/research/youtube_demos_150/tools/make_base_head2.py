"""Stand-in for the shared base head of study 129: an egg-shaped UV-mapped head (~2k verts) with the landmark
vertex groups wrap_to_base.py expects. Not a real base mesh; it only shows the wrap + fit + bake steps working."""
import bpy, bmesh, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.1)
h = bpy.context.object; h.name = "BASE_head"; h.scale = (0.78, 0.95, 1.18); bpy.ops.object.transform_apply(scale=True)
LM = {"lm_eye_L": (0.032, -0.085, 0.025), "lm_eye_R": (-0.032, -0.085, 0.025), "lm_nose": (0.0, -0.095, -0.005),
      "lm_mouth": (0.0, -0.08, -0.05), "lm_chin": (0.0, -0.06, -0.105)}
for n, c in LM.items():
    g = h.vertex_groups.new(name=n); c = Vector(c)
    near = sorted(h.data.vertices, key=lambda v: (v.co - c).length)[:6]
    g.add([v.index for v in near], 1.0, "REPLACE")
pin = h.vertex_groups.new(name="pin_loops")
pin.add([v.index for v in h.data.vertices if v.co.y < -0.05 and -0.07 < v.co.z < 0.04], 1.0, "REPLACE")
bpy.ops.object.shade_smooth()
bpy.data.libraries.write(out, {h}, fake_user=True); print("BASE2_OK", out)
