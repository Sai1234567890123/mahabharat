import bpy
import os
import math
import numpy as np
import bmesh

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\05_polished.blend"
out_img = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\argon_renders\krishna_clean_seated.png"

bpy.ops.wm.open_mainfile(filepath=os.path.abspath(in_blend))

head = bpy.data.objects["KRISHNA_head"]
body = bpy.data.objects["KRISHNA_body"]
me = head.data
nv = len(me.vertices)

# 1. Lower head by 42mm and back by 8mm
DZ = -0.042
DY = 0.008

co = np.empty(nv * 3, dtype=np.float32)
(me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get("co", co)
co = co.reshape(nv, 3).astype(np.float64)

co[:, 1] += DY
co[:, 2] += DZ

# 2. Subtle jaw gonion + chin sculpt
xs, ys, zs = co[:, 0], co[:, 1], co[:, 2]
z_top = float(zs.max())
cx = float(np.median(xs[zs > z_top - 0.2]))
y_front = float(np.percentile(ys[zs > z_top - 0.3], 40))
front = ys < y_front
chin_z = z_top - 0.30 * 1.25 - 0.014 * 1.25 - 0.036
mouth_z = chin_z + 0.020 * 1.25
eye_z = z_top - 0.30 * 1.25 - 0.014 * 1.25 + 0.0883 * 1.25 - 0.036

disp = np.zeros_like(co)
for s in (-1, 1):
    w_gonion = np.exp(-(((xs - (cx + s * 0.046)) / 0.018)**2 + ((zs - (chin_z + 0.016)) / 0.016)**2)) * front
    disp[:, 0] += s * 0.0055 * w_gonion
    disp[:, 1] -= 0.0020 * w_gonion

w_chin = np.exp(-(((xs - cx) / 0.016)**2 + ((zs - (chin_z + 0.002)) / 0.012)**2)) * front
disp[:, 1] -= 0.0035 * w_chin
disp[:, 2] -= 0.0030 * w_chin

new_co = co + disp
me.vertices.foreach_set("co", new_co.astype(np.float32).reshape(-1))
if me.shape_keys:
    for kb in me.shape_keys.key_blocks:
        if kb.name == "Basis":
            kb.data.foreach_set("co", new_co.astype(np.float32).reshape(-1))
        else:
            kc = np.empty(nv * 3, dtype=np.float32)
            kb.data.foreach_get("co", kc)
            kc = kc.reshape(nv, 3).astype(np.float64)
            kc[:, 1] += DY
            kc[:, 2] += DZ
            kc += disp
            kb.data.foreach_set("co", kc.astype(np.float32).reshape(-1))

# 3. Delete inverted throat faces
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
to_del = []
for f in bm.faces:
    fz = sum(v.co.z for v in f.verts) / len(f.verts)
    fy = sum(v.co.y for v in f.verts) / len(f.verts)
    fx = sum(v.co.x for v in f.verts) / len(f.verts)
    if 1.39 < fz < 1.45 and -0.04 < fy < 0.01 and abs(fx - cx) < 0.025:
        if f.normal.y > 0.3:
            to_del.append(f)
if to_del:
    bmesh.ops.delete(bm, geom=to_del, context="FACES")
bm.to_mesh(me)
bm.free()
me.update()

# 4. Render Workbench Studio view
scn = bpy.context.scene
scn.render.engine = "BLENDER_WORKBENCH"
sh = scn.display.shading
sh.light = "STUDIO"
sh.studio_light = "Default"
sh.color_type = "TEXTURE"
sh.show_cavity = True
sh.cavity_type = "BOTH"

scn.world = scn.world or bpy.data.worlds.new("w")
scn.world.color = (0.08, 0.08, 0.10)

cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
scn.collection.objects.link(cam)
scn.camera = cam
cam_data.lens = 85.0
cam.location = (0, -1.05, 1.50)
cam.rotation_euler = (math.radians(88), 0, 0)
scn.render.resolution_x = 1024
scn.render.resolution_y = 1024
scn.render.filepath = out_img
bpy.ops.render.render(write_still=True)
print("Rendered clean seated model to", out_img)
