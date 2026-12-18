import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
for o in bpy.data.objects: o.select_set(o.type == "MESH" and o.name.startswith(("KRISHNA_body", "KRISHNA_head")))
for o in [o for o in bpy.data.objects if o.select_get()]:
    m = o.modifiers.new("dec", "DECIMATE"); m.ratio = 0.08
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_apply=True, export_animations=False, export_skins=False, export_morph=False)
print("GLB_OK")
