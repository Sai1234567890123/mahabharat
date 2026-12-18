import bpy
c = bpy.data.collections.new("HERO"); bpy.context.scene.collection.children.link(c)
for o in bpy.data.objects:
    if o.type == "MESH" and o.name.startswith(("KRISHNA_", "FACE_")): c.objects.link(o)
g = bpy.data.objects.get("Ground")
if g: g.hide_render = True; g.hide_viewport = True
