"""
Apply Mouth Alignment & Widget Hide Fix:
1. Re-anchors mouth cavity, upper teeth, lower teeth, and tongue to true lip line (Z=1.532, Y=-0.158).
2. Sets upper teeth fixed behind upper lip.
3. Sets lower teeth and tongue with shape-key drop driven by KRISHNA_expr_jaw_open.
4. Hides all Rigify WGT-* widget objects and WGTS collection from rendering (removes vertical grey bar).
5. Exports corrected master GLB (57 MB) and renders visual verification views.
"""

import os
import sys
import bpy
import bmesh
import numpy as np
from mathutils import Vector

in_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
out_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\v5_04_rigged.blend"
out_glb = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\krishna_v5_master_rigged.glb"
render_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_check"
os.makedirs(render_dir, exist_ok=True)

print("Opening blend file:", in_blend)
bpy.ops.wm.open_mainfile(filepath=in_blend)

head = bpy.data.objects.get("KRISHNA_head")
rig = bpy.data.objects.get("KRISHNA_rig")

if not head or not rig:
    print("ERROR: KRISHNA_head or KRISHNA_rig not found!")
    sys.exit(1)

# ==============================================================================
# 1. HIDE RIGIFY WIDGETS FROM RENDER (ELIMINATE VERTICAL GREY BAR)
# ==============================================================================
print("Hiding Rigify widget objects from render...")
hidden_wgts = 0
for o in bpy.data.objects:
    if o.name.startswith("WGT-"):
        o.hide_render = True
        o.hide_viewport = True
        hidden_wgts += 1

for c in bpy.data.collections:
    if "WGT" in c.name or "rig" in c.name.lower():
        c.hide_render = True
        c.hide_viewport = True
print(f"  Hidden {hidden_wgts} Rigify widget objects from render.")

# ==============================================================================
# 2. RE-ANCHOR ORAL CAVITY, TEETH ARCHES & TONGUE
# ==============================================================================
print("Re-anchoring mouth cavity, teeth arches, and tongue...")
cx = -0.0094
cy = -0.1580
cz = 1.5320  # Verified lip contact line

# Remove old mouth objects
for name in ["KRISHNA_mouth_cavity", "KRISHNA_teeth_upper", "KRISHNA_teeth_lower", "KRISHNA_tongue"]:
    ob = bpy.data.objects.get(name)
    if ob:
        bpy.data.objects.remove(ob, do_unlink=True)

# A. Dark Oral Cavity Backdrop
cav_mesh = bpy.data.meshes.new("KRISHNA_mouth_cavity_mesh")
bm_c = bmesh.new()
bmesh.ops.create_uvsphere(bm_c, u_segments=16, v_segments=8, radius=1.0)
bm_c.to_mesh(cav_mesh)
bm_c.free()
cav_obj = bpy.data.objects.new("KRISHNA_mouth_cavity", cav_mesh)
bpy.context.scene.collection.objects.link(cav_obj)
cav_obj.location = Vector((cx, cy + 0.012, cz))
cav_obj.scale = Vector((0.022, 0.014, 0.010))

mat_cav = bpy.data.materials.new("KRISHNA_mouth_cavity_mat")
mat_cav.use_nodes = True
bsdf_cav = mat_cav.node_tree.nodes.get("Principled BSDF")
if bsdf_cav:
    bsdf_cav.inputs["Base Color"].default_value = (0.05, 0.015, 0.015, 1.0)
    bsdf_cav.inputs["Roughness"].default_value = 0.85
cav_obj.data.materials.append(mat_cav)

# Cavity jaw open driver
cav_obj.shape_key_add(name="Basis", from_mix=False)
cav_open = cav_obj.shape_key_add(name="open", from_mix=False)
ncv = len(cav_mesh.vertices)
c_arr = np.empty(ncv * 3, dtype=np.float32)
cav_mesh.vertices.foreach_get("co", c_arr)
c_arr = c_arr.reshape(ncv, 3)
c_arr[:, 2] *= 1.8  # Expand vertical opening with jaw
c_arr[:, 2] -= 0.005 # Drop bottom
cav_open.data.foreach_set("co", c_arr.reshape(-1))
cav_open.value = 0.0

drv_c = cav_open.driver_add("value").driver
drv_c.type = "SCRIPTED"
var_c = drv_c.variables.new()
var_c.name = "jaw"
var_c.type = "SINGLE_PROP"
var_c.targets[0].id_type = "KEY"
var_c.targets[0].id = head.data.shape_keys
var_c.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
drv_c.expression = "jaw"

