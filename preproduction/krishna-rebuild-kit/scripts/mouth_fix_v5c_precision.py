import bpy, bmesh, os, sys
import numpy as np
from mathutils import Vector

src_blend = r"C:\Users\dharm\AppData\Local\Temp\claude\C--Users-dharm-OneDrive-Desktop-claude-projects\94185024-0f53-413d-b4d2-6208b45777d2\scratchpad\mouth_fix_v5b.blend"
dest_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_fix_v5c.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\mouth_v5c_test"
os.makedirs(out_dir, exist_ok=True)

# 1. Open fresh mouth_fix_v5b.blend
bpy.ops.wm.open_mainfile(filepath=src_blend)

head = bpy.data.objects["KRISHNA_head"]
me = head.data
cx = -0.0094

# 2. Rebuild Lip Seam on KRISHNA_head:
# Find bridging faces between upper lip (Z > 1.533) and lower lip (Z < 1.531)
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()

seam_faces = []
for f in bm.faces:
    cz = sum(v.co.z for v in f.verts) / len(f.verts)
    cy = sum(v.co.y for v in f.verts) / len(f.verts)
    cxf = sum(v.co.x for v in f.verts) / len(f.verts)
    # The seam line is at Z = 1.5315 to 1.5335, Y < -0.150, abs(x - cx) < 0.018
    if 1.5315 <= cz <= 1.5335 and cy < -0.150 and abs(cxf - cx) < 0.018:
        seam_faces.append(f)

print(f"Deleting {len(seam_faces)} bridging mouth seam faces...")
bmesh.ops.delete(bm, geom=seam_faces, context="FACES_ONLY")
bm.to_mesh(me)
bm.free()
me.update()

# 3. Update KRISHNA_expr_jaw_open shape key on KRISHNA_head:
# Lower lip (Z in [1.515..1.533], Y < -0.145) drops with the jaw!
kb = me.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
if kb:
    nv = len(me.vertices)
    vcos = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", vcos)
    vcos = vcos.reshape(nv, 3)
    
    kcos = np.empty(nv * 3, dtype=np.float32)
    kb.data.foreach_get("co", kcos)
    kcos = kcos.reshape(nv, 3)
    
    dx = vcos[:, 0] - cx
    zs = vcos[:, 2]
    ys = vcos[:, 1]
    
    # Weight for lower lip: 
    # Peak at Z = 1.531 (just below the cut seam), 0 at Z >= 1.5335 (upper lip stays stationary)
    # Smoothly blending down into chin drop at Z = 1.510
    w_lip = np.clip((1.5335 - zs) / 0.003, 0, 1) * np.clip((zs - 1.505) / 0.010, 0, 1)
    w_lip *= (ys < -0.145) * np.clip(1.0 - (np.abs(dx) / 0.022)**2, 0, 1)
    
    # Lower lip drops by 1.1 cm (-0.011) and pulls back by 0.25 cm (+0.0025)
    kcos[:, 2] -= 0.011 * w_lip
    kcos[:, 1] += 0.0025 * w_lip
    
    kb.data.foreach_set("co", kcos.reshape(-1))
    print("KRISHNA_expr_jaw_open updated on head.")

# 4. Correctly reposition and scale mouth interior objects:
# Cavity, Upper Teeth, Lower Teeth, Tongue
# Remove outdated old shape keys and rebuild clean, correctly positioned geometry and shape keys

def setup_mouth_part(obj_name, create_func):
    old_obj = bpy.data.objects.get(obj_name)
    if old_obj:
        # Keep materials
        mats = list(old_obj.data.materials)
        bpy.data.objects.remove(old_obj, do_unlink=True)
    return create_func(mats)

