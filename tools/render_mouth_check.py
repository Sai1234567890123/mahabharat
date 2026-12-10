"""
Renders framed orthographic verification views of the mouth and head:
1. 01_mouth_closed.png (Closed mouth, rest pose)
2. 02_mouth_open_speech.png (Jaw open 0.4)
3. 03_mouth_open_full.png (Jaw open 0.8)
4. 04_head_full_bust.png (Full bust framing showing facial harmony)
"""

import os
import sys
import bpy
from mathutils import Vector

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check"
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=in_blend)
scene = bpy.context.scene

head = bpy.data.objects.get("KRISHNA_head")
cav = bpy.data.objects.get("KRISHNA_mouth_cavity")
teeth_up = bpy.data.objects.get("KRISHNA_teeth_upper")
teeth_lo = bpy.data.objects.get("KRISHNA_teeth_lower")
tongue = bpy.data.objects.get("KRISHNA_tongue")

# Setup clean workbench render
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.studio_light = 'Default'
sh.color_type = 'TEXTURE'
scene.render.resolution_x = 768
scene.render.resolution_y = 768

# Orthographic camera
cam_data = bpy.data.cameras.new("CheckCam")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 0.30  # Tight framing on mouth & chin
cam_obj = bpy.data.objects.new("CheckCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Center on mouth coordinates
cx = cav.location.x if cav else -0.0094
cz = cav.location.z if cav else 1.4855
cam_obj.location = Vector((cx, -0.80, cz))
cam_obj.rotation_euler = (1.570796, 0.0, 0.0) # 90 deg pointing +Y

def render_jaw(name, jaw_val, scale=0.30, z_shift=0.0):
    cam_data.ortho_scale = scale
    cam_obj.location.z = cz + z_shift
    if head and head.data.shape_keys:
        jaw_k = head.data.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
        if jaw_k:
            jaw_k.value = jaw_val
    bpy.context.view_layer.update()
    
    out_path = os.path.join(out_dir, name)
    scene.render.filepath = out_path
    bpy.ops.render.render(write_still=True)
    print(f"Rendered: {out_path}")

# 1. Closed mouth
render_jaw("01_mouth_closed.png", 0.0, scale=0.32)

# 2. Open 0.4 (speech)
render_jaw("02_mouth_open_speech.png", 0.4, scale=0.32)

# 3. Open 0.8 (full dialogue / laugh)
render_jaw("03_mouth_open_full.png", 0.8, scale=0.32)

# 4. Full face bust view
render_jaw("04_face_bust_open.png", 0.5, scale=0.75, z_shift=0.08)

print("ALL VERIFICATION RENDERS SAVED!")
