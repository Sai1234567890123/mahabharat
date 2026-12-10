import bpy
import bmesh
import os

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
render_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check"

bpy.ops.wm.open_mainfile(filepath=in_blend)

# 1. Clean up duplicate mouth objects
for o in list(bpy.data.objects):
    if any(o.name.endswith(suffix) for suffix in [".001", ".002"]):
        if any(k in o.name for k in ["mouth", "teeth", "tongue"]):
            print("Removing duplicate:", o.name)
            bpy.data.objects.remove(o, do_unlink=True)

# 2. Fix KRISHNA_feather rogue vertical quill line
f = bpy.data.objects.get("KRISHNA_feather")
if f:
    bm = bmesh.new()
    bm.from_mesh(f.data)
    # The feather vane is at local Z > -0.20; the rogue quill shaft runs down to -1.77m
    doomed = [v for v in bm.verts if v.co.z < -0.20]
    print(f"Removing {len(doomed)} rogue quill vertices from KRISHNA_feather...")
    bmesh.ops.delete(bm, geom=doomed, context='VERTS')
    bm.to_mesh(f.data)
    bm.free()
    f.data.update()

# 3. Ensure all WGT-* objects and Rigify collections are hidden
for o in bpy.data.objects:
    if o.name.startswith("WGT-"):
        o.hide_render = True
        o.hide_viewport = True

for c in bpy.data.collections:
    if "WGT" in c.name or "rig" in c.name.lower():
        c.hide_render = True
        c.hide_viewport = True

# 4. Save clean blend
bpy.ops.wm.save_as_mainfile(filepath=in_blend)
print("Saved clean blend:", in_blend)

# 5. Render clean bust view
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'FLAT'
sh.color_type = 'SINGLE'
scene.render.resolution_x = 768
scene.render.resolution_y = 768

cam_data = bpy.data.cameras.new("CleanCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 0.75
cam_obj = bpy.data.objects.new("CleanCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj
cam_obj.location = (-0.0094, -0.80, 1.532 + 0.08)
cam_obj.rotation_euler = (1.570796, 0.0, 0.0)

# Set jaw_open = 0.5 to show mouth open and drop
head = bpy.data.objects.get("KRISHNA_head")
if head and head.data.shape_keys:
    jaw_k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
    if jaw_k:
        jaw_k.value = 0.5
bpy.context.view_layer.update()

out_file = os.path.join(render_dir, "05_face_bust_jaw_open_pristine.png")
scene.render.filepath = out_file
bpy.ops.render.render(write_still=True)
print("Rendered pristine bust view:", out_file)

# Close-up mouth open view
cam_data.ortho_scale = 0.28
cam_obj.location.z = 1.532
out_mouth = os.path.join(render_dir, "06_mouth_closeup_jaw_open_pristine.png")
scene.render.filepath = out_mouth
bpy.ops.render.render(write_still=True)
print("Rendered pristine mouth close-up:", out_mouth)
