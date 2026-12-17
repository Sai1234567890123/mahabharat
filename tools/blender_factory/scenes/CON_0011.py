"""Bespoke scene module for CON-0011: Spinning Uttariya Silk Slash Trail (EP01 Duel Beat).

Matches REF-0004_DgIYGMptlPV.jpg (rows 1-2 dynamic ribbon dodge) & manifest spec:
- Rapid close-quarters spear/sword dodge leaving sculpted curved ivory-gold & crimson
  silk uttariya ribbons and crisp metallic/cyan motion slash arcs around the Maharathi silhouette.
- Opposing lunging spearman (`shalya`) thrusting past the spinning warrior on a moonlit
  stone courtyard terrace flanked by battle wreckage and sparks.
- Oblique 35mm tight follow camera with dramatic Dutch angle sweep & high-contrast rim light.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_helical_uttariya_ribbon(
    name: str,
    radius_start: float,
    radius_end: float,
    turns: float,
    height_drop: float,
    width: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a sweeping helical silk uttariya ribbon wrapping dynamically around the spinning hero."""
    bm = bmesh.new()
    segs = 28
    prev_a, prev_b = None, None
    for i in range(segs + 1):
        u = i / segs
        ang = u * turns * math.tau
        rad = radius_start + (radius_end - radius_start) * (u ** 0.85)
        cx = math.cos(ang) * rad
        cy = math.sin(ang) * rad
        cz = 1.42 - u * height_drop + 0.16 * math.sin(u * math.pi * 2.5)
        w_cur = width * (0.65 + 0.65 * math.sin(u * math.pi))
        va = bm.verts.new((cx, cy, cz + w_cur * 0.5))
        vb = bm.verts.new((cx * 0.94, cy * 0.94, cz - w_cur * 0.5))
        if prev_a is not None:
            bm.faces.new((prev_a, prev_b, vb, va))
        prev_a, prev_b = va, vb

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    return obj


