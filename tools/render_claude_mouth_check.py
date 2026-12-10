import bpy
import os
import sys
import numpy as np
from mathutils import Vector

blend_path = r"C:\Users\dharm\AppData\Local\Temp\claude\C--Users-dharm-OneDrive-Desktop-claude-projects\94185024-0f53-413d-b4d2-6208b45777d2\scratchpad\mouth_fix_v5b.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions"
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=blend_path)
scene = bpy.context.scene

head = bpy.data.objects.get("KRISHNA_head")
cav = bpy.data.objects.get("KRISHNA_mouth_cavity")
teeth_up = bpy.data.objects.get("KRISHNA_teeth_upper")
teeth_lo = bpy.data.objects.get("KRISHNA_teeth_lower")
tongue = bpy.data.objects.get("KRISHNA_tongue")

# Print bounding boxes
for name, obj in [("head", head), ("cavity", cav), ("teeth_up", teeth_up), ("teeth_lo", teeth_lo), ("tongue", tongue)]:
    if obj:
        bbox = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
        min_c = Vector((min(p.x for p in bbox), min(p.y for p in bbox), min(p.z for p in bbox)))
        max_c = Vector((max(p.x for p in bbox), max(p.y for p in bbox), max(p.z for p in bbox)))
        print(f"[{name}] min={min_c}, max={max_c}, center={(min_c+max_c)/2}")

# Hide icosphere or extra debug meshes if present
ico = bpy.data.objects.get("Icosphere")
if ico:
    ico.hide_render = True
    ico.hide_viewport = True

# Hide any Rigify widget objects (usually named WGT-*)
for o in bpy.data.objects:
    if o.name.startswith("WGT-") or o.name.startswith("rig_ui"):
        o.hide_render = True
        o.hide_viewport = True

# Clean render settings
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.studio_light = 'Default'
sh.color_type = 'TEXTURE'
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.image_settings.file_format = 'PNG'

# Remove existing cameras or create dedicated check camera
for c in list(bpy.data.cameras):
    bpy.data.cameras.remove(c)

# Calculate mouth center
if cav:
    bbox = [cav.matrix_world @ Vector(corner) for corner in cav.bound_box]
    mouth_center = sum(bbox, Vector()) / 8.0
else:
    mouth_center = Vector((0.0, -0.15, 1.53))

print(f"Mouth focal center: {mouth_center}")

# 1. Close-up Camera on Lips & Mouth
cam_data = bpy.data.cameras.new("CheckCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 0.28  # Close-up on mouth and chin
cam_data.clip_start = 0.01
cam_data.clip_end = 10.0
cam_obj = bpy.data.objects.new("CheckCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Position in front of face (facing -Y toward +Y, or +Y toward -Y)
# Check face normal / orientation from bbox: Y is negative forward (-Y is front of face)
cam_obj.location = Vector((mouth_center.x, mouth_center.y - 1.0, mouth_center.z))
cam_obj.rotation_euler = (1.5707963, 0.0, 0.0) # Pointing along +Y into the face

# Function to render state
def do_render(filename, jaw_val, ortho_s=0.28, z_off=0.0):
    cam_data.ortho_scale = ortho_s
    cam_obj.location.z = mouth_center.z + z_off
    if head and head.data.shape_keys:
        jaw_k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
        if jaw_k:
            jaw_k.value = jaw_val
            print(f"Set KRISHNA_expr_jaw_open = {jaw_val}")
    bpy.context.view_layer.update()
    
    out_path = os.path.join(out_dir, filename)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_path} ({os.path.getsize(out_path)} bytes)")
    return out_path

# Render 1: Jaw closed close-up
p1 = do_render("mouth_fix_v5b_jaw_closed.png", 0.0, ortho_s=0.28)

# Render 2: Jaw open 1.0 close-up
p2 = do_render("mouth_fix_v5b_jaw_open.png", 1.0, ortho_s=0.28)

# Render 3: Full face view jaw closed
p3 = do_render("mouth_fix_v5b_full_face_closed.png", 0.0, ortho_s=0.65, z_off=0.08)

# Render 4: Full face view jaw open
p4 = do_render("mouth_fix_v5b_full_face_open.png", 1.0, ortho_s=0.65, z_off=0.08)

print("ALL CHECKS RENDERED SUCCESSFULLY!")
