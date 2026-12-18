"""Export the visible meshes/curves of a demo scene to glTF for the Unreal scenes level.
blender -b result.blend -P export_scene_glb.py -- out.glb"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
keep = [o for o in bpy.context.scene.objects if o.type in ("MESH", "CURVE", "FONT") and o.visible_get() and not o.hide_render]
for o in bpy.context.scene.objects:
    o.select_set(o in keep)
bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_apply=True, export_animations=False, export_cameras=False, export_lights=False)
print("GLB_OK", len(keep), out)
