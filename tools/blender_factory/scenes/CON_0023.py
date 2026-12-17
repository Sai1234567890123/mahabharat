"""Bespoke scene module for CON-0023: Golden Astra Eye-Leading Trail (EP01 — Duel Airspace).

Matches REF-0008_DdTgmcXhVrp.jpg & manifest spec:
- Steep upward 24mm over-the-shoulder (OTS) camera tucked just behind and below
  a leaping/aiming hero (`karna_fulldraw`) whose glowing golden bowstring and
  sweeping Astra ribbon trail lead the viewer's eye diagonally upward into a
  cold desaturated slate swirling storm mist vortex.
- High contrast lighting: cold desaturated slate storm sky & clouds vs intense
  bright molten gold foreground bow arc, martial spin-rings, and OTS shoulder rim.
- Real assets: `karna_fulldraw`, `SM_krk_great_bow`, `BowArrow`,
  `SM_krk_arrow_cluster`, `SM_krk_conch`, `SM_Dwaraka_gold_shikhara_0`,
  `SM_krk_arjuna_chariot`.
- Animation: circular rhythmic martial arc leap -> full-draw golden blaze
  (hero_frame) -> explosive airborne Astra release & shockwave ring pulse.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_astra_ribbon_trail(
    name: str,
    pts: list[tuple[float, float, float]],
    width_start: float,
    width_end: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a continuous glowing tapered golden Astra eye-leading trail ribbon."""
    curve_data = bpy.data.curves.new(name, "CURVE")
    curve_data.dimensions = "3D"
    curve_data.bevel_depth = width_start
    curve_data.bevel_resolution = 4
    curve_data.use_fill_caps = True

    spline = curve_data.splines.new("NURBS")
    spline.points.add(len(pts) - 1)
    for idx, (pt, co) in enumerate(zip(spline.points, pts)):
        t = idx / max(1, len(pts) - 1)
        pt.co = (co[0], co[1], co[2], 1.0)
        # Taper softly toward the distant storm vortex
        pt.radius = max(0.18, 1.0 - t * (1.0 - width_end / max(1e-4, width_start)))
    spline.use_endpoint_u = True
    spline.order_u = min(4, len(pts))

    obj = bpy.data.objects.new(name, curve_data)
    bpy.context.scene.collection.objects.link(obj)
    curve_data.materials.append(mat)
    return scene_kit.link_to(obj, coll)


