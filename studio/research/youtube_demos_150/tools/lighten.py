"""Cap subdivision so renders fit the 8 GB PC; re-save in place. blender -b f.blend -P lighten.py"""
import bpy
n = 0
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type in ("SUBSURF", "MULTIRES"):
            if m.type == "SUBSURF": m.levels = 0; m.render_levels = 0; m.show_render = False; m.show_viewport = False
            else: m.show_render = False; m.show_viewport = False
            n += 1
print("LIGHTEN", n, sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"))
bpy.ops.wm.save_mainfile(compress=True)
