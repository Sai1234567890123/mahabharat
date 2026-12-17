"""Bespoke scene module for CON-0001: Low-Angle Horse Chariot Surge Behind Wheel (EP01).

18mm ground-level upward view right behind the spoked gold chariot wheel looking up
past the surging 4-horse vanguard, braced archer, charioteer, and ape banner against
a warm low-sun dusty Kurukshetra sky with cool blue shadow fill.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler

import scene_kit


def _build_spoked_gold_wheel(
    name: str,
    loc: tuple[float, float, float],
    radius: float,
    spokes: int,
    gold_mat: bpy.types.Material,
    wood_mat: bpy.types.Material,
    iron_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a crisp spinning spoked gold-and-hardwood chariot wheel for 18mm closeup."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Outer iron tire + gold carved rim
    for r_mul, minor_r, mat_use, tag in (
        (1.03, radius * 0.045, iron_mat, "Tire"),
        (0.95, radius * 0.075, gold_mat, "GoldRim"),
        (0.78, radius * 0.032, wood_mat, "InnerRing"),
    ):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=radius * r_mul,
            minor_radius=minor_r,
            major_segments=40,
            minor_segments=10,
            rotation=(0.0, math.radians(90.0), 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_{tag}"
        ring.data.materials.append(mat_use)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Heavy bronze/gold axle hub
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=18,
        radius=radius * 0.18,
        depth=radius * 0.36,
        rotation=(0.0, math.radians(90.0), 0.0),
    )
    hub = bpy.context.active_object
    hub.name = f"{name}_Hub"
    hub.data.materials.append(gold_mat)
    scene_kit.link_to(hub, coll)
    hub.parent = root

    # Radial spokes
    spoke_len = radius * 0.90
    for i in range(spokes):
        ang = (2.0 * math.pi * i) / spokes
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=radius * 0.03,
            depth=spoke_len,
            location=(0.0, math.cos(ang) * spoke_len * 0.5, math.sin(ang) * spoke_len * 0.5),
            rotation=(math.radians(90.0) - ang, 0.0, 0.0),
        )
        sp = bpy.context.active_object
        sp.name = f"{name}_Spoke_{i:02d}"
        sp.data.materials.append(gold_mat if i % 2 == 0 else wood_mat)
        scene_kit.link_to(sp, coll)
        sp.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0001_Env")
    col_hero = scene_kit.make_collection("CON0001_Chariot")
    col_vfx = scene_kit.make_collection("CON0001_VFX")
    col_lit = scene_kit.make_collection("CON0001_Lights")

    # Warm low-sun horizon with cool steel-blue upper sky
    scene_kit.setup_world_sky(
        horizon_col=(1.0, 0.74, 0.38, 1.0),
        mid_col=(0.94, 0.84, 0.68, 1.0),
        zenith_col=(0.30, 0.46, 0.72, 1.0),
        strength=1.40,
        sun_dir=(-0.38, -0.88, 0.22),
        sun_col=(1.0, 0.88, 0.58, 1.0),
        sun_glow_power=24.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Kurukshetra_Dirt",
        (0.08, 0.05, 0.03, 1.0),
        (0.24, 0.16, 0.09, 1.0),
        (0.42, 0.30, 0.18, 1.0),
        roughness=0.92,
        bump_strength=0.38,
        noise_scale=9.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Chariot_Gold",
        (0.26, 0.14, 0.03, 1.0),
        (0.76, 0.52, 0.14, 1.0),
        (1.0, 0.85, 0.38, 1.0),
        roughness=0.28,
        metallic=0.86,
        bump_strength=0.16,
        noise_scale=12.0,
    )
    mat_wood = scene_kit.make_painterly_mat(
        "Mat_Hardwood",
        (0.09, 0.04, 0.02, 1.0),
        (0.24, 0.12, 0.05, 1.0),
        (0.40, 0.22, 0.10, 1.0),
        roughness=0.62,
        bump_strength=0.28,
    )
    mat_iron = scene_kit.make_painterly_mat(
        "Mat_WheelIron",
        (0.06, 0.06, 0.07, 1.0),
        (0.16, 0.17, 0.19, 1.0),
        (0.32, 0.34, 0.38, 1.0),
        roughness=0.45,
        metallic=0.78,
    )
    mat_dust_clod = scene_kit.make_painterly_mat(
        "Mat_DustClod",
        (0.35, 0.24, 0.14, 1.0),
        (0.68, 0.52, 0.34, 1.0),
        (0.95, 0.82, 0.58, 1.0),
        roughness=0.95,
    )
    mat_splinter = scene_kit.make_painterly_mat(
        "Mat_BattleSplinter",
        (0.06, 0.03, 0.015, 1.0),
        (0.20, 0.10, 0.04, 1.0),
        (0.45, 0.28, 0.10, 1.0),
        roughness=0.65,
    )
    mat_rein = scene_kit.make_emissive_mat("Mat_GoldReins", (0.85, 0.62, 0.24, 1.0), strength=0.6)

    # Kurukshetra plain + distant battle silhouettes
    scene_kit.add_terrain("Kurukshetra_Field", size=220.0, subdivisions=72, hill_amp=1.5, seed=11, mat=mat_earth, coll=col_env)
    scene_kit.import_mesh("SM_krk_war_tent", "Distant_Camp_L", loc=(-26.0, -44.0, 0.0), rot_deg=(0, 0, 20), target_height=5.5, coll=col_env)
    scene_kit.import_mesh("SM_krk_bhishma_chariot", "Distant_Chariot_R", loc=(18.0, -34.0, 0.0), rot_deg=(0, 0, -14), target_height=6.0, coll=col_env)

    # Moving Chariot Rig advancing rapidly along -Y
    rig_root = bpy.data.objects.new("CON0001_Chariot_Surge_Rig", None)
    bpy.context.scene.collection.objects.link(rig_root)
    scene_kit.link_to(rig_root, col_hero)

    chariot = scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Hero_Arjuna_Chariot",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=6.18,
        coll=col_hero,
    )
    if chariot:
        chariot.parent = rig_root

    # Foreground spoked gold wheels (left wheel directly in front of camera, right wheel matching)
    wheel_l = _build_spoked_gold_wheel(
        "Chariot_Wheel_Left",
        loc=(-1.58, 1.45, 1.10),
        radius=1.10,
        spokes=16,
        gold_mat=mat_gold,
        wood_mat=mat_wood,
        iron_mat=mat_iron,
        coll=col_hero,
    )
    wheel_l.parent = rig_root
    scene_kit.key_transform(wheel_l, 1, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(-190.0, 0.0, 0.0))

    wheel_r = _build_spoked_gold_wheel(
        "Chariot_Wheel_Right",
        loc=(1.58, 1.45, 1.10),
        radius=1.10,
        spokes=16,
        gold_mat=mat_gold,
        wood_mat=mat_wood,
        iron_mat=mat_iron,
        coll=col_hero,
    )
    wheel_r.parent = rig_root
    scene_kit.key_transform(wheel_r, 1, frames, rot_start_deg=(0.0, 0.0, 0.0), rot_end_deg=(-190.0, 0.0, 0.0))

    # Towering Ape Banner mounted on chariot rear-center mast
    banner = scene_kit.import_mesh(
        "SM_krk_ape_banner",
        "Chariot_Ape_Banner",
        loc=(0.0, 1.15, 1.85),
        rot_deg=(4.0, 0.0, 0.0),
        target_height=6.8,
        coll=col_hero,
    )
    if banner:
        banner.parent = rig_root

    # 4-Horse Vanguard ahead of yoke (-Y forward), pitched into dynamic rearing stride
    horse_team = scene_kit.import_mesh(
        "SM_krk_horse_team",
        "Vanguard_Horse_Team",
        loc=(0.0, -4.9, 0.08),
        rot_deg=(12.0, 0.0, 0.0),
        target_height=2.45,
        coll=col_hero,
    )
    if horse_team:
        horse_team.parent = rig_root

    for idx, (hx, hy, pitch, yaw) in enumerate([
        (-1.95, -5.25, 19.0, -5.0),
        (1.95, -5.15, 16.0, 5.0),
    ]):
        flank_h = scene_kit.import_mesh(
            "SM_krk_horse_white",
            f"Vanguard_Horse_White_{idx}",
            loc=(hx, hy, 0.12),
            rot_deg=(pitch, 0.0, yaw),
            target_height=2.45,
            coll=col_hero,
        )
        if flank_h:
            flank_h.parent = rig_root

    # Braced Archer (karna_fulldraw / arjuna) & Charioteer on chariot deck
    archer = scene_kit.import_hero(
        "karna_fulldraw",
        "Braced_Archer",
        loc=(0.15, 0.75, 1.38),
        rot_deg=(0.0, 0.0, -165.0),
        target_height=1.92,
        coll=col_hero,
    )
    if archer:
        archer.parent = rig_root

    driver = scene_kit.import_hero(
        "krishna",
        "Braced_Charioteer",
        loc=(-0.25, -0.85, 1.32),
        rot_deg=(8.0, 0.0, 180.0),
        target_height=1.82,
        coll=col_hero,
    )
    if driver:
        driver.parent = rig_root

    # Golden reins from driver to horse bridles
    for rx in (-0.95, -0.35, 0.35, 0.95):
        rein = scene_kit.add_energy_trail(
            f"Chariot_Rein_{rx:+.2f}",
            p0=(-0.25 + rx * 0.15, -1.05, 2.15),
            p1=(rx, -4.65, 1.85),
            arc_lift=-0.22,
            radius=0.014,
            mat=mat_rein,
            coll=col_hero,
        )
        rein.parent = rig_root

    # Animate chariot surging forward along -Y with subtle galloping bounce
    scene_kit.key_transform(
        rig_root,
        1,
        frames,
        loc_start=(0.0, 2.2, 0.0),
        loc_end=(0.0, -2.6, 0.04),
        rot_start_deg=(0.4, 0.0, 0.0),
        rot_end_deg=(-0.6, 0.0, 0.0),
    )

    # Lighting: warm low-sun backlight through wheel spokes + cool blue shadow fill
    scene_kit.add_sun("LowSun_Backlight", rot_deg=(78.0, 8.0, 162.0), energy=6.8, color=(1.0, 0.78, 0.42), angle_deg=3.0, coll=col_lit)
    scene_kit.add_area_light(
        "Cool_Blue_Shadow_Fill",
        loc=(-5.5, 6.0, 2.4),
        target=(0.0, -1.5, 2.0),
        energy=950.0,
        size=7.0,
        color=(0.40, 0.62, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Warm_Wheel_Rim",
        loc=(1.5, -5.5, 2.5),
        target=(-1.5, 1.5, 1.4),
        energy=1400.0,
        size=4.5,
        color=(1.0, 0.72, 0.32),
        coll=col_lit,
    )

    # Volumetric golden battle dust + kicking wheel dust & flying wood splinter streaks
    scene_kit.add_volumetric_box(
        "Battle_Dust_Volume",
        loc=(0.0, -2.5, 5.5),
        scale=(38.0, 44.0, 14.0),
        density=0.014,
        color=(0.98, 0.78, 0.48, 1.0),
        anisotropy=0.68,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Wheel_Dust_Kick",
        count=48,
        origin_box=((-2.4, -0.9), (0.2, 3.6), (0.05, 0.95)),
        vel_range=((-0.8, 0.6), (1.8, 4.2), (0.6, 2.4)),
        radius=0.09,
        mat=mat_dust_clod,
        frames=frames,
        seed=42,
        streak_scale=(1.2, 1.6, 1.0),
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Splinter_Streak",
        count=34,
        origin_box=((-2.8, 1.8), (-4.0, 2.2), (0.6, 3.6)),
        vel_range=((-1.2, 1.2), (2.2, 5.4), (0.4, 2.0)),
        radius=0.04,
        mat=mat_splinter,
        frames=frames,
        seed=88,
        streak_scale=(0.2, 0.2, 4.4),
        coll=col_vfx,
    )

    # 18mm ground-level camera right behind the spoked gold wheel tracking forward & looking up
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0001",
        loc_start=(-2.22, 5.45, 0.34),
        loc_end=(-2.05, 0.85, 0.46),
        target_start=(-0.35, -1.6, 2.45),
        target_end=(-0.25, -6.4, 3.05),
        lens_mm=18.0,
        frames=frames,
        roll_start_deg=-6.0,
        roll_end_deg=-3.5,
        shake_amp=0.022,
        fstop=4.0,
        coll=col_lit,
    )

    return max(1, round(frames * 0.55))
