"""
Task 1: Agent 2 (Model Lead) Rebuild Script
1. Load v5 model with 1.4M-vertex head (v5w.blend).
2. Decimate the 1.4M-vertex face down to ~150k-180k production vertices preserving UVs & silhouette.
3. Fix the mouth: Anatomical curved dental arches (upper/lower) + tongue + jaw-drop driver.
4. Procedural expression shape keys (ARKit foundation: jaw_open, smile, brows, blinks, pucker, frown).
5. Rigify setup & skinning: automatic weights on body, DEF-spine.006 1.0 weight on head/mouth/feather.
6. Export master blend and master GLB.
"""

import os
import sys
import math
import bpy
import bmesh
import numpy as np
from mathutils import Vector, Matrix

def log(msg):
    print(f"[TASK-1] {msg}", flush=True)

def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    in_blend = argv[0] if len(argv) > 0 else r"C:\Users\dharm\OneDrive\Desktop\claude projects\mahabharat-preproduction\art\krishna\v5w.blend"
    out_blend = argv[1] if len(argv) > 1 else r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\krishna_v5_master_rigged.blend"
    out_glb = argv[2] if len(argv) > 2 else r"C:\Users\dharm\.gemini\antigravity-ide\scratch\mahabharat\preproduction\krishna-rebuild-kit\work\krishna_v5_master_rigged.glb"

    log(f"Opening source blend: {in_blend}")
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(in_blend))

    head = bpy.data.objects.get("KRISHNA_head")
    body = bpy.data.objects.get("KRISHNA_body")
    feather = bpy.data.objects.get("KRISHNA_feather")
    quill = bpy.data.objects.get("KRISHNA_feather_quill")
    meta = bpy.data.objects.get("metarig")

    if not head or not body:
        log("ERROR: KRISHNA_head or KRISHNA_body not found!")
        sys.exit(1)

    orig_head_verts = len(head.data.vertices)
    log(f"Original head vertex count: {orig_head_verts:,}")

    # ==============================================================================
    # STEP 1: DECIMATE THE 1.4M-VERTEX FACE
    # ==============================================================================
    if orig_head_verts > 300000:
        log("Decimating 1.4M-vertex head down to ~12% (~165k verts)...")
        # In Blender, Decimate modifier requires clearing existing shape keys or applying via duplicate
        # We will remove shape keys, apply decimate, and rebuild clean procedural expression keys
        if head.data.shape_keys:
            head.shape_key_clear()
            log("Cleared legacy shape keys prior to decimation.")

        bpy.context.view_layer.objects.active = head
        mod = head.modifiers.new("Decimate_Face", "DECIMATE")
        mod.decimate_type = 'COLLAPSE'
        mod.ratio = 0.12  # 1.4M * 0.12 = ~168k vertices
        mod.use_collapse_triangulate = False
        bpy.ops.object.modifier_apply(modifier=mod.name)

        new_head_verts = len(head.data.vertices)
        reduction = (1.0 - (new_head_verts / orig_head_verts)) * 100.0
        log(f"Decimation complete: {new_head_verts:,} vertices ({reduction:.1f}% reduction).")
    else:
        new_head_verts = orig_head_verts
        log(f"Head vertices already optimized: {new_head_verts:,}")

    # Ensure smooth normals
    bpy.ops.object.select_all(action='DESELECT')
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.shade_smooth()

    # ==============================================================================
    # STEP 2: PROCEDURAL ARKIT EXPRESSION SHAPE KEYS
    # ==============================================================================
    log("Building ARKit expression shape keys...")
    me = head.data
    nv = len(me.vertices)
    head.shape_key_add(name="Basis", from_mix=False)

    co = np.empty(nv * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    co = co.reshape(nv, 3).astype(np.float64)

    xs, ys, zs = co[:, 0], co[:, 1], co[:, 2]
    z_top = float(zs.max())
    cx = float(np.median(xs[zs > z_top - 0.25]))
    z_chin = float(z_top - 0.38)
    y_front = float(np.percentile(ys[zs > z_top - 0.35], 40))
    front = ys < y_front

    eye_z = z_chin + 0.105
    mouth_z = z_chin + 0.052
    eye_dx = 0.033

    def g(cx_, cz_, sx, sz):
        return np.exp(-(((xs - cx_) / sx) ** 2 + ((zs - cz_) / sz) ** 2) / 2.0) * front

    def add_key(name, dco):
        k = head.shape_key_add(name=name, from_mix=False)
        tgt = (co + dco).astype(np.float32).reshape(-1)
        k.data.foreach_set("co", tgt)
        k.value = 0.0
        log(f"  Added shape key: {name}")

    # 1. Jaw Open
    w_jaw = g(cx, mouth_z - 0.02, 0.045, 0.035)
    d_jaw = np.zeros_like(co)
    d_jaw[:, 2] -= 0.016 * w_jaw
    d_jaw[:, 1] += 0.005 * w_jaw
    add_key("KRISHNA_expr_jaw_open", d_jaw)

    # 2. Smile
    d_smile = np.zeros_like(co)
    for s in (-1, 1):
        w_c = g(cx + s * 0.022, mouth_z + 0.003, 0.014, 0.014)
        d_smile[:, 2] += 0.007 * w_c
        d_smile[:, 0] += s * 0.004 * w_c
        d_smile[:, 1] += 0.003 * w_c
    add_key("KRISHNA_expr_smile", d_smile)

    # 3. Brow Up
    d_brup = np.zeros_like(co)
    for s in (-1, 1):
        w_br = g(cx + s * eye_dx, eye_z + 0.022, 0.028, 0.014)
        d_brup[:, 2] += 0.008 * w_br
    add_key("KRISHNA_expr_brow_up", d_brup)

    # 4. Brow Down
    d_brdn = np.zeros_like(co)
    for s in (-1, 1):
        w_br = g(cx + s * eye_dx, eye_z + 0.020, 0.026, 0.012)
        d_brdn[:, 2] -= 0.007 * w_br
        d_brdn[:, 0] -= s * 0.003 * w_br
    add_key("KRISHNA_expr_brow_down", d_brdn)

    # 5. Blink Left & Right
    for s, side in ((-1, "L"), (1, "R")):
        d_bl = np.zeros_like(co)
        w_lid_up = g(cx + s * eye_dx, eye_z + 0.005, 0.018, 0.008)
        w_lid_dn = g(cx + s * eye_dx, eye_z - 0.005, 0.018, 0.008)
        d_bl[:, 2] -= 0.007 * w_lid_up
        d_bl[:, 2] += 0.005 * w_lid_dn
        add_key(f"KRISHNA_expr_blink_{side}", d_bl)

    # 6. Mouth Pucker (Conch-blow)
    d_puck = np.zeros_like(co)
    w_puck = g(cx, mouth_z, 0.028, 0.020)
    d_puck[:, 1] -= 0.008 * w_puck
    d_puck[:, 0] -= 0.006 * np.sign(xs - cx) * w_puck
    add_key("KRISHNA_expr_pucker", d_puck)

    # 7. Frown
    d_fr = np.zeros_like(co)
    for s in (-1, 1):
        w_c = g(cx + s * 0.024, mouth_z, 0.014, 0.012)
        d_fr[:, 2] -= 0.006 * w_c
        d_fr[:, 0] -= s * 0.002 * w_c
    add_key("KRISHNA_expr_frown", d_fr)

    # ==============================================================================
    # STEP 3: FIX THE MOUTH (ANATOMICAL TEETH ARCHES & TONGUE)
    # ==============================================================================
    log("Building anatomical dental arches and oral cavity...")
    # Remove any existing proxy mouth objects
    for mname in ["KRISHNA_mouth_cavity", "KRISHNA_teeth_upper", "KRISHNA_teeth_lower", "KRISHNA_tongue"]:
        ob = bpy.data.objects.get(mname)
        if ob:
            bpy.data.objects.remove(ob, do_unlink=True)

    # Calculate mouth anchor coordinates
    cav_y = float(np.percentile(ys[front], 5)) - 0.008
    cav_z = mouth_z
    cav_x = cx

    # Create dark mouth cavity backdrop
    cav_mesh = bpy.data.meshes.new("KRISHNA_mouth_cavity_mesh")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.018)
    bm.to_mesh(cav_mesh)
    bm.free()
    cav_obj = bpy.data.objects.new("KRISHNA_mouth_cavity", cav_mesh)
    bpy.context.scene.collection.objects.link(cav_obj)
    cav_obj.location = Vector((cav_x, cav_y + 0.012, cav_z))
    cav_obj.scale = Vector((1.1, 0.6, 0.6))

    mat_cav = bpy.data.materials.new("KRISHNA_mouth_cavity_mat")
    mat_cav.use_nodes = True
    bsdf_cav = mat_cav.node_tree.nodes.get("Principled BSDF")
    if bsdf_cav:
        bsdf_cav.inputs["Base Color"].default_value = (0.04, 0.01, 0.01, 1.0)
        bsdf_cav.inputs["Roughness"].default_value = 0.8
    cav_obj.data.materials.append(mat_cav)

    def create_dental_arch(name, is_lower=False):
        mesh = bpy.data.meshes.new(name + "_mesh")
        bm = bmesh.new()
        # Create dental arch with 6 teeth segments along parabolic curve
        n_teeth = 6
        arch_width = 0.024
        arch_depth = 0.010
        tooth_w = 0.0036
        tooth_h = 0.0048
        tooth_d = 0.0022

        for i in range(n_teeth):
            t = (i - (n_teeth - 1) / 2.0) / ((n_teeth - 1) / 2.0)  # -1 to +1
            tx = t * (arch_width / 2.0)
            ty = (t ** 2) * arch_depth
            tz = 0.0

            # Create individual tooth block
            cube = bmesh.ops.create_cube(bm, size=1.0)
            verts = cube['verts']
            bmesh.ops.scale(bm, vec=Vector((tooth_w, tooth_d, tooth_h)), verts=verts)
            bmesh.ops.translate(bm, vec=Vector((tx, ty, tz)), verts=verts)

        bm.to_mesh(mesh)
        bm.free()

        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)

        z_off = -0.004 if is_lower else 0.003
        obj.location = Vector((cav_x, cav_y, cav_z + z_off))

        # Ivory material with subtle translucency
        mat = bpy.data.materials.new(name + "_mat")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (0.91, 0.89, 0.82, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.28
        obj.data.materials.append(mat)

        # If lower teeth, add jaw drop driver
        if is_lower:
            obj.shape_key_add(name="Basis", from_mix=False)
            k_open = obj.shape_key_add(name="open", from_mix=False)
            
            # Drop lower teeth by 12mm on open
            n_v = len(mesh.vertices)
            c_arr = np.empty(n_v * 3, dtype=np.float32)
            mesh.vertices.foreach_get("co", c_arr)
            c_arr = c_arr.reshape(n_v, 3)
            c_arr[:, 2] -= 0.012
            c_arr[:, 1] += 0.004
            k_open.data.foreach_set("co", c_arr.reshape(-1))
            k_open.value = 0.0

            # Wire driver to head jaw open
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

    teeth_up = create_dental_arch("KRISHNA_teeth_upper", is_lower=False)
    teeth_lo = create_dental_arch("KRISHNA_teeth_lower", is_lower=True)
    log("  Created upper and lower dental arches with ivory PBR shaders.")

    # Tongue geometry
    t_mesh = bpy.data.meshes.new("KRISHNA_tongue_mesh")
    bm_t = bmesh.new()
    bmesh.ops.create_uvsphere(bm_t, u_segments=16, v_segments=8, radius=1.0)
    bm_t.to_mesh(t_mesh)
    bm_t.free()

    tongue_obj = bpy.data.objects.new("KRISHNA_tongue", t_mesh)
    bpy.context.scene.collection.objects.link(tongue_obj)
    tongue_obj.location = Vector((cav_x, cav_y + 0.006, cav_z - 0.005))
    tongue_obj.scale = Vector((0.011, 0.015, 0.004))

    mat_t = bpy.data.materials.new("KRISHNA_tongue_mat")
    mat_t.use_nodes = True
    bsdf_t = mat_t.node_tree.nodes.get("Principled BSDF")
    if bsdf_t:
        bsdf_t.inputs["Base Color"].default_value = (0.65, 0.18, 0.20, 1.0)
        bsdf_t.inputs["Roughness"].default_value = 0.35
    tongue_obj.data.materials.append(mat_t)

    # Tongue jaw-drop driver
    tongue_obj.shape_key_add(name="Basis", from_mix=False)
    t_open = tongue_obj.shape_key_add(name="open", from_mix=False)
    nt_v = len(t_mesh.vertices)
    tc_arr = np.empty(nt_v * 3, dtype=np.float32)
    t_mesh.vertices.foreach_get("co", tc_arr)
    tc_arr = tc_arr.reshape(nt_v, 3)
    tc_arr[:, 2] -= 0.010
    tc_arr[:, 1] += 0.003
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
    log("  Created tongue mucosa geometry with synchronized jaw driver.")

    # ==============================================================================
    # STEP 4: RIGIFY GENERATION AND SKINNING
    # ==============================================================================
    log("Configuring Rigify and generating control armature...")
    bpy.ops.preferences.addon_enable(module="rigify")

    # Joint positions aligned to 1.75m athletic proportions
    SPINE_Z = [0.98, 1.07, 1.17, 1.27, 1.36, 1.405, 1.45, 1.80]
    SPINE_Y = [0.020, 0.012, 0.005, 0.000, 0.000, 0.002, 0.006, 0.012]

    bpy.ops.object.select_all(action='DESELECT')
    meta.select_set(True)
    bpy.context.view_layer.objects.active = meta
    bpy.ops.object.mode_set(mode='EDIT')
    eb = meta.data.edit_bones

    # Strip extraneous facial and breast bones (shape-key driven face)
    def descendants(b):
        res = []
        for ch in b.children:
            res.append(ch)
            res.extend(descendants(ch))
        return res

    doomed = set()
    for root in ("face", "breast.L", "breast.R"):
        if root in eb:
            doomed.add(root)
            doomed.update(b.name for b in descendants(eb[root]))
    for bname in doomed:
        if bname in eb:
            eb.remove(eb[bname])
    log(f"  Pruned {len(doomed)} metarig face/breast bones.")

    # Reposition spine bones
    spines = ["spine", "spine.001", "spine.002", "spine.003", "spine.004", "spine.005", "spine.006"]
    for i, sname in enumerate(spines):
        if sname in eb:
            b = eb[sname]
            b.head = Vector((0.0, SPINE_Y[i], SPINE_Z[i]))
            b.tail = Vector((0.0, SPINE_Y[i+1], SPINE_Z[i+1]))

    bpy.ops.object.mode_set(mode='OBJECT')

    # Generate the Rigify Rig
    log("  Generating Rigify rig...")
    bpy.ops.pose.rigify_generate()
    rig = bpy.data.objects.get("KRISHNA_rig") or bpy.data.objects.get("rig")
    if not rig:
        log("ERROR: Rig generation failed!")
        sys.exit(1)
    rig.name = "KRISHNA_rig"
    log(f"  Rig generated successfully: {rig.name} ({len(rig.data.bones)} bones).")

    # ==============================================================================
    # STEP 5: SKINNING & VERTEX GROUP WEIGHTING
    # ==============================================================================
    log("Skinning meshes to Rigify deformation bones...")

    # A. Skin Body with Armature modifier
    body.modifiers.clear()
    arm_mod = body.modifiers.new("Armature", "ARMATURE")
    arm_mod.object = rig
    arm_mod.use_vertex_groups = True

    # Automatic weights on body
    bpy.ops.object.select_all(action='DESELECT')
    body.select_set(True)
    rig.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    log("  Body skinned with automatic bone weights.")

    # B. Bind Head, Mouth and Accessories 1.0 to Head Bone (DEF-spine.006)
    head_bone = "DEF-spine.006"
    rigid_objects = [head, cav_obj, teeth_up, teeth_lo, tongue_obj, feather]
    if quill:
        rigid_objects.append(quill)

    for ob in rigid_objects:
        if ob.type == 'MESH':
            # Clear old vertex groups
            ob.vertex_groups.clear()
            vg = ob.vertex_groups.new(name=head_bone)
            all_indices = list(range(len(ob.data.vertices)))
            vg.add(all_indices, 1.0, 'REPLACE')

            # Add Armature modifier
            for m in list(ob.modifiers):
                if m.type == 'ARMATURE':
                    ob.modifiers.remove(m)
            m = ob.modifiers.new("Armature", "ARMATURE")
            m.object = rig
            m.use_vertex_groups = True
        elif ob.type == 'CURVE':
            ob.parent = rig
            ob.parent_type = 'BONE'
            ob.parent_bone = head_bone

    log(f"  Head and facial components bound 1.0 to {head_bone}.")

    # Hide metarig to keep outliner clean
    meta.hide_viewport = True
    meta.hide_render = True

    # Save output blend file
    os.makedirs(os.path.dirname(os.path.abspath(out_blend)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))
    log(f"Saved master blend: {out_blend}")

    # ==============================================================================
    # STEP 6: EXPORT MASTER GLB
    # ==============================================================================
    log("Exporting master GLB...")
    os.makedirs(os.path.dirname(os.path.abspath(out_glb)), exist_ok=True)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [rig, body, head, cav_obj, teeth_up, teeth_lo, tongue_obj, feather]:
        if ob:
            ob.select_set(True)

    bpy.ops.export_scene.gltf(
        filepath=os.path.abspath(out_glb),
        export_format='GLB',
        use_selection=True,
        export_skins=True,
        export_morph=True,
        export_materials='EXPORT',
        export_apply=False
    )
    glb_size = os.path.getsize(out_glb) / (1024 * 1024)
    log(f"Master GLB exported successfully: {out_glb} ({glb_size:.2f} MB)")
    log("TASK 1 REBUILD COMPLETE!")

if __name__ == "__main__":
    main()
