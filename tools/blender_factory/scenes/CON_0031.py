"""Bespoke scene module for CON-0031: Vajra vs. Agneyastra Color Duel (EP01 / S7).

Matches CON-0031 spec & REF-0011_Demr62Ez2-b.jpg:
- Wide lateral 35mm chariot sky clash splitting frame warmth across dark storm dust:
  Left side: Karna's Kaurava chariot (`SM_krk_bhishma_chariot` + `SM_krk_horse_team`
  + `karna_fulldraw`) raising a blazing amber-orange Agneyastra fireball & fire stream.
  Right side: Arjuna's chariot (`SM_krk_arjuna_chariot` + `SM_krk_horse_team` +
  `SM_krk_ape_banner` + `arjuna`) dashing left firing a jagged electric-cyan Vajra
  lightning arrow & piercing cyan beam.
- Coiled dash -> 2-frame jagged starburst collision shockwave -> expanding sparks.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_jagged_arc(
    name: str,
    p0: tuple[float, float, float],
    p1: tuple[float, float, float],
    jag: float,
    thickness: float,
    mat: bpy.types.Material,
    seed: int,
    parent_obj: bpy.types.Object | None,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    rng = random.Random(seed)
    cdata = bpy.data.curves.new(name, "CURVE")
    cdata.dimensions = "3D"
    cdata.bevel_depth = thickness
    cdata.bevel_resolution = 1
    sp = cdata.splines.new("POLY")
    segs = 12
    sp.points.add(segs)
    v0, v1 = Vector(p0), Vector(p1)
    for i in range(segs + 1):
        u = i / segs
        pos = v0.lerp(v1, u)
        if 0 < i < segs:
            pos += Vector((rng.uniform(-jag * 0.4, jag * 0.4), rng.uniform(-jag * 0.3, jag * 0.3), rng.uniform(-jag, jag)))
        sp.points[i].co = (pos.x, pos.y, pos.z, 1.0)
    obj = bpy.data.objects.new(name, cdata)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    cdata.materials.append(mat)
    if parent_obj:
        obj.parent = parent_obj
    return obj


def _build_collision_starburst(
    center: tuple[float, float, float],
    cyan_mat: bpy.types.Material,
    amber_mat: bpy.types.Material,
    white_mat: bpy.types.Material,
    f_impact: int,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    root = bpy.data.objects.new("Clash_Starburst_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = center

    rng = random.Random(3111)
    for idx, (count, r_in, r_out, mat_use) in enumerate((
        (18, 0.25, 2.8, white_mat),
        (22, 0.40, 4.4, cyan_mat),
        (20, 0.45, 4.6, amber_mat),
    )):
        bm = bmesh.new()
        for i in range(count):
            ang = (i / count) * math.tau + idx * 0.17
            length = r_out * rng.uniform(0.65, 1.35)
            w = rng.uniform(0.14, 0.34)
            dv = Vector((math.cos(ang), rng.uniform(-0.1, 0.1), math.sin(ang)))
            pv = Vector((-math.sin(ang), 0.0, math.cos(ang))) * w
            bm.faces.new((bm.verts.new(dv * r_in - pv), bm.verts.new(dv * r_in + pv), bm.verts.new(dv * length)))
        mesh = bpy.data.meshes.new(f"Clash_Starburst_Layer_{idx}_Mesh")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"Clash_Starburst_Layer_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_use)
        obj.parent = root

    for f, sc in ((1, 0.001), (max(2, f_impact - 1), 0.001), (f_impact, 1.25), (min(frames, f_impact + 1), 1.45), (min(frames, f_impact + 3), 0.001)):
        root.scale = (sc, sc, sc)
        root.keyframe_insert("scale", frame=f)
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0031_StormSky")
    col_left = scene_kit.make_collection("CON0031_Agneyastra_Left")
    col_right = scene_kit.make_collection("CON0031_Vajra_Right")
    col_vfx = scene_kit.make_collection("CON0031_Clash_VFX")
    col_lit = scene_kit.make_collection("CON0031_Lights_Cam")

    f_dash = max(3, round(frames * 0.28))
    f_impact = max(f_dash + 4, round(frames * 0.72))
    hero_frame = max(f_dash + 1, f_impact - 2)

    # Stormy midnight indigo Kurukshetra twilight sky
    scene_kit.setup_world_sky(
        horizon_col=(0.06, 0.04, 0.12, 1.0),
        mid_col=(0.018, 0.020, 0.065, 1.0),
        zenith_col=(0.006, 0.008, 0.030, 1.0),
        strength=0.60,
    )

    mat_dust_ground = scene_kit.make_painterly_mat(
        "Mat_Storm_Kurukshetra",
        (0.012, 0.010, 0.020, 1.0),
        (0.038, 0.032, 0.055, 1.0),
        (0.085, 0.070, 0.110, 1.0),
        roughness=0.88,
        bump_strength=0.35,
    )
    mat_fire_core = scene_kit.make_emissive_mat("Mat_Agneyastra_Core", (1.0, 0.88, 0.35, 1.0), strength=26.0)
    mat_fire_amber = scene_kit.make_emissive_mat("Mat_Agneyastra_Amber", (1.0, 0.36, 0.04, 1.0), strength=18.0)
    mat_cyan_beam = scene_kit.make_emissive_mat("Mat_Vajra_Cyan", (0.06, 0.86, 1.0, 1.0), strength=24.0)
    mat_white_core = scene_kit.make_emissive_mat("Mat_Vajra_WhiteCore", (0.92, 0.99, 1.0, 1.0), strength=36.0)

    scene_kit.add_terrain("Kurukshetra_StormPlain", size=180.0, subdivisions=48, hill_amp=1.2, seed=31, mat=mat_dust_ground, coll=col_env)

    # ------------------------------------------------------------------
    # LEFT (-X): Agneyastra Chariot + Raised Amber Fireball & Fire Stream
    # ------------------------------------------------------------------
    left_rig = bpy.data.objects.new("Left_Agneyastra_Chariot_Rig", None)
    bpy.context.scene.collection.objects.link(left_rig)
    scene_kit.link_to(left_rig, col_left)

    ch_l = scene_kit.import_mesh("SM_krk_bhishma_chariot", "Kaurava_Chariot_L", loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, -90.0), target_height=5.2, coll=col_left)
    if ch_l:
        ch_l.parent = left_rig
    hs_l = scene_kit.import_mesh("SM_krk_horse_team", "Kaurava_Horses_L", loc=(3.8, 0.0, 0.0), rot_deg=(0.0, -10.0, -90.0), target_height=2.3, coll=col_left)
    if hs_l:
        hs_l.parent = left_rig
    karna = scene_kit.import_hero("karna_fulldraw", "Karna_Agneyastra", loc=(-0.2, 0.0, 1.35), rot_deg=(0.0, 0.0, -90.0), target_height=1.95, coll=col_left)
    if karna:
        karna.parent = left_rig

    # Blazing Amber Fireball Orb raised above left chariot
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.95, location=(-0.5, -0.3, 4.4))
    fire_orb = bpy.context.active_object
    fire_orb.name = "Agneyastra_Fireball_Orb"
    fire_orb.data.materials.append(mat_fire_core)
    scene_kit.link_to(fire_orb, col_left)
    fire_orb.parent = left_rig

    for r_idx, (r_maj, tilt) in enumerate(((1.35, 25.0), (1.75, -35.0))):
        bpy.ops.mesh.primitive_torus_add(major_radius=r_maj, minor_radius=0.055, major_segments=40, location=(-0.5, -0.3, 4.4), rotation=(math.radians(tilt), math.radians(40.0), 0.0))
        corona = bpy.context.active_object
        corona.name = f"Agneyastra_Corona_{r_idx}"
        corona.data.materials.append(mat_fire_amber)
        scene_kit.link_to(corona, col_left)
        corona.parent = left_rig

    scene_kit.key_transform(left_rig, 1, frames, loc_start=(-8.2, 0.4, 0.2), loc_end=(-5.8, 0.2, 0.8))

    # Surging Agneyastra Fire Beam from Left -> Center Collision
    fire_beam = scene_kit.add_energy_trail("Agneyastra_Fire_Stream", (-6.2, 0.0, 4.2), (-0.1, 0.0, 3.8), arc_lift=0.45, radius=0.28, mat=mat_fire_amber, coll=col_vfx)
    for f, sc_x in ((1, 0.02), (f_dash, 0.25), (f_impact - 1, 1.0), (frames, 0.85)):
        fire_beam.scale = (sc_x, 1.0, 1.0)
        fire_beam.keyframe_insert("scale", frame=f)

    # ------------------------------------------------------------------
    # RIGHT (+X): Vajra Chariot + Jagged Cyan Lightning Arrow Dash
    # ------------------------------------------------------------------
    right_rig = bpy.data.objects.new("Right_Vajra_Chariot_Rig", None)
    bpy.context.scene.collection.objects.link(right_rig)
    scene_kit.link_to(right_rig, col_right)

    ch_r = scene_kit.import_mesh("SM_krk_arjuna_chariot", "Pandava_Chariot_R", loc=(0.0, 0.0, 0.0), rot_deg=(0.0, 0.0, 90.0), target_height=5.4, coll=col_right)
    if ch_r:
        ch_r.parent = right_rig
    hs_r = scene_kit.import_mesh("SM_krk_horse_team", "Pandava_Horses_R", loc=(-3.8, 0.0, 0.0), rot_deg=(0.0, 12.0, 90.0), target_height=2.3, coll=col_right)
    if hs_r:
        hs_r.parent = right_rig
    ban_r = scene_kit.import_mesh("SM_krk_ape_banner", "Pandava_Ape_Banner", loc=(0.8, 0.0, 1.7), rot_deg=(0.0, 0.0, 90.0), target_height=5.8, coll=col_right)
    if ban_r:
        ban_r.parent = right_rig
    arjuna = scene_kit.import_hero("arjuna", "Arjuna_Vajra", loc=(-0.2, 0.0, 1.35), rot_deg=(0.0, 0.0, 90.0), target_height=1.90, coll=col_right)
    if arjuna:
        arjuna.parent = right_rig

    scene_kit.key_transform(right_rig, 1, frames, loc_start=(8.6, -0.3, 0.2), loc_end=(5.8, -0.1, 0.9))

    # Jagged Cyan Lightning Arrow + Piercing Beam streaking Right -> Center
    vajra_root = bpy.data.objects.new("Vajra_Lightning_Arrow_Root", None)
    bpy.context.scene.collection.objects.link(vajra_root)
    scene_kit.link_to(vajra_root, col_vfx)

    arrow_mesh = scene_kit.import_mesh("BowArrow", "Vajra_Divine_Arrow", loc=(0.0, 0.0, 0.0), rot_deg=(0.0, -90.0, 0.0), target_size=2.2, ground=False, mat=mat_white_core, coll=col_vfx)
    if arrow_mesh:
        arrow_mesh.parent = vajra_root

    for a_idx in range(6):
        _build_jagged_arc(
            f"Vajra_Bolt_{a_idx}",
            (0.0, 0.0, 0.0),
            (4.8, 0.0, 0.0),
            jag=0.45 + 0.12 * a_idx,
            thickness=0.055 if a_idx < 2 else 0.03,
            mat=mat_white_core if a_idx == 0 else mat_cyan_beam,
            seed=310 + a_idx,
            parent_obj=vajra_root,
            coll=col_vfx,
        )

    scene_kit.key_transform(vajra_root, 1, f_dash, loc_start=(5.6, 0.0, 3.6), loc_end=(5.2, 0.0, 3.65))
    scene_kit.key_transform(vajra_root, f_dash, f_impact, loc_start=(5.2, 0.0, 3.65), loc_end=(0.2, 0.0, 3.8))
    scene_kit.key_transform(vajra_root, f_impact, frames, loc_start=(0.2, 0.0, 3.8), loc_end=(-0.4, 0.0, 3.85))

    # 2-frame starburst collision shockwave at midpoint
    _build_collision_starburst((0.0, 0.0, 3.8), mat_cyan_beam, mat_fire_amber, mat_white_core, f_impact, frames, col_vfx)

    # Dual contrasting emissive keys (Amber left vs Cyan right) in dark dust
    scene_kit.add_area_light("Amber_Key_Left", loc=(-7.2, -3.2, 5.2), target=(-5.0, 0.0, 2.4), energy=3600.0, size=5.0, color=(1.0, 0.42, 0.08), coll=col_lit)
    scene_kit.add_area_light("Cyan_Key_Right", loc=(7.2, -3.2, 5.2), target=(5.0, 0.0, 2.4), energy=3600.0, size=5.0, color=(0.08, 0.82, 1.0), coll=col_lit)
    scene_kit.add_point_light("Collision_Flash_Point", loc=(0.0, -1.5, 3.8), energy=2200.0, color=(0.85, 0.94, 1.0), radius=0.8, coll=col_lit)

    # Storm dust volume
    scene_kit.add_volumetric_box("Storm_Dust_Volume", loc=(0.0, 0.0, 4.5), scale=(42.0, 28.0, 14.0), density=0.011, color=(0.42, 0.46, 0.62, 1.0), anisotropy=0.62, coll=col_env)

    # Sparks flying from both elemental sides
    scene_kit.add_animated_particles("Amber_Spark", 32, ((-7.5, -2.5), (-1.5, 1.5), (2.2, 5.2)), ((1.5, 4.2), (-0.8, 0.8), (-0.6, 1.6)), 0.045, mat_fire_amber, frames=frames, seed=31, streak_scale=(2.4, 0.3, 0.3), coll=col_vfx)
    scene_kit.add_animated_particles("Cyan_Spark", 36, ((2.5, 7.5), (-1.5, 1.5), (2.2, 5.2)), ((-4.5, -1.8), (-0.8, 0.8), (-0.6, 1.6)), 0.042, mat_cyan_beam, frames=frames, seed=32, streak_scale=(2.8, 0.3, 0.3), coll=col_vfx)

    # Wide lateral 35mm clash camera
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0031",
        loc_start=(0.0, -17.2, 2.9),
        loc_end=(0.0, -15.4, 3.2),
        target_start=(0.0, 0.0, 3.2),
        target_end=(0.0, 0.0, 3.4),
        lens_mm=35.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=1.5,
        shake_amp=0.035,
        fstop=3.5,
        coll=col_lit,
    )

    return hero_frame
