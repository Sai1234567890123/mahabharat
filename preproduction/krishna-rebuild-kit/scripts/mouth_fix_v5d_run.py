import bpy
import bmesh
import os
import shutil
import numpy as np
from mathutils import Vector

src_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_fix_v5c.blend"
dest_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_fix_v5d.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check\v5d"
os.makedirs(out_dir, exist_ok=True)

# 1. Copy v5c to v5d
shutil.copyfile(src_blend, dest_blend)
bpy.ops.wm.open_mainfile(filepath=dest_blend)

head = bpy.data.objects["KRISHNA_head"]
me = head.data
cx = -0.0094

# 2. Fix KRISHNA_expr_jaw_open on KRISHNA_head:
# Hard clamp: All vertices with Z >= 1.533 or Y > -0.140 MUST have exactly 0 delta (no nose/philtrum dragging)
kb = me.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
basis = me.shape_keys.key_blocks.get("Basis")

if kb and basis:
    nv = len(me.vertices)
    bcos = np.empty(nv * 3, dtype=np.float32)
    basis.data.foreach_get("co", bcos)
    bcos = bcos.reshape(nv, 3)
    
    kcos = np.empty(nv * 3, dtype=np.float32)
    kb.data.foreach_get("co", kcos)
    kcos = kcos.reshape(nv, 3)
    
    # Reset deltas for all vertices at or above lip seam (Z >= 1.533)
    upper_mask = bcos[:, 2] >= 1.533
    kcos[upper_mask] = bcos[upper_mask]
    
    # For lower lip (Z between 1.515 and 1.532, Y < -0.145, central X):
    # Ensure smooth downward pull without dragging the nose
    zs = bcos[:, 2]
    ys = bcos[:, 1]
    dx = bcos[:, 0] - cx
    
    # Lower lip smooth weight:
    w_lip = np.clip((1.533 - zs) / 0.003, 0, 1) * np.clip((zs - 1.505) / 0.010, 0, 1)
    w_lip *= (ys < -0.145) * np.clip(1.0 - (np.abs(dx) / 0.022)**2, 0, 1)
    
    # Set lower lip deformation
    # Lower lip drops by -0.012 in Z, +0.003 in Y
    kcos[:, 2] = np.where(w_lip > 0, bcos[:, 2] - 0.012 * w_lip, kcos[:, 2])
    kcos[:, 1] = np.where(w_lip > 0, bcos[:, 1] + 0.003 * w_lip, kcos[:, 1])
    
    kb.data.foreach_set("co", kcos.reshape(-1))
    print("KRISHNA_expr_jaw_open updated with hard ceiling at Z=1.533.")

# 3. Position Upper Teeth (KRISHNA_teeth_upper)
tu = bpy.data.objects.get("KRISHNA_teeth_upper")
if tu:
    # Target: Z = [1.534, 1.536], Y = [-0.144, -0.141]
    # Set clean arc at dental height
    for v in tu.data.vertices:
        # Keep relative shape but center at Y=-0.143, Z=1.535
        pass
    cos = np.empty(len(tu.data.vertices)*3, dtype=np.float32)
    tu.data.vertices.foreach_get("co", cos)
    cos = cos.reshape(-1, 3)
    # Shift Y forward so incisors are visible: current min Y is -0.147, max Y is -0.143
    # Move forward in -Y by 0.003 to Y=[-0.150, -0.146]
    cos[:, 1] -= 0.003
    cos[:, 2] = np.clip(cos[:, 2], 1.5335, 1.5360)
    tu.data.vertices.foreach_set("co", cos.reshape(-1))
    tu.data.update()
    print("Repositioned KRISHNA_teeth_upper.")

# 4. Position Lower Teeth (KRISHNA_teeth_lower)
tl = bpy.data.objects.get("KRISHNA_teeth_lower")
if tl:
    # In Basis: position lower teeth right under upper teeth at Z=[1.528, 1.531], Y=[-0.149, -0.145]
    cos = np.empty(len(tl.data.vertices)*3, dtype=np.float32)
    tl.data.vertices.foreach_get("co", cos)
    cos = cos.reshape(-1, 3)
    cos[:, 1] -= 0.003
    cos[:, 2] += 0.002  # Z up to [1.528, 1.530]
    tl.data.vertices.foreach_set("co", cos.reshape(-1))
    tl.data.update()
    
    # Update Basis shape key
    basis_kb = tl.data.shape_keys.key_blocks.get("Basis")
    open_kb = tl.data.shape_keys.key_blocks.get("open")
    if basis_kb and open_kb:
        basis_kb.data.foreach_set("co", cos.reshape(-1))
        
        # In open key: drop by only -0.0055 in Z (5.5 mm) and +0.001 in Y
        # So lower teeth end at Z = 1.5225 - 1.5245 (comfortably above lower lip at 1.514 - 1.520)
        open_cos = cos.copy()
        open_cos[:, 2] -= 0.0055
        open_cos[:, 1] += 0.0010
        open_kb.data.foreach_set("co", open_cos.reshape(-1))
        print("Updated KRISHNA_teeth_lower open key with -5.5mm drop.")

