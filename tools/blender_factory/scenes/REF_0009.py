"""Bespoke Blender scene module for REF-0009: Sunset Stone Bridge, Spotted Calf & Creeping Shadow Cracks.

Matches REF-0009_Dcvw9xGz6lh.jpg & manifest spec:
- F1: Low rear follow over spotted calf as Krishna walks down a narrow mossy stone
  causeway bridge splitting a mirror-calm sunset river reflecting dusk violet & amber-gold clouds.
- F2 (hero_frame): Steep 60-degree overhead tension reveal of pitch-black shadow fissures
  spiderwebbing beneath Krishna and the calf's feet as coiled shadow-serpents stir in the river.
- F3: Tight sunset-rimmed shocked facial reaction close-up on Krishna with shallow bokeh.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _make_sunset_water_mat(name: str = "Mat_Still_Sunset_River") -> bpy.types.Material:
    """Mirror-calm reflective dark sunset river shader with subtle ripple micro-normal."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Base Color", (0.018, 0.015, 0.032, 1.0))
    scene_kit._set_bsdf(bsdf, "Roughness", 0.035)
    scene_kit._set_bsdf(bsdf, "Metallic", 0.12)
    scene_kit._set_bsdf(bsdf, "IOR", 1.333)
    scene_kit._set_bsdf(bsdf, "Specular IOR Level", 0.85)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 18.0
    ns.inputs["Detail"].default_value = 4.0
    ns.inputs["Roughness"].default_value = 0.45

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.035
    bmp.inputs["Distance"].default_value = 0.02

    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])
    nt.links.new(ns.outputs["Fac"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_mossy_crack_stone_mat(
    frames: int,
    crack_origin: tuple[float, float, float] = (0.0, 2.5, 0.35),
) -> bpy.types.Material:
    """Wet mossy stone causeway material with animated radial ink-black crack mask."""
    m = bpy.data.materials.new("Mat_Mossy_Crack_Stone")
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")

    tc = nt.nodes.new("ShaderNodeTexCoord")

    # Base wet stone + moss green patina
    ns_stone = nt.nodes.new("ShaderNodeTexNoise")
    ns_stone.inputs["Scale"].default_value = 6.5
    ns_stone.inputs["Detail"].default_value = 7.0
    nt.links.new(tc.outputs["Object"], ns_stone.inputs["Vector"])

    stone_ramp = nt.nodes.new("ShaderNodeValToRGB")
    stone_ramp.color_ramp.elements[0].position = 0.25
    stone_ramp.color_ramp.elements[0].color = (0.045, 0.048, 0.032, 1.0)  # wet moss shadow
    stone_ramp.color_ramp.elements[1].position = 0.82
    stone_ramp.color_ramp.elements[1].color = (0.28, 0.23, 0.17, 1.0)     # warm sunset stone
    e_mid = stone_ramp.color_ramp.elements.new(0.55)
    e_mid.color = (0.14, 0.14, 0.08, 1.0)
    nt.links.new(ns_stone.outputs["Fac"], stone_ramp.inputs["Fac"])

    # Voronoi distance-to-edge for organic fracture cracks
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 3.8
    vor.inputs["Randomness"].default_value = 0.92
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])

    # Radial spread mask from crack_origin driven by animated Value node
    sub_orig = nt.nodes.new("ShaderNodeVectorMath")
    sub_orig.operation = "SUBTRACT"
    sub_orig.inputs[1].default_value = crack_origin
    nt.links.new(tc.outputs["Object"], sub_orig.inputs[0])

    dist_node = nt.nodes.new("ShaderNodeVectorMath")
    dist_node.operation = "LENGTH"
    nt.links.new(sub_orig.outputs["Vector"], dist_node.inputs[0])

    anim_radius = nt.nodes.new("ShaderNodeValue")
    anim_radius.label = "Crack_Spread_Radius"
    anim_radius.outputs[0].default_value = 0.0
    anim_radius.outputs[0].keyframe_insert("default_value", frame=1)
    anim_radius.outputs[0].default_value = 0.25
    anim_radius.outputs[0].keyframe_insert("default_value", frame=max(2, round(frames * 0.34)))
    anim_radius.outputs[0].default_value = 5.8
    anim_radius.outputs[0].keyframe_insert("default_value", frame=max(3, round(frames * 0.62)))
    anim_radius.outputs[0].default_value = 7.2
    anim_radius.outputs[0].keyframe_insert("default_value", frame=frames)

    # Distance < anim_radius -> crack active
    cmp_rad = nt.nodes.new("ShaderNodeMath")
    cmp_rad.operation = "SUBTRACT"
    nt.links.new(anim_radius.outputs[0], cmp_rad.inputs[0])
    nt.links.new(dist_node.outputs["Value"], cmp_rad.inputs[1])

    rad_mask = nt.nodes.new("ShaderNodeMapRange")
    rad_mask.inputs["From Min"].default_value = 0.0
    rad_mask.inputs["From Max"].default_value = 1.4
    nt.links.new(cmp_rad.outputs["Value"], rad_mask.inputs["Value"])

    # Thin crack lines where Voronoi edge distance is small
    crack_line = nt.nodes.new("ShaderNodeValToRGB")
    crack_line.color_ramp.elements[0].position = 0.025
    crack_line.color_ramp.elements[0].color = (1.0, 1.0, 1.0, 1.0)
    crack_line.color_ramp.elements[1].position = 0.145
    crack_line.color_ramp.elements[1].color = (0.0, 0.0, 0.0, 1.0)
    nt.links.new(vor.outputs["Distance"], crack_line.inputs["Fac"])

    crack_fac = nt.nodes.new("ShaderNodeMath")
    crack_fac.operation = "MULTIPLY"
    nt.links.new(crack_line.outputs["Color"], crack_fac.inputs[0])
    nt.links.new(rad_mask.outputs["Result"], crack_fac.inputs[1])

    # Mix stone color with pitch-black shadow fissures
    mix_col = nt.nodes.new("ShaderNodeMix")
    mix_col.data_type = "RGBA"
    mix_col.inputs[7].default_value = (0.004, 0.004, 0.006, 1.0)
    nt.links.new(crack_fac.outputs["Value"], mix_col.inputs["Factor"])
    nt.links.new(stone_ramp.outputs["Color"], mix_col.inputs[6])
    nt.links.new(mix_col.outputs[2], bsdf.inputs["Base Color"])

    # Wet stone sheen (0.28) vs matte ink cracks (0.95)
    mix_rough = nt.nodes.new("ShaderNodeMix")
    mix_rough.data_type = "FLOAT"
    mix_rough.inputs[2].default_value = 0.34
    mix_rough.inputs[3].default_value = 0.95
    nt.links.new(crack_fac.outputs["Value"], mix_rough.inputs["Factor"])
    nt.links.new(mix_rough.outputs[0], bsdf.inputs["Roughness"])

    # Bump from stone noise + deep fissure indentation
    sub_bump = nt.nodes.new("ShaderNodeMath")
    sub_bump.operation = "SUBTRACT"
    nt.links.new(ns_stone.outputs["Fac"], sub_bump.inputs[0])
    mul_depth = nt.nodes.new("ShaderNodeMath")
    mul_depth.operation = "MULTIPLY"
    mul_depth.inputs[1].default_value = 1.6
    nt.links.new(crack_fac.outputs["Value"], mul_depth.inputs[0])
    nt.links.new(mul_depth.outputs["Value"], sub_bump.inputs[1])

    bmp = nt.nodes.new("ShaderNodeBump")
    bmp.inputs["Strength"].default_value = 0.52
    bmp.inputs["Distance"].default_value = 0.08
    nt.links.new(sub_bump.outputs["Value"], bmp.inputs["Height"])
    nt.links.new(bmp.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _make_spotted_calf_mat(name: str = "Mat_Spotted_Calf") -> bpy.types.Material:
    """Warm cream-and-chestnut spotted calf coat shader."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.72)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 4.2
    ns.inputs["Detail"].default_value = 3.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    rmp = nt.nodes.new("ShaderNodeValToRGB")
    rmp.color_ramp.interpolation = "EASE"
    rmp.color_ramp.elements[0].position = 0.44
    rmp.color_ramp.elements[0].color = (0.34, 0.14, 0.055, 1.0)  # warm chestnut spot
    rmp.color_ramp.elements[1].position = 0.56
    rmp.color_ramp.elements[1].color = (0.94, 0.85, 0.72, 1.0)   # cream calf fur
    nt.links.new(ns.outputs["Fac"], rmp.inputs["Fac"])

    nt.links.new(rmp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_stone_causeway(
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build narrow mossy wet stone causeway bridge with uneven ancient pavers & curbs."""
    bm = bmesh.new()
    rng = random.Random(909)
    bridge_w = 2.65
    y_start, y_end = -14.0, 26.0
    slab_len = 1.25
    y = y_start
    while y < y_end:
        jitter_z = rng.uniform(-0.02, 0.025)
        jitter_w = rng.uniform(-0.06, 0.06)
        mat_slab = (
            Matrix.Translation((rng.uniform(-0.03, 0.03), y + slab_len * 0.5, 0.14 + jitter_z))
            @ Matrix.Rotation(rng.uniform(-0.015, 0.015), 4, "Z")
            @ Matrix.Diagonal((bridge_w + jitter_w, slab_len * 0.94, 0.34, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_slab)

        # Raised mossy stone edge curbs flanking left & right
        for side in (-1.0, 1.0):
            if rng.random() > 0.18:
                curb_h = rng.uniform(0.18, 0.28)
                mat_curb = (
                    Matrix.Translation((side * (bridge_w * 0.5 - 0.14), y + slab_len * 0.5, 0.30 + curb_h * 0.5))
                    @ Matrix.Diagonal((0.28, slab_len * 0.88, curb_h, 1.0))
                )
                bmesh.ops.create_cube(bm, size=1.0, matrix=mat_curb)
        y += slab_len

    # Submerged stone pier foundations below water level
    for py in range(-10, 25, 4):
        mat_pier = Matrix.Translation((0.0, float(py), -0.45)) @ Matrix.Diagonal((bridge_w * 0.85, 0.85, 1.0, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_pier)

    mesh = bpy.data.meshes.new("Stone_Causeway_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("Mossy_Stone_Causeway", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(stone_mat)

    # Organic mossy cushions along bridge edges
    bm_m = bmesh.new()
    for _ in range(36):
        sx = rng.choice((-1.0, 1.0)) * rng.uniform(1.05, 1.38)
        sy = rng.uniform(-6.0, 18.0)
        mat_m = (
            Matrix.Translation((sx, sy, 0.32))
            @ Matrix.Diagonal((rng.uniform(0.22, 0.45), rng.uniform(0.35, 0.75), rng.uniform(0.08, 0.16), 1.0))
        )
        bmesh.ops.create_icosphere(bm_m, subdivisions=2, radius=0.5, matrix=mat_m)
    m_mesh = bpy.data.meshes.new("Causeway_Moss_Mesh")
    bm_m.to_mesh(m_mesh)
    bm_m.free()
    moss_obj = bpy.data.objects.new("Causeway_Moss_Tufts", m_mesh)
    bpy.context.scene.collection.objects.link(moss_obj)
    scene_kit.link_to(moss_obj, coll)
    moss_obj.data.materials.append(moss_mat)


def _build_spotted_calf(
    calf_mat: bpy.types.Material,
    dark_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a charming stylized spotted calf rig walking beside Krishna."""
    root = bpy.data.objects.new("Spotted_Calf_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    def _add_part(name: str, shape: str, loc, scale, rot_deg=(0, 0, 0), mat=calf_mat, parent=root):
        if shape == "SPHERE":
            bpy.ops.mesh.primitive_uv_sphere_add(segments=18, ring_count=12, radius=0.5, location=loc)
        else:
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.5, depth=1.0, location=loc)
        o = bpy.context.active_object
        o.name = name
        o.scale = scale
        o.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
        scene_kit.link_to(o, coll)
        o.parent = parent
        o.data.materials.append(mat)
        return o

    # Barrel torso, neck, head, snout, ears
    _add_part("Calf_Torso", "SPHERE", (0.0, 0.0, 0.56), (0.46, 0.88, 0.48))
    _add_part("Calf_Neck", "CYLINDER", (0.0, 0.36, 0.74), (0.24, 0.26, 0.36), rot_deg=(-28, 0, 0))
    head = _add_part("Calf_Head", "SPHERE", (0.0, 0.52, 0.88), (0.34, 0.38, 0.34), rot_deg=(12, 0, 0))
    _add_part("Calf_Snout", "SPHERE", (0.0, 0.24, -0.06), (0.62, 0.58, 0.46), parent=head)
    _add_part("Calf_Ear_L", "SPHERE", (-0.42, -0.04, 0.14), (0.34, 0.14, 0.18), rot_deg=(0, 18, -14), parent=head)
    _add_part("Calf_Ear_R", "SPHERE", (0.42, -0.04, 0.14), (0.34, 0.14, 0.18), rot_deg=(0, -18, 14), parent=head)
    _add_part("Calf_Tail", "CYLINDER", (0.0, -0.46, 0.54), (0.05, 0.05, 0.42), rot_deg=(28, 0, 0))

    # 4 legs with gentle walk oscillation
    leg_coords = [
        ("FL", (-0.15, 0.26, 0.26), 0.0),
        ("FR", (0.15, 0.26, 0.26), math.pi),
        ("BL", (-0.15, -0.26, 0.26), math.pi),
        ("BR", (0.15, -0.26, 0.26), 0.0),
    ]
    for tag, l_loc, phase in leg_coords:
        leg = _add_part(f"Calf_Leg_{tag}", "CYLINDER", l_loc, (0.11, 0.11, 0.50))
        _add_part(f"Calf_Hoof_{tag}", "CYLINDER", (0.0, 0.0, -0.46), (1.08, 1.08, 0.16), mat=dark_mat, parent=leg)
        for f_idx in range(0, 7):
            f = 1 + round((f_idx / 6) * (frames - 1))
            t = f / max(1, frames)
            swing = 14.0 * math.sin(t * math.tau * 2.0 + phase) if t < 0.45 else -6.0
            leg.rotation_euler = Euler((math.radians(swing), 0.0, 0.0), "XYZ")
            leg.keyframe_insert("rotation_euler", frame=f)

    # Walk down bridge -> startle recoil at F2 -> stand close in F3
    walk_keys = [
        (1, (-0.52, -0.95, 0.31), (0.0, 0.0, -8.0)),
        (round(frames * 0.34), (-0.48, 1.55, 0.32), (0.0, 0.0, -4.0)),
        (round(frames * 0.48), (-0.58, 1.68, 0.33), (-8.0, 4.0, -18.0)),
        (round(frames * 0.70), (-0.55, 1.72, 0.31), (-4.0, 2.0, -14.0)),
        (frames, (-0.55, 1.75, 0.31), (0.0, 0.0, -10.0)),
    ]
    for f, pos, rot_d in walk_keys:
        fc = max(1, min(frames, f))
        root.location = pos
        root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        root.keyframe_insert("location", frame=fc)
        root.keyframe_insert("rotation_euler", frame=fc)
    return root


def _build_spiderweb_crack_overlay(
    center: tuple[float, float, float],
    black_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build 3D jagged ink-black shadow fissure ribs spiderwebbing across the stone slabs."""
    root = bpy.data.objects.new("Shadow_Crack_Spiderweb", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(991)
    rays = 14
    for r_i in range(rays):
        ang = (r_i / rays) * math.tau + rng.uniform(-0.14, 0.14)
        curve_data = bpy.data.curves.new(f"Crack_Ray_{r_i:02d}", "CURVE")
        curve_data.dimensions = "3D"
        curve_data.bevel_depth = 0.032
        curve_data.bevel_resolution = 1
        spline = curve_data.splines.new("POLY")
        segs = 6
        spline.points.add(segs - 1)
        for s in range(segs):
            u = (s + 1) / segs
            rad = u * rng.uniform(1.8, 4.2)
            jag = rng.uniform(-0.18, 0.18) * u
            px = max(-1.18, min(1.18, math.cos(ang) * rad - math.sin(ang) * jag))
            py = math.sin(ang) * rad + math.cos(ang) * jag
            spline.points[s].co = (px, py, 0.008, 1.0)
        obj = bpy.data.objects.new(f"Crack_Ray_{r_i:02d}", curve_data)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        curve_data.materials.append(black_mat)
        obj.parent = root

    # Animate spiderweb crack expansion from 0.02 in F1 to full 1.0 in F2-F3
    f_crack_start = max(2, round(frames * 0.34))
    f_crack_full = max(3, round(frames * 0.56))
    for f, sc in ((1, 0.01), (f_crack_start, 0.02), (f_crack_full, 1.0), (frames, 1.12)):
        root.scale = (sc, sc, 1.0)
        root.keyframe_insert("scale", frame=f)
    return root


def _build_shadow_serpent_coils(
    shadow_mat: bpy.types.Material,
    eye_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build menacing dark shadow-serpent coils with crimson eyes emerging in the background mist."""
    root = bpy.data.objects.new("Shadow_Serpent_Manifest", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = (0.0, 14.5, 0.0)

    # Central hooded cobra head + flanking undulating coils
    for idx, (cx, cy, h_top, rad) in enumerate([
        (0.0, 1.2, 4.4, 0.42),
        (-3.2, 0.2, 3.1, 0.26),
        (3.1, 0.4, 3.3, 0.26),
        (-5.6, -1.2, 2.2, 0.20),
        (5.4, -1.0, 2.4, 0.20),
    ]):
        cdata = bpy.data.curves.new(f"Shadow_Coil_{idx}", "CURVE")
        cdata.dimensions = "3D"
        cdata.bevel_depth = rad
        cdata.bevel_resolution = 3
        sp = cdata.splines.new("BEZIER")
        pts = [
            Vector((cx, cy, -0.6)),
            Vector((cx * 0.85, cy - 0.8, h_top * 0.48)),
            Vector((cx * 0.72, cy + 0.4, h_top)),
            Vector((cx * 0.76, cy - 0.5, h_top * 0.82)),
        ]
        sp.bezier_points.add(len(pts) - 1)
        for p_node, pos in zip(sp.bezier_points, pts):
            p_node.co = pos
            p_node.handle_left_type = "AUTO"
            p_node.handle_right_type = "AUTO"
        c_obj = bpy.data.objects.new(f"Shadow_Coil_{idx}", cdata)
        bpy.context.scene.collection.objects.link(c_obj)
        scene_kit.link_to(c_obj, coll)
        cdata.materials.append(shadow_mat)
        c_obj.parent = root

    # Glowing crimson eyes on central serpent crest
    for side in (-0.22, 0.22):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(side, 0.55, 3.72))
        eye = bpy.context.active_object
        eye.name = f"Serpent_Eye_{side:+.2f}"
        scene_kit.link_to(eye, coll)
        eye.data.materials.append(eye_mat)
        eye.parent = root

    # Submerged during idyllic F1, rises ominously in F2-F3
    f_rise = max(2, round(frames * 0.36))
    for f, z_off in ((1, -5.2), (f_rise, -4.8), (max(3, round(frames * 0.62)), 0.0), (frames, 0.35)):
        root.location = (0.0, 14.5, z_off)
        root.keyframe_insert("location", frame=f)
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0009_River_Env")
    col_hero = scene_kit.make_collection("REF0009_Krishna_Calf")
    col_fx = scene_kit.make_collection("REF0009_Shadow_Cracks")
    col_lit = scene_kit.make_collection("REF0009_Lights_Cam")

    # Lush dusk violet -> sunset amber-gold horizon sky
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.52, 0.16, 1.0),
        mid_col=(0.48, 0.22, 0.36, 1.0),
        zenith_col=(0.08, 0.07, 0.22, 1.0),
        strength=1.35,
        sun_dir=(0.12, 0.96, 0.16),
        sun_col=(1.0, 0.74, 0.32, 1.0),
        sun_glow_power=28.0,
    )

    water_mat = _make_sunset_water_mat()
    causeway_mat = _make_mossy_crack_stone_mat(frames=frames, crack_origin=(0.0, 2.5, 0.32))
    moss_mat = scene_kit.make_painterly_mat(
        "Mat_River_Moss",
        (0.02, 0.05, 0.015, 1.0),
        (0.08, 0.16, 0.04, 1.0),
        (0.18, 0.26, 0.08, 1.0),
        roughness=0.82,
    )
    calf_mat = _make_spotted_calf_mat()
    hoof_mat = scene_kit.make_flat_mat("Mat_Calf_Hoof", (0.03, 0.025, 0.02, 1.0), roughness=0.5)
    black_crack_mat = scene_kit.make_flat_mat("Mat_Ink_Shadow_Crack", (0.004, 0.004, 0.007, 1.0), roughness=0.95)
    serpent_eye_mat = scene_kit.make_emissive_mat("Mat_Serpent_Crimson_Eye", (1.0, 0.08, 0.04, 1.0), strength=14.0)
    tree_mat = scene_kit.make_painterly_mat(
        "Mat_Dusk_Trees",
        (0.015, 0.02, 0.015, 1.0),
        (0.04, 0.055, 0.03, 1.0),
        (0.09, 0.10, 0.05, 1.0),
        roughness=0.88,
    )

    # Mirror-calm sunset river water plane
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(0.0, 12.0, 0.0))
    river = bpy.context.active_object
    river.name = "Still_Sunset_River"
    scene_kit.link_to(river, col_env)
    river.data.materials.append(water_mat)

    # Narrow mossy wet stone causeway bridge + distant Vrindavan banyan silhouettes
    _build_stone_causeway(causeway_mat, moss_mat, col_env)
    for idx, (tx, ty, th, rotz) in enumerate([
        (-16.0, 28.0, 11.5, 25.0),
        (17.5, 30.0, 12.5, -40.0),
        (-28.0, 22.0, 10.0, 75.0),
        (27.0, 20.0, 10.5, -110.0),
    ]):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Riverbank_Banyan_{idx}",
            loc=(tx, ty, -0.4),
            rot_deg=(0.0, 0.0, rotz),
            target_height=th,
            ground=True,
            mat=tree_mat,
            coll=col_env,
        )

    # Hero Krishna walking calmly down causeway (F1) -> startled recoil (F2) -> wide-eyed beat (F3)
    krishna = scene_kit.import_hero(
        "krishna",
        "Hero_Krishna",
        loc=(0.28, -0.4, 0.31),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=1.28,
        ground=True,
        coll=col_hero,
    )
    if krishna is not None:
        # Walk along +Y (facing away from camera at F1, rot_z=180), then slight turn/recoil in F2-F3
        k_keys = [
            (1, (0.28, -0.45, 0.31), (0.0, 0.0, 182.0)),
            (round(frames * 0.34), (0.26, 2.25, 0.32), (0.0, 0.0, 178.0)),
            (round(frames * 0.48), (0.28, 2.38, 0.35), (-8.0, 0.0, 165.0)),
            (round(frames * 0.72), (0.26, 2.42, 0.31), (-4.0, 0.0, 168.0)),
            (round(frames * 0.75), (0.26, 2.42, 0.31), (4.0, 0.0, 12.0)),
            (frames, (0.26, 2.42, 0.31), (7.0, 0.0, 8.0)),
        ]
        for f, pos, rot_d in k_keys:
            fc = max(1, min(frames, f))
            krishna.location = pos
            krishna.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
            krishna.keyframe_insert("location", frame=fc)
            krishna.keyframe_insert("rotation_euler", frame=fc)

    _build_spotted_calf(calf_mat, hoof_mat, frames=frames, coll=col_hero)
    _build_spiderweb_crack_overlay((0.0, 2.5, 0.31), black_crack_mat, frames=frames, coll=col_fx)
    _build_shadow_serpent_coils(black_crack_mat, serpent_eye_mat, frames=frames, coll=col_fx)

    # Golden sunset backlight + violet sky bounce fill + warm rim on Krishna face
    scene_kit.add_sun("Sunset_Key_Sun", rot_deg=(81.0, 6.0, 174.0), energy=5.8, color=(1.0, 0.64, 0.24), angle_deg=3.5, coll=col_lit)
    bounce_lgt = scene_kit.add_area_light(
        "Dusk_Violet_Bounce",
        loc=(-4.5, -3.5, 3.8),
        target=(0.0, 2.2, 1.0),
        energy=320.0,
        size=5.0,
        color=(0.48, 0.38, 0.88),
        coll=col_lit,
    )
    bounce_lgt.visible_glossy = False
    rim_lgt = scene_kit.add_area_light(
        "Warm_Sunset_Face_Rim",
        loc=(1.8, 5.5, 2.2),
        target=(0.25, 2.4, 1.35),
        energy=480.0,
        size=2.2,
        color=(1.0, 0.68, 0.26),
        coll=col_lit,
    )
    rim_lgt.visible_glossy = False

    scene_kit.add_volumetric_box(
        "Sunset_River_Haze",
        loc=(0.0, 10.0, 4.0),
        scale=(46.0, 48.0, 12.0),
        density=0.0055,
        color=(0.95, 0.58, 0.34, 1.0),
        anisotropy=0.65,
        coll=col_fx,
    )

    # Multi-beat camera matching REF-0009:
    # F1 (low rear follow) -> F2 (60 deg overhead tension reveal, hero_frame) -> F3 (tight shocked portrait)
    f_cut1 = max(2, round(frames * 0.36))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.74))
    hero_frame = max(f_cut1 + 1, min(f_cut2 - 1, round(frames * 0.56)))

    cam_data = bpy.data.cameras.new("Hero_Cam_REF0009")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam = bpy.data.objects.new("Hero_Cam_REF0009", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_beats = [
        # F1: Low rear follow over spotted calf & Krishna along stone causeway
        (1,           Vector((-0.92, -3.10, 0.92)), Vector((0.05, 4.20, 0.85)), 32.0, 3.2, -1.5),
        (f_cut1,      Vector((-0.82, -0.55, 0.96)), Vector((0.05, 6.40, 0.90)), 32.0, 3.2, -1.0),
        # F2: Steep 60-degree overhead reveal of spiderwebbing shadow cracks under feet
        (f_cut1 + 1,  Vector((-0.20, -1.90, 5.40)), Vector((0.0,  2.35, 0.32)), 26.0, 4.0,  0.0),
        (f_cut2,      Vector(( 0.15, -2.35, 6.20)), Vector((0.0,  2.40, 0.32)), 26.0, 4.0,  2.0),
        # F3: Tight sunset-rimmed shocked facial reaction close-up
        (f_cut2 + 1,  Vector(( 0.32,  1.28, 1.38)), Vector((0.26, 2.42, 1.36)), 68.0, 1.8, -1.0),
        (frames,      Vector(( 0.30,  1.34, 1.37)), Vector((0.26, 2.42, 1.36)), 72.0, 1.8,  0.0),
    ]
    for f, pos, tgt, lens_mm, fstop, roll_d in cam_beats:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)

        cam_data.lens = lens_mm
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_distance = max(0.5, (tgt - pos).length)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("aperture_fstop", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    # Set CONSTANT interpolation on cut boundary keyframes (supports Blender 4.x & 5.x layered actions)
    if cam.animation_data and cam.animation_data.action:
        act = cam.animation_data.action
        fcurves = list(getattr(act, "fcurves", []))
        for layer in getattr(act, "layers", []):
            for strip in getattr(layer, "strips", []):
                for bag in getattr(strip, "channelbags", []):
                    fcurves.extend(getattr(bag, "fcurves", []))
        for fc_curve in fcurves:
            for kp in fc_curve.keyframe_points:
                if int(round(kp.co[0])) in (f_cut1, f_cut2):
                    kp.interpolation = "CONSTANT"

    return hero_frame
