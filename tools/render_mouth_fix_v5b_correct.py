import bpy
import os
import sys
from mathutils import Vector

blend_file = r"C:\Users\dharm\AppData\Local\Temp\claude\C--Users-dharm-OneDrive-Desktop-claude-projects\94185024-0f53-413d-b4d2-6208b45777d2\scratchpad\mouth_fix_v5b.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions"
os.makedirs(out_dir, exist_ok=True)

print(f"Loading exact source file: {blend_file}")
bpy.ops.wm.open_mainfile(filepath=blend_file)
scene = bpy.context.scene

head = bpy.data.objects.get("KRISHNA_head")
cav = bpy.data.objects.get("KRISHNA_mouth_cavity")
teeth_up = bpy.data.objects.get("KRISHNA_teeth_upper")
teeth_lo = bpy.data.objects.get("KRISHNA_teeth_lower")
tongue = bpy.data.objects.get("KRISHNA_tongue")

# Measure directly from vertex coordinates (NOT bound_box)
def get_vert_bounds(obj):
    if not obj or not obj.data or not hasattr(obj.data, "vertices") or len(obj.data.vertices) == 0:
        return None
    zs = [(obj.matrix_world @ v.co).z for v in obj.data.vertices]
    ys = [(obj.matrix_world @ v.co).y for v in obj.data.vertices]
    xs = [(obj.matrix_world @ v.co).x for v in obj.data.vertices]
    return {
        "x": (min(xs), max(xs), (min(xs)+max(xs))/2.0),
        "y": (min(ys), max(ys), (min(ys)+max(ys))/2.0),
        "z": (min(zs), max(zs), (min(zs)+max(zs))/2.0),
    }

b_cav = get_vert_bounds(cav)
b_up = get_vert_bounds(teeth_up)
b_lo = get_vert_bounds(teeth_lo)
b_t = get_vert_bounds(tongue)

print("=== VERIFIED VERTEX BOUNDS FROM MESH DATA ===")
if b_cav:
    print(f"Cavity:      Z={b_cav['z'][2]:.4f} (min {b_cav['z'][0]:.4f}, max {b_cav['z'][1]:.4f}), X={b_cav['x'][2]:.4f}, Y={b_cav['y'][2]:.4f}")
if b_up:
    print(f"Upper Teeth: Z={b_up['z'][2]:.4f} (min {b_up['z'][0]:.4f}, max {b_up['z'][1]:.4f}), X={b_up['x'][2]:.4f}, Y={b_up['y'][2]:.4f}")
if b_lo:
    print(f"Lower Teeth: Z={b_lo['z'][2]:.4f} (min {b_lo['z'][0]:.4f}, max {b_lo['z'][1]:.4f}), X={b_lo['x'][2]:.4f}, Y={b_lo['y'][2]:.4f}")
if b_t:
    print(f"Tongue:      Z={b_t['z'][2]:.4f} (min {b_t['z'][0]:.4f}, max {b_t['z'][1]:.4f}), X={b_t['x'][2]:.4f}, Y={b_t['y'][2]:.4f}")

# Target focal center: exactly at the mouth parts!
mouth_target = Vector((-0.0094, -0.1513, 1.5320))

# Hide non-character objects and all armature/rigify widget objects
for o in bpy.data.objects:
    if o.name in ["Icosphere"] or o.name.startswith("WGT-") or o.name.startswith("rig_ui") or o.type == 'ARMATURE':
        o.hide_render = True
        o.hide_viewport = True

# Also hide armature collections
for c in bpy.data.collections:
    if "widget" in c.name.lower() or "wgt" in c.name.lower() or "not_exported" in c.name.lower():
        c.hide_render = True

# Setup Workbench Render with Clean Studio Lighting and Material/Texture shading
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.studio_light = 'Default'
sh.color_type = 'TEXTURE'
scene.render.resolution_x = 1024
scene.render.resolution_y = 1024
scene.render.image_settings.file_format = 'PNG'

# Create clean check camera
for c in list(bpy.data.cameras):
    bpy.data.cameras.remove(c)

cam_data = bpy.data.cameras.new("MouthCam")
cam_data.type = 'ORTHO'
cam_data.clip_start = 0.01
cam_data.clip_end = 20.0
cam_obj = bpy.data.objects.new("MouthCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Camera points along +Y facing the front of the face
cam_obj.rotation_euler = (1.5707963, 0.0, 0.0)

def render_view(filename, jaw_val, center_z=1.5320, ortho_scale=0.18):
    cam_data.ortho_scale = ortho_scale
    cam_obj.location = Vector((-0.0094, -0.80, center_z))
    
    if head and head.data.shape_keys:
        jaw_k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
        if jaw_k:
            jaw_k.value = jaw_val
    bpy.context.view_layer.update()
    
    out_p = os.path.join(out_dir, filename)
    scene.render.filepath = out_p
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {filename} -> {out_p} ({os.path.getsize(out_p)} bytes)")
    return out_p

# 1. Mouth close-up, jaw closed (jaw=0.0, focused at Z=1.5320)
render_view("mouth_fix_v5b_closeup_closed.png", 0.0, center_z=1.5320, ortho_scale=0.18)

# 2. Mouth close-up, jaw open (jaw=1.0, focused at Z=1.5320)
render_view("mouth_fix_v5b_closeup_open.png", 1.0, center_z=1.5320, ortho_scale=0.18)

# 3. Lower face (mouth + chin + cheeks), jaw closed
render_view("mouth_fix_v5b_face_closed.png", 0.0, center_z=1.5450, ortho_scale=0.38)

# 4. Lower face, jaw open
render_view("mouth_fix_v5b_face_open.png", 1.0, center_z=1.5450, ortho_scale=0.38)

print("\n=== RENDERING COMPLETE ===")
