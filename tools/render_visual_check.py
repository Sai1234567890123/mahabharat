import bpy
import bmesh
import os
import math

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check"
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=in_blend)
scene = bpy.context.scene

# 1. Hide all widget objects and rig bones from render
for o in bpy.data.objects:
    if o.name.startswith("WGT-"):
        o.hide_render = True
        o.hide_viewport = True

for c in bpy.data.collections:
    if "WGT" in c.name:
        c.hide_render = True
        c.hide_viewport = True

# Ensure character meshes are visible
head = bpy.data.objects.get("KRISHNA_head")
body = bpy.data.objects.get("KRISHNA_body")
feather = bpy.data.objects.get("KRISHNA_feather")
t_up = bpy.data.objects.get("KRISHNA_teeth_upper")
t_low = bpy.data.objects.get("KRISHNA_teeth_lower")
tongue = bpy.data.objects.get("KRISHNA_tongue")
cavity = bpy.data.objects.get("KRISHNA_mouth_cavity")

for obj in [head, body, feather, t_up, t_low, tongue, cavity]:
    if obj:
        obj.hide_render = False
        obj.hide_viewport = False

# Set distinct object colors for Workbench rendering
if head: head.color = (0.28, 0.44, 0.68, 1.0)
if body: body.color = (0.28, 0.44, 0.68, 1.0)
if feather: feather.color = (0.05, 0.55, 0.35, 1.0)
if t_up: t_up.color = (0.95, 0.95, 0.92, 1.0)
if t_low: t_low.color = (0.95, 0.95, 0.92, 1.0)
if tongue: tongue.color = (0.85, 0.28, 0.38, 1.0)
if cavity: cavity.color = (0.20, 0.04, 0.06, 1.0)

# Configure Workbench shading for crisp visual inspection
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.color_type = 'OBJECT'
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.cavity_ridge_factor = 2.0
sh.cavity_valley_factor = 2.0
sh.show_shadows = True

scene.render.resolution_x = 768
scene.render.resolution_y = 768

# Create cameras
# Cam 1: Front Bust
cam_bust_data = bpy.data.cameras.new("CamBust")
cam_bust_data.type = 'ORTHO'
cam_bust_data.ortho_scale = 0.65
cam_bust = bpy.data.objects.new("CamBust", cam_bust_data)
scene.collection.objects.link(cam_bust)
cam_bust.location = (-0.0094, -0.90, 1.60)
cam_bust.rotation_euler = (math.radians(90), 0.0, 0.0)

# Cam 2: Mouth Close-up
cam_mouth_data = bpy.data.cameras.new("CamMouth")
cam_mouth_data.type = 'ORTHO'
cam_mouth_data.ortho_scale = 0.22
cam_mouth = bpy.data.objects.new("CamMouth", cam_mouth_data)
scene.collection.objects.link(cam_mouth)
cam_mouth.location = (-0.0094, -0.60, 1.530)
cam_mouth.rotation_euler = (math.radians(90), 0.0, 0.0)

# Function to measure vertex Z heights
def measure_positions(jaw_val):
    if head and head.data.shape_keys:
        jaw_k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
        if jaw_k:
            jaw_k.value = jaw_val
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    
    res = {}
    for obj, name in [(t_up, "UpperTeeth"), (t_low, "LowerTeeth"), (tongue, "Tongue")]:
        if obj:
            eval_obj = obj.evaluated_get(dg)
            mesh = eval_obj.to_mesh()
            z_vals = [(eval_obj.matrix_world @ v.co).z for v in mesh.vertices]
            eval_obj.to_mesh_clear()
            res[name] = sum(z_vals) / len(z_vals)
    return res

print("\n--- MEASURING TEETH AND TONGUE DROP ---")
pos_0 = measure_positions(0.0)
print(f"Jaw 0.0 -> Upper: {pos_0.get('UpperTeeth', 0):.4f}m, Lower: {pos_0.get('LowerTeeth', 0):.4f}m, Tongue: {pos_0.get('Tongue', 0):.4f}m")

pos_half = measure_positions(0.6)
print(f"Jaw 0.6 -> Upper: {pos_half.get('UpperTeeth', 0):.4f}m, Lower: {pos_half.get('LowerTeeth', 0):.4f}m, Tongue: {pos_half.get('Tongue', 0):.4f}m")
drop_lower = (pos_0.get('LowerTeeth', 0) - pos_half.get('LowerTeeth', 0)) * 1000.0
drop_upper = (pos_0.get('UpperTeeth', 0) - pos_half.get('UpperTeeth', 0)) * 1000.0
print(f"Drop at jaw=0.6: Lower teeth dropped {drop_lower:.2f}mm, Upper teeth changed {drop_upper:.2f}mm\n")

# Render 1: Jaw closed (0.0) - Bust
measure_positions(0.0)
scene.camera = cam_bust
f1 = os.path.join(out_dir, "01_mouth_closed_fixed.png")
scene.render.filepath = f1
bpy.ops.render.render(write_still=True)
print("Rendered:", f1)

# Render 2: Jaw closed (0.0) - Mouth Close-up
scene.camera = cam_mouth
f1b = os.path.join(out_dir, "01b_mouth_closed_closeup.png")
scene.render.filepath = f1b
bpy.ops.render.render(write_still=True)
print("Rendered:", f1b)

# Render 3: Jaw speech open (0.6) - Bust
measure_positions(0.6)
scene.camera = cam_bust
f2 = os.path.join(out_dir, "02_mouth_open_speech_fixed.png")
scene.render.filepath = f2
bpy.ops.render.render(write_still=True)
print("Rendered:", f2)

# Render 4: Jaw speech open (0.6) - Mouth Close-up
scene.camera = cam_mouth
f2b = os.path.join(out_dir, "02b_mouth_open_speech_closeup.png")
scene.render.filepath = f2b
bpy.ops.render.render(write_still=True)
print("Rendered:", f2b)

# Render 5: Jaw full open (1.0) - Mouth Close-up
measure_positions(1.0)
scene.camera = cam_mouth
f3 = os.path.join(out_dir, "03_mouth_open_full_fixed.png")
scene.render.filepath = f3
bpy.ops.render.render(write_still=True)
print("Rendered:", f3)

# Reset jaw to 0.0 for rest pose
measure_positions(0.0)
bpy.ops.wm.save_as_mainfile(filepath=in_blend)
print("Reset jaw to 0.0 and saved blend successfully.")