def _build_metallic_slash_arc(
    name: str,
    r_inner: float,
    r_outer: float,
    arc_deg: float,
    tilt_deg: tuple[float, float, float],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a razor-sharp tapered crescent smear slash arc around the duelists."""
    bm = bmesh.new()
    segs = 18
    arc_rad = math.radians(arc_deg)
    prev_i, prev_o = None, None
    for s in range(segs + 1):
        u = s / segs
        ang = (u - 0.5) * arc_rad
        taper = math.sin(u * math.pi) ** 0.6
        r_out_cur = r_inner + (r_outer - r_inner) * taper
        vi = bm.verts.new((math.cos(ang) * r_inner, math.sin(ang) * r_inner, 0.0))
        vo = bm.verts.new((math.cos(ang) * r_out_cur, math.sin(ang) * r_out_cur, 0.02 * taper))
        if prev_i is not None:
            bm.faces.new((prev_i, prev_o, vo, vi))
        prev_i, prev_o = vi, vo

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in tilt_deg), "XYZ")
    obj.data.materials.append(mat)
    return obj


def _build_war_spear(name: str, length: float, shaft_mat: bpy.types.Material, tip_mat: bpy.types.Material, coll: bpy.types.Collection) -> bpy.types.Object:
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.025, depth=length, rotation=(math.radians(90.0), 0.0, 0.0))
    shaft = bpy.context.active_object
    shaft.name = f"{name}_Shaft"
    scene_kit.link_to(shaft, coll)
    shaft.data.materials.append(shaft_mat)
    shaft.parent = root

    bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.075, radius2=0.004, depth=0.48, location=(0.0, -length * 0.5 - 0.22, 0.0), rotation=(math.radians(-90.0), 0.0, 0.0))
    tip = bpy.context.active_object
    tip.name = f"{name}_Blade"
    scene_kit.link_to(tip, coll)
    tip.data.materials.append(tip_mat)
    tip.parent = root
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0011_Duel_Ground")
    col_chars = scene_kit.make_collection("CON0011_Warriors_Silk")
    col_fx = scene_kit.make_collection("CON0011_Slash_Sparks")
    col_lit = scene_kit.make_collection("CON0011_Lights_Cam")

    # Deep nocturnal teal-indigo & crimson-noir battle night sky matching REF-0004 rows 1-2
    scene_kit.setup_world_sky(
        horizon_col=(0.04, 0.14, 0.18, 1.0),
        mid_col=(0.015, 0.045, 0.075, 1.0),
        zenith_col=(0.006, 0.010, 0.028, 1.0),
        strength=0.90,
        sun_dir=(-0.45, 0.80, 0.40),
        sun_col=(0.55, 0.88, 1.0, 1.0),
        sun_glow_power=24.0,
    )

    floor_mat = scene_kit.make_painterly_mat(
        "Mat_Duel_Dark_Stone",
        (0.012, 0.016, 0.024, 1.0),
        (0.038, 0.052, 0.068, 1.0),
        (0.095, 0.125, 0.145, 1.0),
        roughness=0.44,
        bump_strength=0.25,
    )
    silk_ivory_mat = scene_kit.make_painterly_mat(
        "Mat_Silk_Uttariya_Ivory",
        (0.32, 0.26, 0.22, 1.0),
        (0.84, 0.78, 0.70, 1.0),
        (1.0, 0.96, 0.88, 1.0),
        roughness=0.34,
        emission_col=(0.65, 0.78, 0.90, 1.0),
        emission_strength=0.18,
    )
    silk_crimson_mat = scene_kit.make_painterly_mat(
        "Mat_Silk_Uttariya_Crimson",
        (0.18, 0.015, 0.025, 1.0),
        (0.58, 0.045, 0.065, 1.0),
        (0.95, 0.22, 0.14, 1.0),
        roughness=0.38,
    )
    slash_cyan_mat = scene_kit.make_emissive_mat("Mat_Metallic_Slash_Cyan", (0.62, 0.94, 1.0, 1.0), strength=14.0)
    slash_crimson_mat = scene_kit.make_emissive_mat("Mat_Slash_Crimson", (1.0, 0.22, 0.14, 1.0), strength=9.5)
    steel_mat = scene_kit.make_flat_mat("Mat_Spear_Steel", (0.85, 0.92, 1.0, 1.0), roughness=0.14, metallic=0.96)
    shaft_mat = scene_kit.make_flat_mat("Mat_Spear_Shaft", (0.04, 0.025, 0.018, 1.0), roughness=0.65)
    spark_mat = scene_kit.make_emissive_mat("Mat_Blade_Sparks", (1.0, 0.78, 0.35, 1.0), strength=22.0)

    # Dark battle ground + wrecked chariot & distant column silhouettes
    scene_kit.add_terrain("Duel_Stone_Floor", size=140.0, subdivisions=48, hill_amp=0.8, seed=44, mat=floor_mat, coll=col_env)
    scene_kit.import_mesh("SM_krk_chariot_wreck", "Bg_Wreck", loc=(-7.5, 6.5, 0.0), rot_deg=(0.0, 0.0, 38.0), target_height=2.6, mat=floor_mat, coll=col_env)
    scene_kit.import_mesh("SM_krk_ape_banner", "Bg_Broken_Banner", loc=(6.5, 8.2, 0.0), rot_deg=(12.0, -8.0, -24.0), target_height=5.2, mat=floor_mat, coll=col_env)

    hero_frame = max(2, min(frames, round(frames * 0.54)))

    # Dodging Maharathi Hero (Karna/Arjuna rig) spinning swiftly away from spear thrust
    spin_root = bpy.data.objects.new("Maharathi_Dodge_Root", None)
    bpy.context.scene.collection.objects.link(spin_root)
    scene_kit.link_to(spin_root, col_chars)

    hero = scene_kit.import_hero(
        "karna",
        "Maharathi_Hero",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=1.86,
        ground=True,
        coll=col_chars,
    )
    if hero is not None:
        hero.parent = spin_root

    # Counter-slash blade in hero's hand
    hero_blade = _build_war_spear("Hero_Counter_Blade", 1.35, shaft_mat, steel_mat, col_chars)
    hero_blade.parent = spin_root
    hero_blade.location = (0.42, -0.25, 1.18)
    hero_blade.rotation_euler = Euler((math.radians(15.0), math.radians(-22.0), math.radians(35.0)), "XYZ")

    # Swirling multi-layered silk uttariya trails wrapping the spinning warrior
    ribbon_ivory = _build_helical_uttariya_ribbon("Uttariya_Silk_Ivory", 0.42, 1.65, 1.35, 0.95, 0.44, silk_ivory_mat, col_chars)
    ribbon_ivory.parent = spin_root
    ribbon_crimson = _build_helical_uttariya_ribbon("Uttariya_Silk_Crimson", 0.36, 1.48, 1.15, 0.78, 0.28, silk_crimson_mat, col_chars)
    ribbon_crimson.parent = spin_root
    ribbon_crimson.rotation_euler = Euler((0.0, 0.0, math.radians(145.0)), "XYZ")

    # Rapid snappy spin-dodge keyframe choreography
    dodge_keys = [
        (1,                    (-0.55, 0.35, 0.0),  (6.0, -8.0, -15.0)),
        (round(frames * 0.28), (-0.10, 0.15, 0.24), (16.0, 14.0, 135.0)),
        (hero_frame,           ( 0.45, -0.20, 0.32),(18.0, 22.0, 265.0)),
        (round(frames * 0.78), ( 0.85, -0.45, 0.06),(10.0, 8.0, 355.0)),
        (frames,               ( 1.05, -0.55, 0.0), ( 4.0, 0.0, 375.0)),
    ]
    for f, pos, rot_d in dodge_keys:
        fc = max(1, min(frames, f))
        spin_root.location = pos
        spin_root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        spin_root.keyframe_insert("location", frame=fc)
        spin_root.keyframe_insert("rotation_euler", frame=fc)

    # Lunging spear attacker charging in from right-rear (+X, +Y) across the dodge path
    attacker = scene_kit.import_hero(
        "shalya",
        "Lunging_Spear_Attacker",
        loc=(1.9, 1.8, 0.0),
        rot_deg=(18.0, 0.0, 42.0),
        target_height=1.92,
        ground=True,
        coll=col_chars,
    )
    if attacker is not None:
        scene_kit.key_transform(
            attacker,
            1,
            frames,
            loc_start=(2.6, 2.4, 0.0),
            loc_end=(0.2, 0.4, 0.0),
            rot_start_deg=(12.0, 0.0, 40.0),
            rot_end_deg=(24.0, 0.0, 48.0),
        )
        inv_a = 1.0 / max(0.05, attacker.scale[0])
        spear = _build_war_spear("Attacker_War_Spear", 3.2, shaft_mat, steel_mat, col_chars)
        spear.parent = attacker
        spear.scale = (inv_a, inv_a, inv_a)
        spear.location = (-0.25 * inv_a, -0.55 * inv_a, 1.15 * inv_a)
        spear.rotation_euler = Euler((math.radians(6.0), 0.0, math.radians(-12.0)), "XYZ")

    # Crisp curved metallic & crimson smear slash arcs slicing around the spinning silhouette
    for idx, (r_in, r_out, arc_d, tilt, mat_u, f_pop) in enumerate([
        (1.05, 1.95, 165.0, (18.0, -24.0, -35.0), slash_cyan_mat, round(frames * 0.32)),
        (1.25, 2.25, 140.0, (-22.0, 16.0, 110.0), slash_crimson_mat, hero_frame),
        (0.95, 1.75, 120.0, (8.0, 32.0, 215.0), slash_cyan_mat, round(frames * 0.65)),
    ]):
        arc = _build_metallic_slash_arc(f"Smear_Slash_Arc_{idx:02d}", r_in, r_out, arc_d, tilt, mat_u, col_fx)
        arc.location = (0.25, -0.05, 1.25)
        for f, sc in ((1, 0.001), (max(2, f_pop - 3), 0.001), (f_pop, 1.12), (min(frames, f_pop + 8), 0.001)):
            arc.scale = (sc, sc, sc)
            arc.keyframe_insert("scale", frame=f)

    # Flying hot metallic blade sparks at clash burst
    scene_kit.add_animated_particles(
        "Blade_Spark",
        count=48,
        origin_box=((-0.6, 0.9), (-0.6, 0.8), (0.8, 1.8)),
        vel_range=((-3.8, 3.8), (-3.8, 2.5), (0.6, 3.2)),
        radius=0.025,
        mat=spark_mat,
        frames=frames,
        seed=1104,
        streak_scale=(0.25, 0.25, 3.8),
        coll=col_fx,
    )

    # High-contrast rim lights carving spinning silk ribbon & metallic edges
    scene_kit.add_area_light(
        "Teal_Cyan_Silk_Rim",
        loc=(-3.8, 4.2, 3.4),
        target=(0.3, 0.0, 1.25),
        energy=3600.0,
        size=3.2,
        color=(0.38, 0.90, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Crimson_Amber_Counter_Rim",
        loc=(4.2, 2.8, 2.6),
        target=(0.3, 0.0, 1.25),
        energy=3200.0,
        size=3.0,
        color=(1.0, 0.34, 0.14),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Subtle_Front_Edge_Fill",
        loc=(-1.5, -5.2, 1.8),
        target=(0.3, 0.0, 1.2),
        energy=320.0,
        size=4.5,
        color=(0.45, 0.62, 0.85),
        coll=col_lit,
    )

    scene_kit.add_volumetric_box(
        "Night_Duel_Haze",
        loc=(0.0, 1.0, 3.0),
        scale=(26.0, 26.0, 10.0),
        density=0.008,
        color=(0.24, 0.56, 0.68, 1.0),
        anisotropy=0.68,
        coll=col_fx,
    )

    # Oblique 35mm tight follow camera sweeping around the spinning dodge
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0011",
        loc_start=(-2.45, -4.65, 1.45),
        loc_end=( 1.65, -4.25, 1.08),
        target_start=(0.15, 0.25, 1.20),
        target_end=(0.55, -0.15, 1.28),
        lens_mm=35.0,
        frames=frames,
        roll_start_deg=11.0,
        roll_end_deg=-7.5,
        shake_amp=0.020,
        fstop=2.4,
        coll=col_lit,
    )

    return hero_frame
