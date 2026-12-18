"""Bespoke scene module for REF-0028: Fractured Halo Ring & Flame Sword Slash Carousel.

Matches REF-0028_DfUPdookSGS.jpg & manifest spec:
- Slide 1 (hero_frame): Warrior centered before colossal fractured weathered bronze/iron
  halo ring, slashing a white-gold-to-vermilion flame sword diagonally from lower-left
  to upper-right against desaturated cool slate storm clouds.
- Slide 2: Tight expressive crimson-haired 3/4 bust portrait with intense warm orange
  blade rim bounce lighting the cheek, neck, and dark tattered cloak.
- Slide 3: Macro iron crossguard grip engulfed in swirling three-tier orange flame
  ribbons and drifting glowing embers.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _set_constant_cuts(cam: bpy.types.Object, cut_frames: tuple[int, ...]) -> None:
    if not cam.animation_data or not cam.animation_data.action:
        return
    act = cam.animation_data.action
    fcurves = list(getattr(act, "fcurves", []))
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                fcurves.extend(getattr(bag, "fcurves", []))
    for fc_curve in fcurves:
        for kp in fc_curve.keyframe_points:
            if int(round(kp.co[0])) in cut_frames:
                kp.interpolation = "CONSTANT"


def _make_three_tier_flame_mat(name: str = "Mat_ThreeTier_Flame") -> bpy.types.Material:
    """Three-tier flame ramp: incandescent white-yellow core -> vermilion orange -> dark ash."""
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    scene_kit._set_bsdf(bsdf, "Roughness", 0.45)

    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["UV"], sep.inputs["Vector"])

    ns = nt.nodes.new("ShaderNodeTexNoise")
    ns.inputs["Scale"].default_value = 7.5
    ns.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], ns.inputs["Vector"])

    mix_fac = nt.nodes.new("ShaderNodeMath")
    mix_fac.operation = "MULTIPLY"
    nt.links.new(sep.outputs["X"], mix_fac.inputs[0])
    nt.links.new(ns.outputs["Fac"], mix_fac.inputs[1])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.08
    ramp.color_ramp.elements[0].color = (0.04, 0.015, 0.015, 1.0)  # dark ash edge
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (1.0, 0.96, 0.72, 1.0)     # incandescent white-gold core
    e_mid = ramp.color_ramp.elements.new(0.36)
    e_mid.color = (0.98, 0.24, 0.03, 1.0)                          # vermilion ember orange
    nt.links.new(mix_fac.outputs["Value"], ramp.inputs["Fac"])

    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    if "Emission Color" in bsdf.inputs:
        nt.links.new(ramp.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 14.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return m


def _build_fractured_halo_ring(
    center: tuple[float, float, float],
    radius: float,
    bronze_mat: bpy.types.Material,
    glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build colossal weathered fractured sandstone/bronze ring halo with spiky cardinal flares."""
    root = bpy.data.objects.new("Colossal_Fractured_Halo", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    bm = bmesh.new()
    rng = random.Random(2801)
    segs = 38
    for i in range(segs):
        # Leave deliberate fracture gaps matching the shattered halo silhouette
        if i in (6, 7, 17, 26, 33):
            continue
        a = (i / segs) * math.tau
        seg_len = radius * (math.tau / segs) * rng.uniform(0.72, 1.02)
        thick_r = rng.uniform(0.28, 0.44)
        jitter_r = radius + rng.uniform(-0.10, 0.10)
        pos = Vector((math.cos(a) * jitter_r, rng.uniform(-0.08, 0.08), math.sin(a) * jitter_r))
        mat_s = (
            Matrix.Translation(pos)
            @ Matrix.Rotation(-(a + math.pi * 0.5), 4, "Y")
            @ Matrix.Rotation(rng.uniform(-0.07, 0.07), 4, "X")
            @ Matrix.Diagonal((seg_len, 0.34, thick_r, 1.0))
        )
        bmesh.ops.create_cube(bm, size=1.0, matrix=mat_s)

    # Cardinal sun-flare spikes radiating from the fractured halo ring
    for ang_deg, spike_len in ((0, 1.8), (90, 2.2), (180, 1.8), (270, 1.5), (45, 1.1), (135, 1.2)):
        ar = math.radians(ang_deg)
        pos = Vector((math.cos(ar) * (radius + spike_len * 0.42), 0.0, math.sin(ar) * (radius + spike_len * 0.42)))
        mat_sp = (
            Matrix.Translation(pos)
            @ Matrix.Rotation(-(ar - math.pi * 0.5), 4, "Y")
        )
        bmesh.ops.create_cone(
            bm,
            cap_ends=True,
            cap_tris=True,
            segments=6,
            radius1=0.28,
            radius2=0.02,
            depth=spike_len,
            matrix=mat_sp,
        )

    mesh = bpy.data.meshes.new("Fractured_Halo_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    halo = bpy.data.objects.new("Fractured_Halo_Body", mesh)
    bpy.context.scene.collection.objects.link(halo)
    scene_kit.link_to(halo, coll)
    halo.data.materials.append(bronze_mat)
    halo.parent = root

    # Subtle glowing inner ember arc behind fractured halo edge
    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius * 0.96,
        minor_radius=0.035,
        major_segments=48,
        minor_segments=8,
        location=(0.0, 0.14, 0.0),
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    rim = bpy.context.active_object
    rim.name = "Fractured_Halo_RimGlow"
    scene_kit.link_to(rim, coll)
    rim.data.materials.append(glow_mat)
    rim.parent = root
    return root


def _build_flame_greatsword(
    iron_mat: bpy.types.Material,
    core_mat: bpy.types.Material,
    flame_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build detailed iron crossguard greatsword + swirling three-tier flame ribbons."""
    sword_root = bpy.data.objects.new("Flame_Greatsword_Root", None)
    bpy.context.scene.collection.objects.link(sword_root)
    scene_kit.link_to(sword_root, coll)

    # Pommel, leather grip, heavy sculpted iron crossguard (macro detail for Slide 3)
    bm_hilt = bmesh.new()
    bmesh.ops.create_cone(
        bm_hilt, cap_ends=True, segments=10, radius1=0.065, radius2=0.03, depth=0.14,
        matrix=Matrix.Translation((0.0, 0.0, -0.42)),
    )
    bmesh.ops.create_cone(
        bm_hilt, cap_ends=True, segments=10, radius1=0.036, radius2=0.038, depth=0.42,
        matrix=Matrix.Translation((0.0, 0.0, -0.18)),
    )
    # Crossguard bar & curved quillons
    for side in (-1.0, 1.0):
        mat_q = (
            Matrix.Translation((side * 0.18, 0.0, 0.04))
            @ Matrix.Rotation(math.radians(side * 16.0), 4, "Y")
            @ Matrix.Diagonal((0.36, 0.065, 0.055, 1.0))
        )
        bmesh.ops.create_cube(bm_hilt, size=1.0, matrix=mat_q)
        mat_tip = (
            Matrix.Translation((side * 0.36, 0.0, 0.10))
            @ Matrix.Rotation(math.radians(side * -38.0), 4, "Y")
            @ Matrix.Diagonal((0.12, 0.04, 0.045, 1.0))
        )
        bmesh.ops.create_cube(bm_hilt, size=1.0, matrix=mat_tip)
    # Guard collar & central ridge
    bmesh.ops.create_cube(bm_hilt, size=1.0, matrix=Matrix.Translation((0.0, 0.0, 0.04)) @ Matrix.Diagonal((0.14, 0.11, 0.12, 1.0)))

    m_hilt = bpy.data.meshes.new("Sword_Iron_Hilt_Mesh")
    bm_hilt.to_mesh(m_hilt)
    bm_hilt.free()
    hilt_obj = bpy.data.objects.new("Sword_Iron_Crossguard", m_hilt)
    bpy.context.scene.collection.objects.link(hilt_obj)
    scene_kit.link_to(hilt_obj, coll)
    hilt_obj.data.materials.append(iron_mat)
    hilt_obj.parent = sword_root

    # Glowing white-gold incandescent blade core along +Z
    bm_blade = bmesh.new()
    bmesh.ops.create_cube(
        bm_blade, size=1.0,
        matrix=Matrix.Translation((0.0, 0.0, 1.42)) @ Matrix.Diagonal((0.09, 0.025, 2.72, 1.0)),
    )
    bmesh.ops.create_cone(
        bm_blade, cap_ends=True, segments=4, radius1=0.06, radius2=0.004, depth=0.45,
        matrix=Matrix.Translation((0.0, 0.0, 2.98)),
    )
    m_blade = bpy.data.meshes.new("Sword_Core_Blade_Mesh")
    bm_blade.to_mesh(m_blade)
    bm_blade.free()
    blade_obj = bpy.data.objects.new("Sword_Incandescent_Blade", m_blade)
    bpy.context.scene.collection.objects.link(blade_obj)
    scene_kit.link_to(blade_obj, coll)
    blade_obj.data.materials.append(core_mat)
    blade_obj.parent = sword_root

    # Swirling flame ribbons wrapping hilt & blade with UVs (U=1 at core, U=0 at edge)
    bm_fl = bmesh.new()
    uv_layer = bm_fl.loops.layers.uv.new("UVMap")
    for r_idx, (ang_off, rad_mul, z0, z1, width) in enumerate([
        (0.0,  0.22, -0.05, 3.05, 0.36),
        (2.1,  0.30,  0.08, 2.85, 0.44),
        (4.2,  0.18, -0.18, 1.65, 0.30),
        (1.0,  0.42,  0.35, 3.15, 0.55),
    ]):
        steps = 22
        prev_l, prev_r = None, None
        for s in range(steps + 1):
            t = s / steps
            z = z0 + (z1 - z0) * t
            ang = ang_off + t * math.tau * 1.45
            rad = rad_mul * (0.55 + 0.85 * math.sin(t * math.pi))
            cx = math.cos(ang) * rad
            cy = math.sin(ang) * rad
            w_t = width * (1.0 - 0.55 * t)
            vl = bm_fl.verts.new((cx * 0.35, cy * 0.35, z))
            vr = bm_fl.verts.new((cx + w_t * math.cos(ang + 0.8), cy + w_t * math.sin(ang + 0.8), z + 0.08))
            if prev_l is not None:
                f = bm_fl.faces.new((prev_l, prev_r, vr, vl))
                for lp, uv in zip(f.loops, [(1.0, t), (0.0, t), (0.0, t), (1.0, t)]):
                    lp[uv_layer].uv = uv
            prev_l, prev_r = vl, vr

    m_fl = bpy.data.meshes.new("Sword_Flame_Ribbons_Mesh")
    bm_fl.to_mesh(m_fl)
    bm_fl.free()
    flame_obj = bpy.data.objects.new("Sword_Flame_Ribbons", m_fl)
    bpy.context.scene.collection.objects.link(flame_obj)
    scene_kit.link_to(flame_obj, coll)
    flame_obj.data.materials.append(flame_mat)
    flame_obj.parent = sword_root

    # Diagonal lower-left -> upper-right heroic slash angle + subtle ascending slash sweep
    sword_root.location = (-1.65, -0.58, 0.25)
    sword_root.rotation_euler = Euler((math.radians(8.0), math.radians(-58.0), math.radians(-12.0)), "XYZ")
    sword_root.keyframe_insert("location", frame=1)
    sword_root.keyframe_insert("rotation_euler", frame=1)
    sword_root.location = (-1.45, -0.55, 0.36)
    sword_root.rotation_euler = Euler((math.radians(6.0), math.radians(-54.0), math.radians(-10.0)), "XYZ")
    sword_root.keyframe_insert("location", frame=max(2, round(frames * 0.40)))
    sword_root.keyframe_insert("rotation_euler", frame=frames)

    return sword_root, hilt_obj


def _build_warrior_silhouette_extras(
    cloak_mat: bpy.types.Material,
    hair_mat: bpy.types.Material,
    horn_mat: bpy.types.Material,
    hero: bpy.types.Object,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Attach tattered crimson-lined cape ribbons & twin crimson crown horns matching REF-0028."""
    inv_s = 1.0 / max(0.05, hero.scale[2])
    bm = bmesh.new()
    # Tattered flowing cloak shreds trailing left-rear
    for r_i, (z_off, length, drop, spread) in enumerate([
        (1.48, 2.2, 0.85, -0.25),
        (1.40, 1.9, 1.15,  0.20),
        (1.32, 1.6, 1.35, -0.45),
    ]):
        prev_a, prev_b = None, None
        for s in range(9):
            t = s / 8.0
            px = (-0.25 - t * length) * inv_s
            py = (0.15 + spread * t + 0.14 * math.sin(t * 4.5 + r_i)) * inv_s
            pz = (z_off - t * drop + 0.12 * math.sin(t * 3.0)) * inv_s
            w = (0.28 * (1.0 - 0.55 * t)) * inv_s
            va = bm.verts.new((px, py - w * 0.5, pz + w * 0.5))
            vb = bm.verts.new((px, py + w * 0.5, pz - w * 0.5))
            if prev_a is not None:
                bm.faces.new((prev_a, prev_b, vb, va))
            prev_a, prev_b = va, vb

    m_cl = bpy.data.meshes.new("Tattered_Cloak_Mesh")
    bm.to_mesh(m_cl)
    bm.free()
    cloak = bpy.data.objects.new("Warrior_Tattered_Cloak", m_cl)
    bpy.context.scene.collection.objects.link(cloak)
    scene_kit.link_to(cloak, coll)
    cloak.data.materials.append(cloak_mat)
    cloak.parent = hero

    # Twin dark-crimson horn tips & billowing crimson hair locks on head
    bm_h = bmesh.new()
    for side in (-1.0, 1.0):
        mat_hn = (
            Matrix.Translation((side * 0.11 * inv_s, -0.02 * inv_s, 1.84 * inv_s))
            @ Matrix.Rotation(math.radians(side * -28.0), 4, "Y")
            @ Matrix.Rotation(math.radians(-16.0), 4, "X")
        )
        bmesh.ops.create_cone(
            bm_h, cap_ends=True, segments=8,
            radius1=0.028 * inv_s, radius2=0.004 * inv_s, depth=0.22 * inv_s,
            matrix=mat_hn,
        )
    m_hn = bpy.data.meshes.new("Crimson_Horns_Mesh")
    bm_h.to_mesh(m_hn)
    bm_h.free()
    horns = bpy.data.objects.new("Warrior_Crimson_Horns", m_hn)
    bpy.context.scene.collection.objects.link(horns)
    scene_kit.link_to(horns, coll)
    horns.data.materials.append(horn_mat)
    horns.parent = hero

    # Billowing crimson hair strands trailing behind right/left cheek for Slide 2 portrait
    bm_hair = bmesh.new()
    for hx, hy, hz, tilt in ((-0.14, 0.05, 1.66, -24.0), (0.14, 0.06, 1.64, 22.0), (-0.08, 0.10, 1.60, -14.0)):
        mat_l = (
            Matrix.Translation((hx * inv_s, hy * inv_s, hz * inv_s))
            @ Matrix.Rotation(math.radians(tilt), 4, "Y")
        )
        bmesh.ops.create_cone(
            bm_hair, cap_ends=True, segments=6,
            radius1=0.045 * inv_s, radius2=0.005 * inv_s, depth=0.45 * inv_s,
            matrix=mat_l,
        )
    m_hair = bpy.data.meshes.new("Crimson_HairLocks_Mesh")
    bm_hair.to_mesh(m_hair)
    bm_hair.free()
    hair = bpy.data.objects.new("Warrior_Crimson_Hair", m_hair)
    bpy.context.scene.collection.objects.link(hair)
    scene_kit.link_to(hair, coll)
    hair.data.materials.append(hair_mat)
    hair.parent = hero

    # Subtle wind flutter on cloak across carousel
    for idx in range(5):
        f = 1 + round((idx / 4) * (frames - 1))
        cloak.rotation_euler = Euler((math.radians(4.0 * math.sin(idx * 1.5)), 0.0, math.radians(5.0 * math.cos(idx * 1.2))), "XYZ")
        cloak.keyframe_insert("rotation_euler", frame=f)


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0028_StormBackdrop")
    col_hero = scene_kit.make_collection("REF0028_WarriorHalo")
    col_fx = scene_kit.make_collection("REF0028_FlameEmbers")
    col_lit = scene_kit.make_collection("REF0028_LightsCam")

    # Desaturated cool stormy slate clouds background contrasting fiery orange sword
    scene_kit.setup_world_sky(
        horizon_col=(0.24, 0.23, 0.26, 1.0),
        mid_col=(0.15, 0.17, 0.21, 1.0),
        zenith_col=(0.06, 0.08, 0.12, 1.0),
        strength=0.95,
        sun_dir=(-0.35, 0.85, 0.35),
        sun_col=(0.85, 0.72, 0.60, 1.0),
        sun_glow_power=16.0,
    )

    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Fractured_Halo_Bronze",
        (0.08, 0.06, 0.05, 1.0),
        (0.28, 0.20, 0.14, 1.0),
        (0.55, 0.40, 0.26, 1.0),
        roughness=0.52,
        metallic=0.65,
        bump_strength=0.38,
    )
    mat_iron = scene_kit.make_painterly_mat(
        "Mat_Dark_Iron_Hilt",
        (0.03, 0.03, 0.035, 1.0),
        (0.10, 0.10, 0.12, 1.0),
        (0.24, 0.24, 0.27, 1.0),
        roughness=0.34,
        metallic=0.88,
        bump_strength=0.22,
    )
    mat_core = scene_kit.make_emissive_mat("Mat_Sword_Core_WhiteGold", (1.0, 0.94, 0.68, 1.0), strength=22.0)
    mat_flame = _make_three_tier_flame_mat()
    mat_ember = scene_kit.make_emissive_mat("Mat_Ember_Orange", (1.0, 0.36, 0.04, 1.0), strength=16.0)
    mat_cloak = scene_kit.make_painterly_mat(
        "Mat_Tattered_Cloak",
        (0.02, 0.02, 0.025, 1.0),
        (0.08, 0.03, 0.035, 1.0),
        (0.26, 0.04, 0.04, 1.0),
        roughness=0.85,
    )
    mat_hair = scene_kit.make_painterly_mat(
        "Mat_Crimson_Hair",
        (0.08, 0.015, 0.02, 1.0),
        (0.28, 0.04, 0.05, 1.0),
        (0.52, 0.09, 0.09, 1.0),
        roughness=0.55,
    )
    mat_horn = scene_kit.make_emissive_mat("Mat_Crimson_Horns", (0.72, 0.06, 0.09, 1.0), strength=3.5)
    mat_slate_ruin = scene_kit.make_flat_mat("Mat_Slate_Ruin", (0.12, 0.13, 0.16, 1.0), roughness=0.90)

    # Stormy slate ground & jagged ruin silhouettes below
    scene_kit.add_terrain("Storm_Ground", size=140.0, subdivisions=48, hill_amp=1.8, seed=28, mat=mat_slate_ruin, coll=col_env)
    _build_fractured_halo_ring(
        center=(0.0, 2.2, 2.55),
        radius=3.55,
        bronze_mat=mat_bronze,
        glow_mat=mat_ember,
        coll=col_hero,
    )

    hero = scene_kit.import_hero(
        "karna",
        "Hero_Flame_Warrior",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 12.0),
        target_height=1.85,
        ground=True,
        coll=col_hero,
    )
    if hero is not None:
        _build_warrior_silhouette_extras(mat_cloak, mat_hair, mat_horn, hero, frames, col_hero)

    sword_root, hilt_obj = _build_flame_greatsword(mat_iron, mat_core, mat_flame, frames, col_fx)

    # Drifting orange embers rising from sword blade and iron crossguard grip
    scene_kit.add_animated_particles(
        "Sword_Ember",
        count=64,
        origin_box=((-2.2, 1.4), (-1.1, 0.2), (0.3, 2.8)),
        vel_range=((0.4, 1.6), (-0.2, 0.2), (0.6, 2.2)),
        radius=0.028,
        mat=mat_ember,
        frames=frames,
        seed=2808,
        streak_scale=(0.8, 0.8, 2.2),
        coll=col_fx,
    )

    # Desaturated slate smoke volume + intense warm orange blade bounce lights
    scene_kit.add_volumetric_box(
        "Storm_Slate_Volume",
        loc=(0.0, 4.0, 4.5),
        scale=(36.0, 32.0, 16.0),
        density=0.0085,
        color=(0.34, 0.36, 0.42, 1.0),
        anisotropy=0.55,
        coll=col_env,
    )
    scene_kit.add_area_light(
        "Storm_Cool_Key",
        loc=(-4.5, -5.0, 7.0),
        target=(0.0, 0.5, 2.0),
        energy=420.0,
        size=7.0,
        color=(0.68, 0.76, 0.92),
        coll=col_lit,
    )
    # Warm fiery blade bounce on hero face/chest & iron crossguard
    scene_kit.add_point_light("Blade_Bounce_Chest", loc=(-0.2, -0.85, 1.15), energy=550.0, color=(1.0, 0.45, 0.08), radius=0.45, coll=col_lit)
    scene_kit.add_point_light("Blade_Bounce_Tip", loc=(0.85, -0.25, 2.25), energy=750.0, color=(1.0, 0.72, 0.22), radius=0.6, coll=col_lit)
    scene_kit.add_area_light(
        "Halo_Rim_Backlight",
        loc=(0.5, 4.5, 3.8),
        target=(0.0, 0.0, 1.8),
        energy=900.0,
        size=5.0,
        color=(1.0, 0.42, 0.14),
        coll=col_lit,
    )

    # 3-Slide Carousel Camera (S1 wide action -> S2 3/4 bust portrait -> S3 macro iron hilt)
    f_s2 = max(2, round(frames * 0.36))
    f_s3 = max(f_s2 + 2, round(frames * 0.68))
    hero_frame = max(1, min(f_s2 - 1, round(frames * 0.22)))

    cam_data = bpy.data.cameras.new("Hero_Cam_REF0028")
    cam_data.clip_start = 0.05
    cam_data.clip_end = 400.0
    cam_data.dof.use_dof = True
    cam = bpy.data.objects.new("Hero_Cam_REF0028", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    hilt_world = sword_root.location + Vector((0.0, 0.0, 0.05))
    cam_slides = [
        # S1: Dynamic tilted wide framing hero centered before colossal fractured halo & diagonal flame sword
        (1,        Vector(( 0.25, -7.25, 1.35)), Vector((0.0,  0.4, 2.05)), 26.0, 4.0, -7.5),
        (f_s2 - 1, Vector(( 0.10, -6.80, 1.42)), Vector((0.0,  0.4, 2.12)), 26.0, 4.0, -5.5),
        # S2: Tight expressive 3/4 bust portrait with warm blade rim bounce & crimson hair
        (f_s2,     Vector((-0.68, -1.62, 1.56)), Vector((0.02, 0.0, 1.58)), 65.0, 2.2,  4.0),
        (f_s3 - 1, Vector((-0.62, -1.52, 1.58)), Vector((0.02, 0.0, 1.60)), 68.0, 2.2,  5.5),
        # S3: Macro iron crossguard grip engulfed in drifting orange embers & flame ribbons
        (f_s3,     hilt_world + Vector((-0.35, -1.35, 0.10)), hilt_world + Vector((0.15, 0.0, 0.15)), 85.0, 2.0, -12.0),
        (frames,   hilt_world + Vector((-0.28, -1.20, 0.14)), hilt_world + Vector((0.20, 0.0, 0.20)), 88.0, 2.0, -10.0),
    ]
    for f, pos, tgt, lens_mm, fstop, roll_d in cam_slides:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.lens = lens_mm
        cam_data.dof.aperture_fstop = fstop
        cam_data.dof.focus_distance = max(0.3, (tgt - pos).length)
        cam_data.keyframe_insert("lens", frame=fc)
        cam_data.dof.keyframe_insert("aperture_fstop", frame=fc)
        cam_data.dof.keyframe_insert("focus_distance", frame=fc)

    _set_constant_cuts(cam, (f_s2 - 1, f_s3 - 1))
    return hero_frame
