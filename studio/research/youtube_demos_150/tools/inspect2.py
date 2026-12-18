import bpy, json
d={}
for o in bpy.data.objects:
    d[o.name]=[o.type, o.parent.name if o.parent else None, len(o.data.shape_keys.key_blocks) if o.type=="MESH" and o.data.shape_keys else 0, (o.animation_data.action.name if o.animation_data and o.animation_data.action else None)]
print("INSPECT", json.dumps({"objs":d,"actions":[a.name for a in bpy.data.actions],"cols":[c.name for c in bpy.data.collections]}))
arm=[o for o in bpy.data.objects if o.type=="ARMATURE"]
if arm: print("BONES", len(arm[0].data.bones), [b.name for b in arm[0].data.bones if not b.name.startswith(("ORG","DEF","MCH"))][:60])
