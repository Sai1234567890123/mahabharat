"""REF-0004: High-contrast 2D/3D cel-styled Sakuga combat beat over deep crimson dusk battlefield."""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _make_cel_silhouette_mat(
    name: str,
    dark_col: tuple[float, float, float, float] = (0.010, 0.012, 0.020, 1.0),
    rim_tint: tuple[float, float, float, float] = (0.045, 0.025, 0.035, 1.0),
) -> bpy.types.Material:
    return scene_kit.make_painterly_mat(
        name,
        dark_col=dark_col,
        mid_col=(dark_col[0] * 1.4, dark_col[1] * 1.4, dark_col[2] * 1.5, 1.0),
        bright_col=rim_tint,
        roughness=0.68,
        metallic=0.22,
        bump_strength=0.14,
        noise_scale=7.0,
    )


def _add_crescent_slash_arc(
    name: str,
    center: tuple[float, float, float],
    radius: float,
    arc_deg: float,
    max_width: float,
    thickness: float,
    rot_deg: tuple[float, float, float],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a razor-tapered Sakuga crescent smear slash arc via bmesh."""
    bm = bmesh.new()
    segs = 28
    half_rad = math.radians(arc_deg * 0.5)
    ring_pairs: list[tuple] = []

    for i in range(segs + 1):
        t = i / segs
        ang = -half_rad + t * 2.0 * half_rad
        # Taper cleanly to sharp points at both ends
        taper = math.sin(math.pi * t) ** 0.75
        w = max(0.008, max_width * taper)
        z_t = max(0.004, thickness * taper)
        r_in = radius - w * 0.55
        r_out = radius + w * 0.45

        nx, ny = math.cos(ang), math.sin(ang)
        v_out_top = bm.verts.new((nx * r_out, ny * r_out, z_t))
        v_out_bot = bm.verts.new((nx * r_out, ny * r_out, -z_t))
        v_in_mid = bm.verts.new((nx * r_in, ny * r_in, 0.0))
        ring_pairs.append((v_out_top, v_out_bot, v_in_mid))

    for i in range(segs):
        a_t, a_b, a_i = ring_pairs[i]
        b_t, b_b, b_i = ring_pairs[i + 1]
        bm.faces.new((a_t, b_t, b_b, a_b))
        bm.faces.new((a_i, b_i, b_t, a_t))
        bm.faces.new((a_b, b_b, b_i, a_i))

    bm.normal_update()
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")
    obj.visible_shadow = False
    obj.data.materials.append(mat)
    scene_kit.link_to(obj, coll)
    return obj


def _key_slash_whip(
    obj: bpy.types.Object,
    rot_start_deg: tuple[float, float, float],
    rot_end_deg: tuple[float, float, float],
    f_start: int,
    f_peak: int,
    f_end: int,
    frames: int,
) -> None:
    """Animate a snappy Sakuga smear slash whip across the impact window."""
    obj.scale = (0.15, 0.15, 0.15)
    obj.rotation_euler = Euler(tuple(math.radians(a) for a in rot_start_deg), "XYZ")
    obj.keyframe_insert("scale", frame=1)
    obj.keyframe_insert("rotation_euler", frame=1)

    if f_start > 1:
        obj.scale = (0.2, 0.2, 0.2)
        obj.keyframe_insert("scale", frame=f_start)

    obj.scale = (1.18, 1.18, 1.18)
    obj.rotation_euler = Euler(
        tuple(math.radians(a + (b - a) * 0.55) for a, b in zip(rot_start_deg, rot_end_deg)),
        "XYZ",
    )
    obj.keyframe_insert("scale", frame=f_peak)
    obj.keyframe_insert("rotation_euler", frame=f_peak)

    if f_end < frames:
        obj.scale = (0.85, 0.85, 0.85)
        obj.rotation_euler = Euler(tuple(math.radians(b) for b in rot_end_deg), "XYZ")
        obj.keyframe_insert("scale", frame=f_end)
        obj.keyframe_insert("rotation_euler", frame=f_end)

    obj.scale = (0.08, 0.08, 0.08)
    obj.keyframe_insert("scale", frame=frames)


def _add_jagged_silhouette_crags(mat: bpy.types.Material, coll: bpy.types.Collection) -> None:
    """Add dark foreground flanking soldier silhouettes framing the crimson dusk horizon."""
    for name, x, y, rot_z, h in (
        ("FG_Left_Guard_Sil", -3.9, 0.2, 118.0, 2.15),
        ("FG_Right_Guard_Sil", 3.8, 0.3, -122.0, 2.20),
    ):
        scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            name,
            loc=(x, y, 0.0),
            rot_deg=(0.0, 0.0, rot_z),
            target_height=h,
            ground=True,
            mat=mat,
            coll=coll,
        )


def build(spec: dict, frames: int = 48) -> int:
    env_coll = scene_kit.make_collection("Env")
    hero_coll = scene_kit.make_collection("Hero")
    crowd_coll = scene_kit.make_collection("Crowd")
    vfx_coll = scene_kit.make_collection("VFX")
    lights_coll = scene_kit.make_collection("Lights")
    cam_coll = scene_kit.make_collection("Cam")

    f_peak = max(4, min(frames - 4, round(frames * 0.48)))

    # 1. Deep crimson-red dusk sky over dark battlefield silhouettes
    world = scene_kit.setup_world_sky(
        horizon_col=(0.48, 0.014, 0.018, 1.0),
        mid_col=(0.22, 0.008, 0.018, 1.0),
        zenith_col=(0.018, 0.004, 0.014, 1.0),
        strength=0.72,
        sun_dir=(-0.22, 0.94, 0.16),
        sun_col=(0.88, 0.08, 0.04, 1.0),
        sun_glow_power=12.0,
    )
    # Keyframe mid-clip sky impact flare
    bg_node = world.node_tree.nodes.get("Background")
    if bg_node:
        s_in = bg_node.inputs["Strength"]
        for f, val in ((1, 0.70), (f_peak - 4, 0.78), (f_peak, 1.18), (f_peak + 5, 0.78), (frames, 0.70)):
            s_in.default_value = val
            s_in.keyframe_insert("default_value", frame=max(1, min(frames, f)))

    # Light crimson battlefield haze
    scene_kit.add_volumetric_box(
        name="Battlefield_Crimson_Haze",
        loc=(0.0, 9.0, 5.5),
        scale=(75.0, 55.0, 18.0),
        density=0.0045,
        color=(0.65, 0.08, 0.08, 1.0),
        anisotropy=0.50,
        coll=vfx_coll,
    )

    # 2. High-contrast dark cel/silhouette & vivid Sakuga emissive materials
    ground_mat = scene_kit.make_painterly_mat(
        "Mat_Dark_Battleground",
        dark_col=(0.005, 0.004, 0.007, 1.0),
        mid_col=(0.010, 0.006, 0.010, 1.0),
        bright_col=(0.022, 0.010, 0.014, 1.0),
        roughness=0.95,
        metallic=0.0,
        bump_strength=0.18,
        noise_scale=7.0,
    )
    sil_mat = _make_cel_silhouette_mat("Mat_Soldier_Silhouette", (0.006, 0.007, 0.012, 1.0), (0.025, 0.014, 0.022, 1.0))
    arjuna_mat = _make_cel_silhouette_mat("Mat_Arjuna_DarkCel", (0.012, 0.018, 0.032, 1.0), (0.04, 0.14, 0.22, 1.0))
    karna_mat = _make_cel_silhouette_mat("Mat_Karna_DarkCel", (0.020, 0.010, 0.012, 1.0), (0.18, 0.04, 0.03, 1.0))

    cyan_slash_mat = scene_kit.make_emissive_mat("Mat_Electric_Cyan_Slash", (0.02, 0.72, 1.0, 1.0), strength=6.5)
    cyan_core_mat = scene_kit.make_emissive_mat("Mat_Cyan_White_Core", (0.55, 0.95, 1.0, 1.0), strength=11.0)
    crimson_slash_mat = scene_kit.make_emissive_mat("Mat_Crimson_Slash", (1.0, 0.025, 0.055, 1.0), strength=6.2)
    silk_white_cyan_mat = scene_kit.make_emissive_mat("Mat_Silk_Cyan_Trail", (0.12, 0.65, 0.88, 1.0), strength=2.6)
    silk_crimson_mat = scene_kit.make_emissive_mat("Mat_Silk_Crimson_Trail", (0.88, 0.05, 0.08, 1.0), strength=2.4)
    spark_cyan_mat = scene_kit.make_emissive_mat("Mat_Spark_Cyan", (0.08, 0.86, 1.0, 1.0), strength=9.5)
    spark_amber_mat = scene_kit.make_emissive_mat("Mat_Spark_CrimsonAmber", (1.0, 0.28, 0.04, 1.0), strength=8.5)

    # 3. Battlefield ground, crags, wreckage & background Kaurava soldier silhouettes
    scene_kit.add_terrain("Crimson_Battlefield", size=160.0, subdivisions=64, hill_amp=2.0, seed=11, mat=ground_mat, coll=env_coll)
    _add_jagged_silhouette_crags(sil_mat, env_coll)

    scene_kit.import_mesh(
        "SM_krk_chariot_wreck",
        "BG_Chariot_Wreck",
        loc=(-7.5, 13.5, 0.0),
        rot_deg=(0.0, 8.0, 32.0),
        target_height=2.1,
        ground=True,
        mat=sil_mat,
        coll=env_coll,
    )
    scene_kit.import_mesh(
        "SM_krk_arrow_cluster",
        "Ground_Arrows_Cluster",
        loc=(5.4, 10.5, 0.0),
        rot_deg=(0.0, 0.0, -25.0),
        target_height=1.6,
        ground=True,
        mat=sil_mat,
        coll=env_coll,
    )

    rng = random.Random(404)
    soldier_spots = [
        (-8.2, 10.5, 35.0), (-5.8, 12.8, 18.0), (-3.5, 15.2, -12.0), (-1.2, 16.5, 8.0),
        (1.6, 15.8, -22.0), (4.1, 13.4, -38.0), (6.8, 11.2, -45.0), (8.9, 14.5, -15.0),
    ]
    for i, (sx, sy, srot) in enumerate(soldier_spots):
        s_obj = scene_kit.import_mesh(
            "SM_krk_kaurava_soldier",
            f"BG_Soldier_{i:02d}",
            loc=(sx, sy, 0.0),
            rot_deg=(0.0, 0.0, srot),
            target_height=rng.uniform(1.78, 2.02),
            ground=True,
            mat=sil_mat,
            coll=crowd_coll,
        )
        if s_obj:
            scene_kit.key_transform(
                s_obj,
                1,
                frames,
                loc_start=(sx, sy, 0.0),
                loc_end=(sx + rng.uniform(-0.4, 0.4), sy + rng.uniform(-0.3, 0.3), 0.0),
            )

    # 4. Hero Duelists: Arjuna dashing in from left vs Karna at full draw on right
    arjuna = scene_kit.import_hero(
        "arjuna",
        "Hero_Arjuna_Duel",
        loc=(-2.4, 4.2, 0.0),
        rot_deg=(0.0, 0.0, 96.0),
        target_height=1.92,
        ground=True,
        mat=arjuna_mat,
        coll=hero_coll,
    )
    if arjuna:
        scene_kit.key_transform(
            arjuna,
            1,
            frames,
            loc_start=(-3.1, 4.4, 0.0),
            loc_end=(-1.25, 3.85, 0.0),
            rot_start_deg=(0.0, 8.0, 104.0),
            rot_end_deg=(0.0, -5.0, 78.0),
        )

    # Sleek glowing electric-cyan astral bow/blade carried in Arjuna's dash
    arjuna_bow = scene_kit.import_mesh(
        "BowArrow",
        "Arjuna_Cyan_BowArrow",
        loc=(-1.7, 4.0, 1.1),
        rot_deg=(12.0, -8.0, 86.0),
        target_size=1.15,
        ground=False,
        mat=cyan_slash_mat,
        coll=hero_coll,
    )
    if arjuna_bow:
        scene_kit.key_transform(
            arjuna_bow,
            1,
            frames,
            loc_start=(-2.65, 4.25, 1.05),
            loc_end=(-0.95, 3.70, 1.18),
            rot_start_deg=(10.0, -14.0, 92.0),
            rot_end_deg=(18.0, 10.0, 74.0),
        )

    karna = scene_kit.import_hero(
        "karna_fulldraw",
        "Hero_Karna_FullDraw",
        loc=(2.2, 3.9, 0.0),
        rot_deg=(0.0, 0.0, 192.0),
        target_height=1.95,
        ground=True,
        mat=karna_mat,
        coll=hero_coll,
    )
    if karna:
        scene_kit.key_transform(
            karna,
            1,
            frames,
            loc_start=(2.8, 3.8, 0.0),
            loc_end=(1.45, 4.15, 0.0),
            rot_start_deg=(0.0, 0.0, 196.0),
            rot_end_deg=(0.0, -4.0, 176.0),
        )

    # Blazing crimson arrow streaks flying from Karna's bow across clash zone
    for idx, (p0, p1) in enumerate([
        ((1.35, 3.95, 1.32), (-1.4, 4.05, 1.25)),
        ((1.55, 4.08, 1.46), (-1.2, 3.88, 1.52)),
    ]):
        arrow_beam = scene_kit.add_energy_trail(
            f"Crimson_Arrow_Streak_{idx}",
            p0=p0,
            p1=p1,
            arc_lift=0.06,
            radius=0.016,
            mat=crimson_slash_mat,
            coll=vfx_coll,
        )
        arrow_beam.scale = (0.2, 0.2, 0.2)
        arrow_beam.keyframe_insert("scale", frame=1)
        arrow_beam.scale = (1.0, 1.0, 1.0)
        arrow_beam.keyframe_insert("scale", frame=f_peak)
        arrow_beam.scale = (0.35, 0.35, 0.35)
        arrow_beam.keyframe_insert("scale", frame=frames)

    # 5. Flowing white/cyan & crimson uttariya ribbon trails billowing behind each warrior
    ribbon_defs = [
        ("Arjuna_Ribbon_A", (-1.8, 4.0, 1.45), (-4.2, 4.6, 1.85), 0.55, 0.024, silk_white_cyan_mat),
        ("Arjuna_Ribbon_B", (-1.7, 4.1, 1.05), (-3.9, 4.5, 0.85), -0.35, 0.018, cyan_slash_mat),
        ("Karna_Ribbon_A", (1.9, 4.0, 1.48), (4.3, 4.4, 1.92), 0.52, 0.024, silk_crimson_mat),
        ("Karna_Ribbon_B", (1.8, 3.9, 1.02), (4.0, 4.2, 0.82), -0.32, 0.018, crimson_slash_mat),
    ]
    for rname, p0, p1, lift, rad, rmat in ribbon_defs:
        rib = scene_kit.add_energy_trail(rname, p0=p0, p1=p1, arc_lift=lift, radius=rad, mat=rmat, coll=vfx_coll)
        scene_kit.key_transform(rib, 1, frames, rot_start_deg=(0.0, 0.0, -6.0), rot_end_deg=(5.0, 0.0, 8.0))

    # 6. Dynamic Electric Cyan & Crimson Crescent Energy Slash Arcs in the clash center
    cyan_crescent_1 = _add_crescent_slash_arc(
        "Cyan_Crescent_Main",
        center=(-0.15, 3.85, 1.38),
        radius=1.55,
        arc_deg=148.0,
        max_width=0.30,
        thickness=0.030,
        rot_deg=(64.0, -22.0, -28.0),
        mat=cyan_slash_mat,
        coll=vfx_coll,
    )
    _key_slash_whip(cyan_crescent_1, (55.0, -45.0, -78.0), (68.0, -12.0, 20.0), max(2, f_peak - 8), f_peak, min(frames, f_peak + 10), frames)

    cyan_crescent_core = _add_crescent_slash_arc(
        "Cyan_Crescent_Core",
        center=(-0.12, 3.82, 1.39),
        radius=1.58,
        arc_deg=128.0,
        max_width=0.11,
        thickness=0.018,
        rot_deg=(64.0, -22.0, -28.0),
        mat=cyan_core_mat,
        coll=vfx_coll,
    )
    _key_slash_whip(cyan_crescent_core, (55.0, -45.0, -78.0), (68.0, -12.0, 20.0), max(2, f_peak - 8), f_peak, min(frames, f_peak + 10), frames)

    crimson_crescent_1 = _add_crescent_slash_arc(
        "Crimson_Crescent_Counter",
        center=(0.25, 3.92, 1.34),
        radius=1.42,
        arc_deg=142.0,
        max_width=0.28,
        thickness=0.028,
        rot_deg=(-58.0, 26.0, 148.0),
        mat=crimson_slash_mat,
        coll=vfx_coll,
    )
    _key_slash_whip(crimson_crescent_1, (-48.0, 40.0, 190.0), (-64.0, 14.0, 102.0), max(2, f_peak - 6), f_peak + 1, min(frames, f_peak + 11), frames)

    # Sweeping energy trail shockwave arcs
    trail_cyan = scene_kit.add_energy_trail(
        "Cyan_Shockwave_Arc",
        p0=(-1.4, 3.9, 0.72),
        p1=(1.1, 3.7, 2.05),
        arc_lift=0.85,
        radius=0.026,
        mat=cyan_slash_mat,
        coll=vfx_coll,
    )
    _key_slash_whip(trail_cyan, (0.0, 0.0, -12.0), (0.0, 0.0, 14.0), max(2, f_peak - 7), f_peak, min(frames, f_peak + 9), frames)

    trail_crimson = scene_kit.add_energy_trail(
        "Crimson_Shockwave_Arc",
        p0=(1.35, 3.85, 1.95),
        p1=(-1.15, 4.05, 0.70),
        arc_lift=-0.65,
        radius=0.024,
        mat=crimson_slash_mat,
        coll=vfx_coll,
    )
    _key_slash_whip(trail_crimson, (0.0, 0.0, 10.0), (0.0, 0.0, -16.0), max(2, f_peak - 5), f_peak + 1, min(frames, f_peak + 10), frames)

    # 7. Animated Spark Bursts radiating from the clash
    scene_kit.add_animated_particles(
        prefix="Cyan_Clash_Spark",
        count=42,
        origin_box=((-0.6, 0.6), (3.4, 4.4), (0.9, 1.9)),
        vel_range=((-5.5, 5.5), (-3.5, 2.5), (-2.0, 4.8)),
        radius=0.032,
        mat=spark_cyan_mat,
        frames=frames,
        seed=4001,
        streak_scale=(0.35, 0.35, 3.8),
        coll=vfx_coll,
    )
    scene_kit.add_animated_particles(
        prefix="Crimson_Clash_Spark",
        count=38,
        origin_box=((-0.5, 0.7), (3.5, 4.4), (0.8, 1.8)),
        vel_range=((-5.0, 5.0), (-3.2, 2.8), (-1.5, 4.2)),
        radius=0.034,
        mat=spark_amber_mat,
        frames=frames,
        seed=4002,
        streak_scale=(0.32, 0.32, 3.4),
        coll=vfx_coll,
    )

    # 8. Lighting & Mid-Clip Impact Flash Shift
    # Rim backlight from crimson dusk horizon
    scene_kit.add_sun(
        "Dusk_Crimson_RimSun",
        rot_deg=(78.0, 0.0, 165.0),
        energy=1.8,
        color=(1.0, 0.12, 0.08),
        angle_deg=3.5,
        coll=lights_coll,
    )

    # Cyan clash flash light
    cyan_pt = scene_kit.add_point_light(
        "Clash_Cyan_Flash",
        loc=(-0.35, 3.55, 1.45),
        energy=65.0,
        color=(0.08, 0.82, 1.0),
        radius=0.32,
        coll=lights_coll,
    )
    for f, e in ((1, 55.0), (max(2, f_peak - 5), 140.0), (f_peak, 480.0), (min(frames, f_peak + 6), 160.0), (frames, 65.0)):
        cyan_pt.data.energy = e
        cyan_pt.data.keyframe_insert("energy", frame=f)

    # Crimson clash flash light
    crimson_pt = scene_kit.add_point_light(
        "Clash_Crimson_Flash",
        loc=(0.45, 3.75, 1.55),
        energy=65.0,
        color=(1.0, 0.06, 0.10),
        radius=0.32,
        coll=lights_coll,
    )
    for f, e in ((1, 60.0), (max(2, f_peak - 4), 130.0), (f_peak + 1, 420.0), (min(frames, f_peak + 7), 150.0), (frames, 60.0)):
        crimson_pt.data.energy = e
        crimson_pt.data.keyframe_insert("energy", frame=min(frames, f))

    # Sakuga white-cyan impact-frame flash burst mid-clip (punchy without clipping silhouettes)
    impact_pt = scene_kit.add_point_light(
        "Sakuga_Impact_Flash",
        loc=(0.05, 3.4, 1.5),
        energy=0.0,
        color=(0.82, 0.95, 1.0),
        radius=0.55,
        coll=lights_coll,
    )
    for f, e in ((1, 0.0), (max(2, f_peak - 3), 60.0), (f_peak, 1100.0), (min(frames, f_peak + 3), 80.0), (frames, 0.0)):
        impact_pt.data.energy = e
        impact_pt.data.keyframe_insert("energy", frame=f)

    # 9. Dramatic Whip-Pan / Low-Orbit Tracking Camera
    scene_kit.add_animated_camera(
        name="Sakuga_Orbit_Cam",
        loc_start=(-3.9, -3.4, 0.90),
        loc_end=(3.3, -2.5, 1.28),
        target_start=(-0.65, 4.1, 1.25),
        target_end=(0.45, 4.0, 1.38),
        lens_mm=26.0,
        frames=frames,
        roll_start_deg=-6.5,
        roll_end_deg=8.0,
        shake_amp=0.05,
        fstop=2.8,
        coll=cam_coll,
    )

    return f_peak
