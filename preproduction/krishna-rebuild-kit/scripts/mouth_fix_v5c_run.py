import bpy, bmesh, os, sys
import numpy as np
from mathutils import Vector

src_blend = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\mouth_fix_v5c.blend"
out_dir = r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\art\krishna\turnaround_v2\aligned_expressions\mouth_v5c_test"
os.makedirs(out_dir, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=src_blend)

head = bpy.data.objects["KRISHNA_head"]
me = head.data
cx = -0.0094

# 1. Part the lip seam on KRISHNA_head
bm = bmesh.new()
bm.from_mesh(me)
bm.faces.ensure_lookup_table()
bm.verts.ensure_lookup_table()

mouth_faces = []
for f in bm.faces:
    cz = sum(v.co.z for v in f.verts) / len(f.verts)
    cy = sum(v.co.y for v in f.verts) / len(f.verts)
    cxf = sum(v.co.x for v in f.verts) / len(f.verts)
    if 1.5315 <= cz <= 1.5365 and cy < -0.145 and abs(cxf - cx) < 0.022:
        mouth_faces.append(f)

print(f"Deleting {len(mouth_faces)} bridging mouth faces...")
bmesh.ops.delete(bm, geom=mouth_faces, context="FACES_ONLY")
bm.to_mesh(me)
bm.free()
me.update()

# 2. Update KRISHNA_expr_jaw_open on KRISHNA_head so the lower lip drops down
kb = me.shape_keys.key_blocks.get("KRISHNA_expr_jaw_open")
if kb:
    nv = len(me.vertices)
    vcos = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", vcos)
    vcos = vcos.reshape(nv, 3)
    
    kcos = np.empty(nv * 3, dtype=np.float32)
    kb.data.foreach_get("co", kcos)
    kcos = kcos.reshape(nv, 3)
    
    # Smooth weight for lower lip drop:
    # Lower lip vertices between Z = 1.515 and 1.534, in front (Y < -0.145), around center X
    dx = vcos[:, 0] - cx
    zs = vcos[:, 2]
    ys = vcos[:, 1]
    
    # Lower lip drop weight:
    # peak around Z = 1.530-1.533, tapering to 0 at Z > 1.535 (upper lip stays fixed)
    # and blending smoothly into existing jaw drop below Z = 1.515
    w_lip = np.clip((1.535 - zs) / 0.003, 0, 1) * np.clip((zs - 1.505) / 0.010, 0, 1)
    w_lip *= (ys < -0.145) * np.clip(1.0 - (np.abs(dx) / 0.025)**2, 0, 1)
    
    # Apply lower lip drop: -0.011 in Z, +0.003 in Y
    kcos[:, 2] -= 0.011 * w_lip
    kcos[:, 1] += 0.003 * w_lip
    
    kb.data.foreach_set("co", kcos.reshape(-1))
    print("Updated KRISHNA_expr_jaw_open lower lip drop.")

# 3. Recess mouth parts back in +Y by +0.012 to remove chin slab
DY = 0.012
parts = ["KRISHNA_mouth_cavity", "KRISHNA_teeth_upper", "KRISHNA_teeth_lower", "KRISHNA_tongue"]
for name in parts:
    o = bpy.data.objects.get(name)
    if o:
        # Move vertices in object data
        for v in o.data.vertices:
            v.co.y += DY
        if o.data.shape_keys:
            for kb_part in o.data.shape_keys.key_blocks:
                for v in kb_part.data:
                    v.co.y += DY
        o.data.update()
        print(f"Recessed {name} by DY={DY}")

# 4. Set proper material colors so they render accurately in Workbench FLAT
mat_colors = {
    "KRISHNA_mouth_cavity": (0.04, 0.01, 0.01),
    "KRISHNA_teeth_upper": (0.95, 0.93, 0.88),
    "KRISHNA_teeth_lower": (0.95, 0.93, 0.88),
    "KRISHNA_tongue": (0.65, 0.20, 0.20),
}
for name, col in mat_colors.items():
    o = bpy.data.objects.get(name)
    if o and o.data.materials:
        for m in o.data.materials:
            if m:
                m.diffuse_color = (*col, 1.0)
                if m.node_tree:
                    for n in m.node_tree.nodes:
                        if n.type == "BSDF_PRINCIPLED":
                            n.inputs["Base Color"].default_value = (*col, 1.0)

# 5. Link drivers on KRISHNA_teeth_lower, KRISHNA_tongue, and KRISHNA_mouth_cavity
# Teeth lower open shape key: drop in Z by -0.010
tl = bpy.data.objects.get("KRISHNA_teeth_lower")
if tl and tl.data.shape_keys:
    open_kb = tl.data.shape_keys.key_blocks.get("open")
    if open_kb:
        basis_kb = tl.data.shape_keys.key_blocks.get("Basis")
        for vb, vo in zip(basis_kb.data, open_kb.data):
            vo.co = vb.co.copy()
            vo.co.z -= 0.010  # Drop lower teeth by 1.0 cm
            vo.co.y += 0.002  # Pull slightly back with jaw
        
        # Add driver on open key
        tl.data.shape_keys.animation_data_clear()
        fcurve = open_kb.driver_add("value")
        drv = fcurve.driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "jaw"
        var.type = "SINGLE_PROP"
        var.targets[0].id_type = "KEY"
        var.targets[0].id = head.data.shape_keys
        var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
        drv.expression = "jaw"
        print("Driver added on KRISHNA_teeth_lower open key.")

# Tongue open shape key: drop in Z by -0.008
tg = bpy.data.objects.get("KRISHNA_tongue")
if tg and tg.data.shape_keys:
    open_kb = tg.data.shape_keys.key_blocks.get("open")
    if open_kb:
        basis_kb = tg.data.shape_keys.key_blocks.get("Basis")
        for vb, vo in zip(basis_kb.data, open_kb.data):
            vo.co = vb.co.copy()
            vo.co.z -= 0.008
            vo.co.y += 0.002
        
        tg.data.shape_keys.animation_data_clear()
        fcurve = open_kb.driver_add("value")
        drv = fcurve.driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "jaw"
        var.type = "SINGLE_PROP"
        var.targets[0].id_type = "KEY"
        var.targets[0].id = head.data.shape_keys
        var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
        drv.expression = "jaw"
        print("Driver added on KRISHNA_tongue open key.")

# Cavity open shape key driver
mc = bpy.data.objects.get("KRISHNA_mouth_cavity")
if mc and mc.data.shape_keys:
    open_kb = mc.data.shape_keys.key_blocks.get("open")
    if open_kb:
        mc.data.shape_keys.animation_data_clear()
        fcurve = open_kb.driver_add("value")
        drv = fcurve.driver
        drv.type = "SCRIPTED"
        var = drv.variables.new()
        var.name = "jaw"
        var.type = "SINGLE_PROP"
        var.targets[0].id_type = "KEY"
        var.targets[0].id = head.data.shape_keys
        var.targets[0].data_path = 'key_blocks["KRISHNA_expr_jaw_open"].value'
        drv.expression = "jaw"
        print("Driver added on KRISHNA_mouth_cavity open key.")

# Save modified blend
bpy.ops.wm.save_as_mainfile(filepath=src_blend)
print("Saved modified blend to:", src_blend)

# 6. Render closed and open close-ups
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
    bpy.context.view_layer.update()
    
    # Force driver evaluation
    scene.frame_set(scene.frame_current)
    bpy.context.view_layer.update()
    
    filepath = os.path.join(out_dir, f"{name}.png")
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)
    print("RENDERED:", filepath)
