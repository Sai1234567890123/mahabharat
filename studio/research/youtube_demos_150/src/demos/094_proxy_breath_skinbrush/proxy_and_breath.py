# Study 094 demo: multires proxy + breathing shape key + surface-deform attachments (Blender 5.x).
# blender -b hero.blend -P proxy_and_breath.py -- --body auto|<name> [--attach "A,B"] [--amount 0.012] [--save out.blend]
import bpy, sys, os, math

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
BODY, ATTACH, AMT = opt("--body", "auto"), opt("--attach", ""), opt("--amount", 0.012)

def pick_body():
    if BODY != "auto":
        return bpy.data.objects[BODY]
    rigged = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
    return max(rigged or [o for o in bpy.data.objects if o.type == "MESH"], key=lambda o: len(o.data.vertices))

body = pick_body()
bpy.context.view_layer.objects.active = body
body.select_set(True)
print("D094 body:", body.name, len(body.data.vertices), "verts")

# 1 Multires proxy (video 12:22). Unsubdivide only works on grid-like topology.
mr = body.modifiers.new("D094_Multires", "MULTIRES")
# keep it before the Armature modifier so the rig deforms the result
while body.modifiers.find(mr.name) > 0:
    bpy.ops.object.modifier_move_up(modifier=mr.name)
try:
    for _ in range(3):
        bpy.ops.object.multires_unsubdivide(modifier=mr.name)
    mr.levels, mr.sculpt_levels = 0, mr.total_levels
    mr.render_levels = mr.total_levels
    print("D094 multires levels:", mr.total_levels)
except RuntimeError as e:
    print("D094 unsubdivide not possible (retopo first, video 3:58):", e)
    body.modifiers.remove(mr)

# 2 Breathing shape key (video 22:31): lift + widen a chest band, or vertex group 'chest'
if not body.data.shape_keys:
    body.shape_key_add(name="Basis")
key = body.shape_key_add(name="D094_Breath", from_mix=False)
zs = [v.co.z for v in body.data.vertices]; zmin, zmax = min(zs), max(zs); h = zmax - zmin
vg = body.vertex_groups.get("chest")
for v in body.data.vertices:
    if vg:
        w = next((g.weight for g in v.groups if g.group == vg.index), 0.0)
    else:  # band at 62-80 % of height, soft edges
        t = (v.co.z - zmin) / h
        w = max(0.0, 1.0 - abs(t - 0.71) / 0.09)
    if w:
        p = key.data[v.index].co
        p.z += AMT * w
        p.x *= 1 + 0.6 * AMT * w
        p.y -= 0.8 * AMT * w   # chest pushes forward (-Y front)
# 4 s cycle at 24 fps: in 1.6 s, out 2.4 s, keyed on value
for f, val in ((1, 0.0), (39, 1.0), (96, 0.0)):
    key.value = val
    key.keyframe_insert("value", frame=f)
fc = body.data.shape_keys.animation_data.action.fcurves[0] if body.data.shape_keys.animation_data else None
if fc:
    fc.modifiers.new("CYCLES")

# 3 Surface Deform attachments (video 21:37)
for name in [n.strip() for n in ATTACH.split(",") if n.strip()]:
    ob = bpy.data.objects.get(name)
    if not ob:
        print("D094 missing attachment", name); continue
    sd = ob.modifiers.new("D094_SurfDeform", "SURFACE_DEFORM")
    sd.target = body
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.surfacedeform_bind(modifier=sd.name)
    ob.modifiers.new("D094_CorrSmooth", "CORRECTIVE_SMOOTH")
    print("D094 bound", name)

if "--save" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "out.blend")))
