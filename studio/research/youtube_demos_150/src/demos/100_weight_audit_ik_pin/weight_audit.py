# Study 100 demo: audit automatic weights on a rigged mesh (Blender 5.x).
# blender -b hero.blend -P weight_audit.py -- [--body NAME] [--select] [--save out.blend]
import bpy, bmesh, sys, os, json
from mathutils import kdtree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def opt(n, d): return argv[argv.index(n) + 1] if n in argv else d

rigged = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "ARMATURE" for m in o.modifiers)]
body = bpy.data.objects[opt("--body", "")] if opt("--body", "") else max(rigged, key=lambda o: len(o.data.vertices))
arm = next(m.object for m in body.modifiers if m.type == "ARMATURE")
deform = {b.name for b in arm.data.bones if b.use_deform}
gidx = {g.index: g.name for g in body.vertex_groups if g.name in deform}

me = body.data
kd = kdtree.KDTree(len(me.vertices))
for v in me.vertices:
    kd.insert(v.co, v.index)
kd.balance()
doubles = {v.index for v in me.vertices for (_, i, _) in kd.find_range(v.co, 0.0001) if i != v.index}

unweighted, heavy, used = [], [], set()
for v in me.vertices:
    ws = [g for g in v.groups if g.group in gidx and g.weight > 0.001]
    used.update(gidx[g.group] for g in ws)
    if not ws:
        unweighted.append(v.index)
    elif len(ws) > 4:
        heavy.append(v.index)

report = {"body": body.name, "armature": arm.name, "verts": len(me.vertices),
          "doubles": len(doubles), "unweighted": len(unweighted), "over_4_influences": len(heavy),
          "empty_deform_groups": sorted(set(gidx.values()) - used),
          "hint": "doubles>0: Mesh > Clean Up > Merge by Distance, then re-weight; unweighted>0: Weight Paint with Add brush"}
out = os.path.join(os.path.dirname(bpy.data.filepath) or os.getcwd(), "weight_audit.json")
json.dump(report, open(out, "w"), indent=1)
print("D100", json.dumps(report))

if "--select" in argv:
    bad = set(unweighted) | set(heavy) | doubles
    for v in me.vertices:
        v.select = v.index in bad
    if opt("--save", None):
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(opt("--save", "")))