# Upper Teeth: fixed dental arch at Z = 1.534, Y = -0.145
def make_upper_teeth(mats):
    m = bpy.data.meshes.new("KRISHNA_teeth_upper_mesh")
    bm = bmesh.new()
    # Create dental arch with 12 curved segments
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new("KRISHNA_teeth_upper", m)
    bpy.context.scene.collection.objects.link(ob)
    
    # Curvature for anatomical dental arch
    # Dimensions: width = 0.034 (scale.x=0.017), depth=0.008, height=0.0045 (scale.z=0.00225)
    # Shape vertices:
    nv = len(m.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    m.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    co[:, 0] *= 0.017  # X width ~ 34mm
    co[:, 1] *= 0.004  # Y thickness ~ 8mm
    co[:, 1] += 0.004 * (co[:, 0] / 0.017)**2  # Arch curvature
    co[:, 2] *= 0.0022  # Z height ~ 4.4mm
    
    # Position: cx = -0.0094, Y = -0.146, Z = 1.5340
    co[:, 0] += cx
    co[:, 1] += -0.1460
    co[:, 2] += 1.5340
    m.vertices.foreach_set("co", co.reshape(-1))
    m.update()
    
    # Material
    mat = bpy.data.materials.new("KRISHNA_teeth_mat")
    mat.diffuse_color = (0.95, 0.94, 0.90, 1.0)
    ob.data.materials.append(mat)
    return ob

# Lower Teeth: drops with jaw from Z = 1.527 to Z = 1.516
def make_lower_teeth(mats):
    m = bpy.data.meshes.new("KRISHNA_teeth_lower_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new("KRISHNA_teeth_lower", m)
    bpy.context.scene.collection.objects.link(ob)
    
    nv = len(m.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    m.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    co[:, 0] *= 0.016  # X width ~ 32mm
    co[:, 1] *= 0.004
    co[:, 1] += 0.004 * (co[:, 0] / 0.016)**2
    co[:, 2] *= 0.0022
    
    co[:, 0] += cx
    co[:, 1] += -0.1460
    co[:, 2] += 1.5270
    m.vertices.foreach_set("co", co.reshape(-1))
    m.update()
    
    mat = bpy.data.materials.get("KRISHNA_teeth_mat") or bpy.data.materials.new("KRISHNA_teeth_mat")
    ob.data.materials.append(mat)
    
    # Shape keys: Basis and open
    ob.shape_key_add(name="Basis", from_mix=False)
    open_key = ob.shape_key_add(name="open", from_mix=False)
    
    co_open = co.copy()
    co_open[:, 2] -= 0.011  # Drops by 1.1 cm with jaw
    co_open[:, 1] += 0.003  # Pulls slightly back with jaw
    open_key.data.foreach_set("co", co_open.reshape(-1))
    open_key.value = 0.0
    
    # Driver
    fc = open_key.driver_add("value")
    drv = fc.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "jaw"
    var.type = "SINGLE_PROP"
    var.targets[0].id_type = "KEY"
    var.targets[0].id = head.data.shape_keys
    var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
    drv.expression = "jaw"
    return ob

# Tongue: sits on floor of mouth, drops with jaw
def make_tongue(mats):
    m = bpy.data.meshes.new("KRISHNA_tongue_mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new("KRISHNA_tongue", m)
    bpy.context.scene.collection.objects.link(ob)
    
    nv = len(m.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    m.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    co[:, 0] *= 0.013  # Width ~ 26mm
    co[:, 1] *= 0.012  # Length ~ 24mm
    co[:, 2] *= 0.003  # Thickness ~ 6mm
    
    # Centered at cx = -0.0094, Y = -0.138, Z = 1.5230
    co[:, 0] += cx
    co[:, 1] += -0.1380
    co[:, 2] += 1.5230
    m.vertices.foreach_set("co", co.reshape(-1))
    m.update()
    
    mat = bpy.data.materials.new("KRISHNA_tongue_mat")
    mat.diffuse_color = (0.75, 0.22, 0.22, 1.0)
    ob.data.materials.append(mat)
    
    ob.shape_key_add(name="Basis", from_mix=False)
    open_key = ob.shape_key_add(name="open", from_mix=False)
    
    co_open = co.copy()
    co_open[:, 2] -= 0.009  # Drops by 9mm with jaw
    co_open[:, 1] += 0.002
    open_key.data.foreach_set("co", co_open.reshape(-1))
    open_key.value = 0.0
    
    fc = open_key.driver_add("value")
    drv = fc.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "jaw"
    var.type = "SINGLE_PROP"
    var.targets[0].id_type = "KEY"
    var.targets[0].id = head.data.shape_keys
    var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
    drv.expression = "jaw"
    return ob

# Mouth Cavity: dark interior cavity behind lips
def make_cavity(mats):
    m = bpy.data.meshes.new("KRISHNA_mouth_cavity_mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bm.to_mesh(m)
    bm.free()
    ob = bpy.data.objects.new("KRISHNA_mouth_cavity", m)
    bpy.context.scene.collection.objects.link(ob)
    
    nv = len(m.vertices)
    co = np.empty(nv * 3, dtype=np.float32)
    m.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3)
    co[:, 0] *= 0.022  # Width ~ 44mm
    co[:, 1] *= 0.015  # Depth ~ 30mm
    co[:, 2] *= 0.010  # Height ~ 20mm
    
    # Placed behind lips: cx = -0.0094, Y = -0.133, Z = 1.530
    # Front is at Y = -0.133 - 0.015 = -0.148 (comfortably behind lips at -0.155)
    # Z spans 1.520 to 1.540
    co[:, 0] += cx
    co[:, 1] += -0.1330
    co[:, 2] += 1.5300
    m.vertices.foreach_set("co", co.reshape(-1))
    m.update()
    
    mat = bpy.data.materials.new("KRISHNA_cavity_mat")
    mat.diffuse_color = (0.04, 0.01, 0.01, 1.0)
    ob.data.materials.append(mat)
    
    ob.shape_key_add(name="Basis", from_mix=False)
    open_key = ob.shape_key_add(name="open", from_mix=False)
    
    co_open = co.copy()
    # Bottom half drops down with the jaw
    bottom_mask = co_open[:, 2] < 1.530
    co_open[bottom_mask, 2] -= 0.012
    co_open[bottom_mask, 1] += 0.003
    open_key.data.foreach_set("co", co_open.reshape(-1))
    open_key.value = 0.0
    
    fc = open_key.driver_add("value")
    drv = fc.driver
    drv.type = "SCRIPTED"
    var = drv.variables.new()
    var.name = "jaw"
    var.type = "SINGLE_PROP"
    var.targets[0].id_type = "KEY"
    var.targets[0].id = head.data.shape_keys
    var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
    drv.expression = "jaw"
    return ob

# Build all 4 objects
teeth_up = setup_mouth_part("KRISHNA_teeth_upper", make_upper_teeth)
teeth_lo = setup_mouth_part("KRISHNA_teeth_lower", make_lower_teeth)
tongue = setup_mouth_part("KRISHNA_tongue", make_tongue)
cavity = setup_mouth_part("KRISHNA_mouth_cavity", make_cavity)
print("All 4 mouth objects rebuilt, properly positioned, and driven.")

# Save to destination blend
bpy.ops.wm.save_as_mainfile(filepath=dest_blend)
# Also copy to scratchpad
import shutil
scratchpad_blend = r"C:\Users\dharm\AppData\Local\Temp\claude\C--Users-dharm-OneDrive-Desktop-claude-projects\94185024-0f53-413d-b4d2-6208b45777d2\scratchpad\mouth_fix_v5c.blend"
shutil.copy(dest_blend, scratchpad_blend)
print("Saved blend files.")

# 5. Render closed (0.0) and open (1.0)
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        o.hide_render = True
for n in ["Icosphere", "KRISHNA_body", "KRISHNA_feather"]:
    if n in bpy.data.objects:
        bpy.data.objects[n].hide_render = True
for c in bpy.data.collections:
    if c.name.startswith("WGT"):
        c.hide_render = True

scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "FLAT"
sh.color_type = "TEXTURE"
scene.render.resolution_x = 900
scene.render.resolution_y = 900
scene.world = scene.world or bpy.data.worlds.new("w")
scene.world.color = (0.6, 0.6, 0.6)

cam = scene.camera
if cam is None:
    cd = bpy.data.cameras.new("c")
    cd.type = "ORTHO"
    cam = bpy.data.objects.new("c", cd)
    scene.collection.objects.link(cam)
    scene.camera = cam

cam.data.ortho_scale = 0.12
cam.location = Vector((cx, -0.75, 1.530))
cam.rotation_euler = (1.5708, 0, 0)

for jaw, name in [(0.0, "mouth_v5c_closed"), (1.0, "mouth_v5c_open")]:
    head.data.shape_keys.key_blocks["KRISHNA_expr_jaw_open"].value = jaw
    # Set teeth/tongue/cavity open shape keys explicitly as well for workbench render
    teeth_lo.data.shape_keys.key_blocks["open"].value = jaw
    tongue.data.shape_keys.key_blocks["open"].value = jaw
    cavity.data.shape_keys.key_blocks["open"].value = jaw
    
    bpy.context.view_layer.update()
    scene.frame_set(scene.frame_current)
    
    fpath = os.path.join(out_dir, f"{name}.png")
    scene.render.filepath = fpath
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", fpath)