# B. Upper and Lower Dental Arches
def build_arch(name, is_lower=False):
    mesh = bpy.data.meshes.new(name + "_mesh")
    bm = bmesh.new()
    n_teeth = 6
    arch_w = 0.020
    arch_d = 0.008
    tooth_w = 0.0032
    tooth_h = 0.0042
    tooth_d = 0.0020

    for i in range(n_teeth):
        t = (i - (n_teeth - 1) / 2.0) / ((n_teeth - 1) / 2.0)  # -1 to +1
        tx = t * (arch_w / 2.0)
        ty = (t ** 2) * arch_d
        cube = bmesh.ops.create_cube(bm, size=1.0)
        verts = cube['verts']
        bmesh.ops.scale(bm, vec=Vector((tooth_w, tooth_d, tooth_h)), verts=verts)
        bmesh.ops.translate(bm, vec=Vector((tx, ty, 0.0)), verts=verts)

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)

    # Upper arch fixed at Z = 1.535 (tucked behind upper lip)
    # Lower arch sits at Z = 1.528 when closed, drops with jawOpen
    z_pos = cz - 0.004 if is_lower else cz + 0.003
    y_pos = cy + 0.002 if is_lower else cy + 0.001
    obj.location = Vector((cx, y_pos, z_pos))

    mat = bpy.data.materials.new(name + "_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.91, 0.89, 0.82, 1.0) # Natural ivory
        bsdf.inputs["Roughness"].default_value = 0.25
    obj.data.materials.append(mat)

    if is_lower:
        # Lower teeth drop with jaw
        obj.shape_key_add(name="Basis", from_mix=False)
        k_open = obj.shape_key_add(name="open", from_mix=False)
        
        # 12mm downward drop on full jaw open
        nt = len(mesh.vertices)
        tc = np.empty(nt * 3, dtype=np.float32)
        mesh.vertices.foreach_get("co", tc)
        tc = tc.reshape(nt, 3)
        tc[:, 2] -= 0.012 # 12mm drop
        tc[:, 1] += 0.003 # slight backward arc
        k_open.data.foreach_set("co", tc.reshape(-1))
        k_open.value = 0.0

        drv = k_open.driver_add("value").driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "jaw"
        var.type = "SINGLE_PROP"
        var.targets[0].id_type = "KEY"
        var.targets[0].id = head.data.shape_keys
        var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
        drv.expression = "jaw"

    return obj

teeth_up = build_arch("KRISHNA_teeth_upper", is_lower=False)
teeth_lo = build_arch("KRISHNA_teeth_lower", is_lower=True)

# C. Anatomical Tongue
t_mesh = bpy.data.meshes.new("KRISHNA_tongue_mesh")
bm_t = bmesh.new()
bmesh.ops.create_uvsphere(bm_t, u_segments=16, v_segments=8, radius=1.0)
bm_t.to_mesh(t_mesh)
bm_t.free()

tongue = bpy.data.objects.new("KRISHNA_tongue", t_mesh)
bpy.context.scene.collection.objects.link(tongue)
tongue.location = Vector((cx, cy + 0.008, cz - 0.006))
tongue.scale = Vector((0.009, 0.012, 0.0035))

mat_t = bpy.data.materials.new("KRISHNA_tongue_mat")
mat_t.use_nodes = True
bsdf_t = mat_t.node_tree.nodes.get("Principled BSDF")
if bsdf_t:
    bsdf_t.inputs["Base Color"].default_value = (0.68, 0.18, 0.20, 1.0) # Lingual mucosa
    bsdf_t.inputs["Roughness"].default_value = 0.30
tongue.data.materials.append(mat_t)

# Tongue jaw drop driver
tongue.shape_key_add(name="Basis", from_mix=False)
t_open = tongue.shape_key_add(name="open", from_mix=False)
nt_v = len(t_mesh.vertices)
tc_arr = np.empty(nt_v * 3, dtype=np.float32)
t_mesh.vertices.foreach_get("co", tc_arr)
tc_arr = tc_arr.reshape(nt_v, 3)
tc_arr[:, 2] -= 0.009 # 9mm drop
tc_arr[:, 1] += 0.002
t_open.data.foreach_set("co", tc_arr.reshape(-1))
t_open.value = 0.0

drv_t = t_open.driver_add("value").driver
drv_t.type = "SCRIPTED"
var_t = drv_t.variables.new()
var_t.name = "jaw"
var_t.type = "SINGLE_PROP"
var_t.targets[0].id_type = "KEY"
var_t.targets[0].id = head.data.shape_keys
var_t.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
drv_t.expression = "jaw"

# ==============================================================================
# 3. PARENT & SKIN MOUTH OBJECTS 1.0 TO DEF-spine.006
# ==============================================================================
print("Rigging mouth parts to DEF-spine.006...")
HEAD_BONE = "DEF-spine.006"
for ob in [cav_obj, teeth_up, teeth_lo, tongue]:
    ob.vertex_groups.clear()
    vg = ob.vertex_groups.new(name=HEAD_BONE)
    vg.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    
    for m in list(ob.modifiers):
        if m.type == 'ARMATURE':
            ob.modifiers.remove(m)
    m = ob.modifiers.new("Armature", "ARMATURE")
    m.object = rig
    m.use_vertex_groups = True
    ob.parent = rig

# ==============================================================================
# 4. VERIFY TEETH DROP & RECORD COORDINATES
# ==============================================================================
print("\n--- TEETH DROP VERIFICATION ---")
jaw_k = head.data.shape_keys.key_blocks["KRISHNA_expr_jaw_open"]

def measure_z(jaw_val):
    jaw_k.value = jaw_val
    bpy.context.view_layer.update()
    
    # Upper teeth (fixed)
    u_eval = teeth_up.evaluated_get(bpy.context.evaluated_depsgraph_get())
    u_mesh = u_eval.to_mesh()
    u_z = [v.co.z for v in u_mesh.vertices]
    u_eval.to_mesh_clear()
    
    # Lower teeth (drops)
    l_eval = teeth_lo.evaluated_get(bpy.context.evaluated_depsgraph_get())
    l_mesh = l_eval.to_mesh()
    l_z = [v.co.z for v in l_mesh.vertices]
    l_eval.to_mesh_clear()
    
    # Tongue (drops)
    t_eval = tongue.evaluated_get(bpy.context.evaluated_depsgraph_get())
    t_mesh = t_eval.to_mesh()
    t_z = [v.co.z for v in t_mesh.vertices]
    t_eval.to_mesh_clear()
    
    u_mean = teeth_up.location.z + sum(u_z)/len(u_z)
    l_mean = teeth_lo.location.z + sum(l_z)/len(l_z)
    t_mean = tongue.location.z + sum(t_z)/len(t_z)
    return u_mean, l_mean, t_mean

u0, l0, t0 = measure_z(0.0)
u5, l5, t5 = measure_z(0.5)
u1, l1, t1 = measure_z(1.0)

print(f"jaw_open = 0.0 (Rest):  Upper = {u0:.4f}m | Lower = {l0:.4f}m | Tongue = {t0:.4f}m")
print(f"jaw_open = 0.5 (Speech):Upper = {u5:.4f}m | Lower = {l5:.4f}m | Tongue = {t5:.4f}m (Lower drop: {(l0-l5)*1000:.1f}mm)")
print(f"jaw_open = 1.0 (Full):  Upper = {u1:.4f}m | Lower = {l1:.4f}m | Tongue = {t1:.4f}m (Lower drop: {(l0-l1)*1000:.1f}mm)")

# Verify upper is fixed and lower drops
upper_fixed = abs(u1 - u0) < 0.0001
lower_dropped = (l0 - l1) > 0.010
print(f"VERIFICATION: Upper Teeth Fixed = {upper_fixed} | Lower Teeth Drop = {lower_dropped}")

# ==============================================================================
# 5. RENDER CLEAN ORTHOGRAPHIC VERIFICATION VIEWS
# ==============================================================================
print("\nRendering verification views...")
scene = bpy.context.scene
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'
sh.studio_light = 'Default'
sh.color_type = 'TEXTURE'
scene.render.resolution_x = 768
scene.render.resolution_y = 768

cam_data = bpy.data.cameras.new("MouthCamFix")
cam_data.type = 'ORTHO'
cam_data.ortho_scale = 0.28
cam_obj = bpy.data.objects.new("MouthCamFix", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj
cam_obj.location = Vector((cx, -0.80, cz))
cam_obj.rotation_euler = (1.570796, 0.0, 0.0)

def render_jaw_view(filename, jaw_val, scale=0.28, z_shift=0.0):
    cam_data.ortho_scale = scale
    cam_obj.location.z = cz + z_shift
    jaw_k.value = jaw_val
    bpy.context.view_layer.update()
    
    out_file = os.path.join(render_dir, filename)
    scene.render.filepath = out_file
    bpy.ops.render.render(write_still=True)
    print(f"  Saved render: {out_file}")

render_jaw_view("01_mouth_closed_fixed.png", 0.0, scale=0.28)
render_jaw_view("02_mouth_open_speech_fixed.png", 0.4, scale=0.28)
render_jaw_view("03_mouth_open_full_fixed.png", 0.8, scale=0.28)
render_jaw_view("04_face_bust_open_fixed.png", 0.5, scale=0.75, z_shift=0.08)

# Reset jaw
jaw_k.value = 0.0
bpy.context.view_layer.update()

# Save blend file
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("Saved blend:", out_blend)

# ==============================================================================
# 6. EXPORT REVISED MASTER GLB
# ==============================================================================
print("\nExporting revised master GLB...")
keep = {"KRISHNA_rig", "KRISHNA_body", "KRISHNA_head", "KRISHNA_feather", "KRISHNA_mouth_cavity", "KRISHNA_teeth_upper", "KRISHNA_teeth_lower", "KRISHNA_tongue"}
bpy.ops.object.select_all(action="DESELECT")
for o in bpy.data.objects:
    if o.name in keep:
        o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(
    filepath=os.path.abspath(out_glb),
    export_format="GLB",
    use_selection=True,
    export_apply=False,
    export_skins=True,
    export_morph=True,
    export_image_format="JPEG",
    export_jpeg_quality=85,
)
glb_size = os.path.getsize(out_glb) / (1024 * 1024)
print(f"Master GLB exported: {out_glb} ({glb_size:.2f} MB)")
print("MOUTH FIX & WIDGET CLEANUP COMPLETE!")
