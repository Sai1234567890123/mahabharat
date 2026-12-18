import bpy
h = bpy.data.objects["KRISHNA_head"]
for o in bpy.context.view_layer.objects: o.select_set(False)
h.select_set(True); bpy.context.view_layer.objects.active = h
