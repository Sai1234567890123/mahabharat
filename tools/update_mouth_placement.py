import bpy
import os
import math
from mathutils import Vector

blend_path = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
render_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check"
os.makedirs(render_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene

head = bpy.data.objects.get("KRISHNA_head")
t_up = bpy.data.objects.get("KRISHNA_teeth_upper")
t_low = bpy.data.objects.get("KRISHNA_teeth_lower")
tongue = bpy.data.objects.get("KRISHNA_tongue")
cavity = bpy.data.objects.get("KRISHNA_mouth_cavity")

# Center mouth objects on facial symmetry plane (X=0.0)
# and position them anatomically behind the lip contact line (lip surface is at Y = -0.1618, Z = 1.5320)
if t_up:
    t_up.location = Vector((0.0000, -0.1480, 1.5340))
if t_low:
    t_low.location = Vector((0.0000, -0.1470, 1.5280))
if tongue:
    tongue.location = Vector((0.0000, -0.1410, 1.5260))
if cavity:
    cavity.location = Vector((0.0000, -0.1360, 1.5300))
    cavity.scale = Vector((0.0180, 0.0100, 0.0080))

print("Centered mouth objects at X=0.0000 behind lips:")
for o in [t_up, t_low, tongue, cavity]:
    if o:
        print(f"  {o.name}: loc={o.location}, scale={o.scale}")

# Ensure clean Workbench shading setup
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.cavity_ridge_factor = 2.0
sh.cavity_valley_factor = 2.0
sh.show_shadows = True

# Assign colors
if head: head.color = (0.28, 0.44, 0.68, 1.0)
body = bpy.data.objects.get("KRISHNA_body")
if body: body.color = (0.28, 0.44, 0.68, 1.0)
feather = bpy.data.objects.get("KRISHNA_feather")
if feather: feather.color = (0.05, 0.55, 0.35, 1.0)
if t_up: t_up.color = (0.95, 0.95, 0.92, 1.0)
if t_low: t_low.color = (0.95, 0.95, 0.92, 1.0)
if tongue: tongue.color = (0.85, 0.28, 0.38, 1.0)
if cavity: cavity.color = (0.15, 0.03, 0.04, 1.0)

# Hide rig widgets
for o in bpy.data.objects:
    if o.name.startswith("WGT-"):
        o.hide_render = True
        o.hide_viewport = True

for c in bpy.data.collections:
    if "WGT" in c.name:
        c.hide_render = True
        c.hide_viewport = True

# Camera setup
cam_data = bpy.data.cameras.new("CheckCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 0.24
cam = bpy.data.objects.new("CheckCam", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.location = (0.0000, -0.65, 1.530)
cam.rotation_euler = (math.radians(90), 0.0, 0.0)

scene.render.resolution_x = 768
scene.render.resolution_y = 768

# Test 1: Closed mouth (Rest pose, jaw = 0.0)
if head and head.data.shape_keys:
    k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
    if k: k.value = 0.0
bpy.context.view_layer.update()

out_closed = os.path.join(render_dir, "01_mouth_closed_perfect.png")
scene.render.filepath = out_closed
bpy.ops.render.render(write_still=True)
print("Rendered:", out_closed)

# Test 2: Speech open (jaw = 0.6)
if head and head.data.shape_keys:
    k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
    if k: k.value = 0.6
bpy.context.view_layer.update()

out_open = os.path.join(render_dir, "02_mouth_open_speech_perfect.png")
scene.render.filepath = out_open
bpy.ops.render.render(write_still=True)
print("Rendered:", out_open)

# Reset jaw to 0.0 and save blend
if head and head.data.shape_keys:
    k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
    if k: k.value = 0.0
bpy.context.view_layer.update()

bpy.ops.wm.save_as_mainfile(filepath=blend_path)
print("Saved blend:", blend_path)
