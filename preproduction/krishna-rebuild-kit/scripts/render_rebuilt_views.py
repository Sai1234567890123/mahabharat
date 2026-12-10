import os
import sys
import math
import bpy

in_blend = sys.argv[sys.argv.index("--") + 1]
out_dir = sys.argv[sys.argv.index("--") + 2]
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(in_blend))
scn = bpy.context.scene

# Hide armatures
for o in scn.objects:
    if o.type == "ARMATURE":
        o.hide_render = True

scn.render.engine = "BLENDER_WORKBENCH"
sh = scn.display.shading
sh.light = "STUDIO"
sh.studio_light = "Default"
sh.color_type = "TEXTURE"
sh.show_cavity = True
sh.cavity_type = "BOTH"
sh.cavity_ridge_factor = 1.5
sh.cavity_valley_factor = 1.5

scn.world = scn.world or bpy.data.worlds.new("w")
scn.world.color = (0.08, 0.08, 0.10)

cam_data = bpy.data.cameras.new("RenderCam")
cam_obj = bpy.data.objects.new("RenderCam", cam_data)
scn.collection.objects.link(cam_obj)
scn.camera = cam_obj

head = bpy.data.objects.get("KRISHNA_head")
hz = head.location.z if head else 1.52

# 1. Face close-up (1024x1024)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1024
cam_data.type = "PERSP"
cam_data.lens = 85.0
cam_obj.location = (0.0, -1.05, 1.52)
cam_obj.rotation_euler = (math.radians(88), 0, 0)
scn.render.filepath = os.path.join(out_dir, "rebuilt_face_closeup.png")
bpy.ops.render.render(write_still=True)
print("Rendered rebuilt_face_closeup.png", flush=True)

# 2. Three-quarter view (1024x1024)
cam_obj.location = (-0.55, -0.92, 1.54)
cam_obj.rotation_euler = (math.radians(88), 0, math.radians(-30))
scn.render.filepath = os.path.join(out_dir, "rebuilt_three_quarter.png")
bpy.ops.render.render(write_still=True)
print("Rendered rebuilt_three_quarter.png", flush=True)

# 3. Bust front (1024x1280)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1280
cam_obj.location = (0.0, -1.55, 1.42)
cam_obj.rotation_euler = (math.radians(88), 0, 0)
scn.render.filepath = os.path.join(out_dir, "rebuilt_bust_front.png")
bpy.ops.render.render(write_still=True)
print("Rendered rebuilt_bust_front.png", flush=True)

# 4. Full body front (1024x1600)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1600
cam_obj.location = (0.0, -2.95, 0.95)
cam_obj.rotation_euler = (math.radians(90), 0, 0)
scn.render.filepath = os.path.join(out_dir, "rebuilt_full_body.png")
bpy.ops.render.render(write_still=True)
print("Rendered rebuilt_full_body.png", flush=True)
