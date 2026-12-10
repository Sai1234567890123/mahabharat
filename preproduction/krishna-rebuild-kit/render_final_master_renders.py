import os
import sys
import math
import bpy

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\argon_17b_static.blend"
out_dir  = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\final_master_renders"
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
sh.cavity_ridge_factor = 1.4
sh.cavity_valley_factor = 1.4

scn.world = scn.world or bpy.data.worlds.new("w")
scn.world.color = (0.07, 0.07, 0.09)

cam_data = bpy.data.cameras.new("RenderCam")
cam_obj = bpy.data.objects.new("RenderCam", cam_data)
scn.collection.objects.link(cam_obj)
scn.camera = cam_obj

# Camera positions for newly seated athletic head
cam_data.type = "PERSP"
cam_data.lens = 85.0

# 1. Face close-up (1024x1024)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1024
cam_obj.location = (0.0, -1.05, 1.48)
cam_obj.rotation_euler = (math.radians(88), 0, 0)
scn.render.filepath = os.path.join(out_dir, "master_face_closeup.png")
bpy.ops.render.render(write_still=True)
print("Rendered master_face_closeup.png", flush=True)

# 2. Three-quarter view (1024x1024)
cam_obj.location = (-0.55, -0.92, 1.50)
cam_obj.rotation_euler = (math.radians(88), 0, math.radians(-30))
scn.render.filepath = os.path.join(out_dir, "master_three_quarter.png")
bpy.ops.render.render(write_still=True)
print("Rendered master_three_quarter.png", flush=True)

# 3. Bust front (1024x1280)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1280
cam_obj.location = (0.0, -1.55, 1.38)
cam_obj.rotation_euler = (math.radians(88), 0, 0)
scn.render.filepath = os.path.join(out_dir, "master_bust_front.png")
bpy.ops.render.render(write_still=True)
print("Rendered master_bust_front.png", flush=True)

# 4. Full body front (1024x1600)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1600
cam_obj.location = (0.0, -2.95, 0.95)
cam_obj.rotation_euler = (math.radians(90), 0, 0)
scn.render.filepath = os.path.join(out_dir, "master_full_body.png")
bpy.ops.render.render(write_still=True)
print("Rendered master_full_body.png", flush=True)

# 5. Posed test render
rig = bpy.data.objects.get("KRISHNA_rig")
if rig:
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="POSE")
    pb = rig.pose.bones
    if "upper_arm_fk.L" in pb:
        pb["upper_arm_fk.L"].rotation_mode = "XYZ"
        pb["upper_arm_fk.L"].rotation_euler = (0, math.radians(-75), 0)
    if "upper_arm_fk.R" in pb:
        pb["upper_arm_fk.R"].rotation_mode = "XYZ"
        pb["upper_arm_fk.R"].rotation_euler = (math.radians(-65), 0, 0)
    if "forearm_fk.R" in pb:
        pb["forearm_fk.R"].rotation_mode = "XYZ"
        pb["forearm_fk.R"].rotation_euler = (math.radians(-55), 0, 0)
    if "head" in pb:
        pb["head"].rotation_mode = "XYZ"
        pb["head"].rotation_euler = (0, 0, math.radians(25))
    scn.frame_set(scn.frame_current)
    scn.render.filepath = os.path.join(out_dir, "master_rig_pose.png")
    bpy.ops.render.render(write_still=True)
    print("Rendered master_rig_pose.png", flush=True)

print("ALL FINAL MASTER RENDERS COMPLETED!")