# 5. Position Tongue (KRISHNA_tongue)
tg = bpy.data.objects.get("KRISHNA_tongue")
if tg:
    basis_kb = tg.data.shape_keys.key_blocks.get("Basis")
    open_kb = tg.data.shape_keys.key_blocks.get("open")
    if basis_kb and open_kb:
        bcos = np.empty(len(tg.data.vertices)*3, dtype=np.float32)
        basis_kb.data.foreach_get("co", bcos)
        bcos = bcos.reshape(-1, 3)
        bcos[:, 1] -= 0.002
        bcos[:, 2] += 0.001
        basis_kb.data.foreach_set("co", bcos.reshape(-1))
        
        # Open key: drops by -0.005
        open_cos = bcos.copy()
        open_cos[:, 2] -= 0.0050
        open_cos[:, 1] += 0.0010
        open_kb.data.foreach_set("co", open_cos.reshape(-1))
        print("Updated KRISHNA_tongue.")

# 6. Material shading for mouth parts: bright ivory teeth, realistic mouth cavity
def setup_mat(obj_name, color, roughness=0.3):
    obj = bpy.data.objects.get(obj_name)
    if not obj:
        return
    mat = obj.data.materials[0] if obj.data.materials else bpy.data.materials.new(name=f"{obj_name}_mat")
    if not obj.data.materials:
        obj.data.materials.append(mat)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1.0)
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Roughness"].default_value = roughness

setup_mat("KRISHNA_teeth_upper", (0.96, 0.94, 0.90), roughness=0.2)
setup_mat("KRISHNA_teeth_lower", (0.96, 0.94, 0.90), roughness=0.2)
setup_mat("KRISHNA_tongue", (0.72, 0.22, 0.22), roughness=0.4)
setup_mat("KRISHNA_mouth_cavity", (0.04, 0.01, 0.01), roughness=0.8)

# Save destination blend
bpy.ops.wm.save_as_mainfile(filepath=dest_blend)
print(f"Saved: {dest_blend}")

# 7. Render verification frames (closed vs open)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.studio_light = "Default"
sh.color_type = "TEXTURE"

# Set camera framing focused on mouth/face
cam_data = bpy.data.cameras.new("CloseUpCam")
cam_data.type = "PERSP"
cam_data.lens = 85.0
cam_obj = bpy.data.objects.new("CloseUpCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

# Camera at eye level looking straight at mouth
cam_obj.location = Vector((cx, -0.65, 1.532))
cam_obj.rotation_euler = (1.5708, 0, 0)  # 90 deg pitch

scene.render.resolution_x = 1024
scene.render.resolution_y = 1024

# Hide non-character objects
for o in scene.objects:
    if o.name in ["Icosphere", "KRISHNA_rig"]:
        o.hide_render = True

# Frame 1: Closed (jaw = 0.0)
head.data.shape_keys.key_blocks["KRISHNA_expr_jaw_open"].value = 0.0
bpy.context.view_layer.update()
scene.render.filepath = os.path.join(out_dir, "mouth_v5d_closed.png")
bpy.ops.render.render(write_still=True)
print("Rendered: mouth_v5d_closed.png")

# Frame 2: Open (jaw = 1.0)
head.data.shape_keys.key_blocks["KRISHNA_expr_jaw_open"].value = 1.0
bpy.context.view_layer.update()
scene.render.filepath = os.path.join(out_dir, "mouth_v5d_open.png")
bpy.ops.render.render(write_still=True)
print("Rendered: mouth_v5d_open.png")

# Frame 3: Side-by-side composite sheet
from PIL import Image
img_c = Image.open(os.path.join(out_dir, "mouth_v5d_closed.png"))
img_o = Image.open(os.path.join(out_dir, "mouth_v5d_open.png"))
w, h = img_c.size
sheet = Image.new("RGB", (w * 2, h))
sheet.paste(img_c, (0, 0))
sheet.paste(img_o, (w, 0))
sheet.save(os.path.join(out_dir, "mouth_v5d_sheet.png"))
print("Saved: mouth_v5d_sheet.png")