def _build_swirling_storm_vortex(
    center: tuple[float, float, float],
    cloud_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build cold desaturated swirling slate storm clouds high in duel airspace."""
    vortex = bpy.data.objects.new("Storm_Vortex_Swirl", None)
    bpy.context.scene.collection.objects.link(vortex)
    scene_kit.link_to(vortex, coll)
    vortex.location = center

    rng = random.Random(2308)
    for arm in range(3):
        for step in range(9):
            t = step / 8.0
            ang = arm * (math.tau / 3.0) + t * 2.6
            rad = 3.2 + t * 14.5
            px = math.cos(ang) * rad
            py = math.sin(ang) * rad * 0.75
            pz = t * 8.5 + rng.uniform(-1.2, 1.2)
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=rng.uniform(2.0, 3.8) * (0.7 + t * 0.6),
                location=(px, py, pz),
            )
            c = bpy.context.active_object
            c.name = f"StormVortex_Cloud_{arm}_{step:02d}"
            c.scale = (1.6, 1.1, 0.48)
            c.rotation_euler = Euler((0.0, 0.0, ang + 0.6), "XYZ")
            bpy.ops.object.shade_smooth()

            bm = bmesh.new()
            bm.from_mesh(c.data)
            ox, oy = rng.uniform(0, 30), rng.uniform(0, 30)
            for v in bm.verts:
                v.co *= 1.0 + 0.25 * math.sin((v.co.x + ox) * 1.2) * math.cos((v.co.y + oy) * 1.1)
            bm.normal_update()
            bm.to_mesh(c.data)
            bm.free()

            c.data.materials.append(cloud_mat)
            scene_kit.link_to(c, coll)
            c.parent = vortex

    scene_kit.key_transform(vortex, 1, frames, rot_start_deg=(12.0, 0.0, 0.0), rot_end_deg=(12.0, 0.0, 28.0))
    return vortex


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0023_SlateStormSky")
    col_hero = scene_kit.make_collection("CON0023_AirborneHero")
    col_vfx = scene_kit.make_collection("CON0023_GoldenAstraArc")
    col_lit = scene_kit.make_collection("CON0023_Lights")

    # Cold desaturated slate background storm sky
    scene_kit.setup_world_sky(
        horizon_col=(0.08, 0.10, 0.13, 1.0),
        mid_col=(0.045, 0.058, 0.080, 1.0),
        zenith_col=(0.015, 0.022, 0.036, 1.0),
        strength=0.68,
        sun_dir=(0.25, 0.85, 0.45),
        sun_col=(0.56, 0.64, 0.76, 1.0),
        sun_glow_power=14.0,
    )

    mat_slate_earth = scene_kit.make_painterly_mat("Mat_Cold_SlateGround", (0.02, 0.024, 0.032, 1.0), (0.06, 0.072, 0.09, 1.0), (0.14, 0.16, 0.20, 1.0), roughness=0.90)
    mat_storm_cloud = scene_kit.make_painterly_mat("Mat_Slate_StormCloud", (0.025, 0.032, 0.044, 1.0), (0.08, 0.095, 0.12, 1.0), (0.20, 0.23, 0.28, 1.0), roughness=0.94, bump_strength=0.38, noise_scale=2.5)
    mat_gold_hero = scene_kit.make_painterly_mat("Mat_Hero_GoldArmor", (0.14, 0.08, 0.02, 1.0), (0.58, 0.38, 0.10, 1.0), (1.0, 0.86, 0.36, 1.0), roughness=0.30, metallic=0.82)
    mat_bow_arc = scene_kit.make_emissive_mat("Mat_Golden_AstraArc", (1.0, 0.80, 0.24, 1.0), strength=14.0)
    mat_arc_core = scene_kit.make_emissive_mat("Mat_Golden_AstraCore", (1.0, 0.95, 0.72, 1.0), strength=24.0)
    mat_spark = scene_kit.make_emissive_mat("Mat_Golden_AstraSpark", (1.0, 0.74, 0.20, 1.0), strength=16.0)

    # Distant battlefield ground & temple/chariot silhouettes far below duel airspace
    scene_kit.add_terrain("Duel_Abyss_Ground", size=220.0, subdivisions=56, hill_amp=2.4, seed=23, mat=mat_slate_earth, coll=col_env)
    scene_kit.import_mesh("SM_Dwaraka_gold_shikhara_0", "Abyss_Temple_Spire", loc=(12.0, 28.0, 0.0), rot_deg=(0, 0, -24), target_height=14.0, mat=mat_slate_earth, coll=col_env)
    scene_kit.import_mesh("SM_krk_arjuna_chariot", "Abyss_Chariot", loc=(-9.0, 18.0, 0.0), rot_deg=(0, 0, 38), target_height=5.5, mat=mat_slate_earth, coll=col_env)
    scene_kit.import_mesh("SM_krk_conch", "Abyss_Conch", loc=(-4.0, 6.0, 0.2), rot_deg=(15, 10, -35), target_height=0.65, mat=mat_slate_earth, coll=col_env)

    # Swirling cold desaturated slate storm vortex overhead
    vortex_center = (1.8, 16.0, 15.5)
    _build_swirling_storm_vortex(vortex_center, mat_storm_cloud, frames, col_env)

    # Leaping / aiming hero in foreground airspace (`karna_fulldraw`) facing away/upward for 24mm OTS
    hero_root = bpy.data.objects.new("CON0023_LeapingHero_Pivot", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)

    hero = scene_kit.import_hero(
        "karna_fulldraw",
        "Hero_Karna_AirborneAim",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(-22.0, 6.0, 185.0),
        target_height=1.92,
        ground=False,
        coll=col_hero,
    )
    if hero:
        hero.parent = hero_root

    # Oversized ornate Gandiva/Vijaya bow + quiver + glowing arrow aligned with aim vector
    bow = scene_kit.import_mesh(
        "SM_krk_great_bow",
        "Hero_Gandiva_Vijaya_Bow",
        loc=(0.38, 0.45, 0.55),
        rot_deg=(-28.0, 14.0, 18.0),
        target_size=1.85,
        ground=False,
        mat=mat_gold_hero,
        coll=col_hero,
    )
    if bow:
        bow.parent = hero_root

    quiver = scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Hero_Back_Quiver",
        loc=(-0.18, -0.18, 0.48),
        rot_deg=(-24.0, -28.0, 15.0),
        target_height=0.95,
        ground=False,
        mat=mat_gold_hero,
        coll=col_hero,
    )
    if quiver:
        quiver.parent = hero_root

    # Glowing Golden Bowstring Arc & Circular Rhythmic Martial Rings around leaping hero
    bowstring_arc = scene_kit.add_energy_trail(
        "Gandiva_Glowing_Bowstring",
        p0=(0.12, 0.25, -0.15),
        p1=(0.68, 0.72, 1.32),
        arc_lift=-0.26,
        radius=0.024,
        mat=mat_arc_core,
        coll=col_vfx,
    )
    bowstring_arc.parent = hero_root

    for r_idx, (rad, rz, rx) in enumerate([(0.95, 0.2, 22.0), (1.28, -0.25, -18.0)]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=0.022,
            major_segments=40,
            minor_segments=8,
            location=(0.0, 0.15, rz),
            rotation=(math.radians(rx), math.radians(15.0), 0.0),
        )
        m_ring = bpy.context.active_object
        m_ring.name = f"Martial_Arc_Ring_{r_idx}"
        m_ring.data.materials.append(mat_bow_arc)
        scene_kit.link_to(m_ring, col_vfx)
        m_ring.parent = hero_root
        scene_kit.key_transform(m_ring, 1, frames, rot_start_deg=(rx, 15.0, 0.0), rot_end_deg=(rx, 15.0, 190.0 if r_idx == 0 else -160.0))

    # Animate hero leaping upward through circular martial arc into poised full-draw aim
    f_lock = max(2, round(frames * 0.44))
    f_release = max(f_lock + 2, round(frames * 0.70))
    hero_waypoints = [
        (1,         (0.0, -1.2, 3.4),  (-14.0, -10.0, 135.0)),
        (f_lock,    (0.0,  0.0, 5.2),  (-22.0,   6.0, 185.0)),
        (f_release, (0.05, 0.2, 5.45), (-24.0,   8.0, 188.0)),
        (frames,    (0.10, 0.35, 5.6), (-20.0,   5.0, 182.0)),
    ]
    for fc, loc, rot_d in hero_waypoints:
        fc_c = max(1, min(frames, fc))
        hero_root.location = loc
        hero_root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_d), "XYZ")
        hero_root.keyframe_insert("location", frame=fc_c)
        hero_root.keyframe_insert("rotation_euler", frame=fc_c)

    # Eye-leading Golden Astra Ribbon Trail soaring from hero's bow up into the swirling storm vortex
    trail_pts = [
        (0.32, 0.38, 5.75),
        (0.75, 2.60, 7.60),
        (0.55, 5.80, 10.40),
        (1.35, 10.20, 13.80),
        (1.85, 15.50, 17.20),
    ]
    trail_main = _build_astra_ribbon_trail("Golden_Astra_EyeTrail_Main", trail_pts, 0.14, 0.025, mat_arc_core, col_vfx)
    trail_halo = _build_astra_ribbon_trail(
        "Golden_Astra_EyeTrail_Halo",
        [(p[0] + 0.08, p[1], p[2] - 0.08) for p in trail_pts],
        0.26,
        0.045,
        mat_bow_arc,
        col_vfx,
    )

    # Drawn -> Released glowing Astra arrow flying upward along the eye-leading path
    astra_arrow = scene_kit.import_mesh("BowArrow", "Golden_Astra_Arrow", loc=(0.45, 0.65, 5.95), rot_deg=(-48.0, 0.0, -12.0), target_size=1.35, ground=False, mat=mat_arc_core, coll=col_vfx)
    if astra_arrow:
        scene_kit.key_transform(astra_arrow, 1, f_release, loc_start=(0.38, 0.55, 5.82), loc_end=(0.45, 0.72, 6.02))
        scene_kit.key_transform(astra_arrow, f_release, frames, loc_start=(0.45, 0.72, 6.02), loc_end=(1.85, 15.5, 17.2))

    # Shockwave release ring expanding on arrow release
    bpy.ops.mesh.primitive_torus_add(major_radius=1.2, minor_radius=0.06, location=(0.52, 0.85, 6.15), rotation=(math.radians(48.0), 0.0, math.radians(-12.0)))
    shock_ring = bpy.context.active_object
    shock_ring.name = "Astra_Release_Shockwave"
    shock_ring.data.materials.append(mat_bow_arc)
    scene_kit.link_to(shock_ring, col_vfx)
    shock_ring.scale = (0.05, 0.05, 0.05)
    shock_ring.keyframe_insert("scale", frame=max(1, f_release - 1))
    shock_ring.scale = (3.8, 3.8, 3.8)
    shock_ring.keyframe_insert("scale", frame=frames)

    # High-contrast lighting: cold desaturated slate background vs bright gold foreground arc
    scene_kit.add_sun("Cold_Storm_TopFill", rot_deg=(28.0, -18.0, 40.0), energy=2.4, color=(0.54, 0.66, 0.88), angle_deg=6.0, coll=col_lit)
    scene_kit.add_area_light("Slate_Sky_Bounce", loc=(-6.0, 8.0, 12.0), target=(0.0, 1.0, 5.5), energy=650.0, size=10.0, color=(0.45, 0.58, 0.78), coll=col_lit)

    # Intense warm golden foreground arc light illuminating hero's shoulders, crown & Gandiva bow
    scene_kit.add_point_light("Foreground_GoldenArc_Key", loc=(0.55, 0.85, 5.95), energy=950.0, color=(1.0, 0.78, 0.26), radius=0.45, coll=col_lit)
    scene_kit.add_area_light("Hero_OTS_GoldRim", loc=(1.8, 1.6, 7.2), target=(0.0, 0.0, 5.3), energy=750.0, size=2.2, color=(1.0, 0.76, 0.28), coll=col_lit)

    # Atmospheric storm mist & rising golden embers along the eye-leading bow trail
    scene_kit.add_volumetric_box("Duel_Storm_Mist", loc=(0.5, 8.0, 11.0), scale=(32.0, 32.0, 24.0), density=0.011, color=(0.38, 0.46, 0.58, 1.0), anisotropy=0.64, coll=col_vfx)
    scene_kit.add_animated_particles(
        "Astra_Trail_Sparks",
        count=56,
        origin_box=((-0.6, 1.6), (0.0, 9.0), (4.8, 12.5)),
        vel_range=((-0.4, 0.5), (1.8, 4.2), (1.4, 3.6)),
        radius=0.028,
        mat=mat_spark,
        frames=frames,
        seed=2308,
        streak_scale=(0.22, 0.22, 3.6),
        coll=col_vfx,
    )

    # Steep upward 24mm Over-The-Shoulder (OTS) camera behind leaping/aiming hero
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0023",
        loc_start=(-0.78, -2.55, 3.45),
        loc_end=(-0.62, -1.65, 4.45),
        target_start=(0.55, 4.20, 7.80),
        target_end=(1.10, 7.50, 11.40),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=-8.0,
        roll_end_deg=-4.5,
        shake_amp=0.018,
        fstop=2.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.56))
