import bpy
r = bpy.data.objects.get("KRISHNA_rig") or next(o for o in bpy.data.objects if o.type == "ARMATURE")
for o in bpy.context.view_layer.objects: o.select_set(False)
r.select_set(True); bpy.context.view_layer.objects.active = r
