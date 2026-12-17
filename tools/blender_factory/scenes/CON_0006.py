"""Bespoke Blender scene module for CON-0006: Divya-Drishti Tactical Storm Reveal (S6E15).

Matches REF-0002_Dd1uP50Pp18.jpg & manifest spec:
- Centered circular brass/mandala Divya-Drishti astrolabe frame overlay parented
  directly to the camera lens with counter-rotating degree rings and emerald sight reticles.
- Smoke-choked night storm Kurukshetra battlefield (`SM_krk_war_tent`, `SM_krk_chariot_wreck`,
  `SM_krk_great_bow`, `BowArrow`, `SM_krk_arrow_cluster`, foreground soldier silhouettes).
- Colossal grappling clash in thick emerald-gold atmospheric haze: towering giant hero
  (`hanuman`, 11.5m) swinging a glowing whip-like golden thermal lash against an equally
  colossal armored titan (`shalya`, 10.8m) & war elephant silhouette (`SM_krk_war_elephant`).
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _build_astrolabe_overlay(
    cam: bpy.types.Object,
    frames: int,
    brass_mat: bpy.types.Material,
    emerald_glow_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Attach a centered circular brass/mandala vignette astrolabe directly in front of camera."""
    root = bpy.data.objects.new("DivyaDrishti_Astrolabe_Root", None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.parent = cam
    root.location = (0.0, 0.0, -0.78)

    # Outer dark vignette bezel + concentric rotating brass mandala rings
    ring_specs = [
        ("Outer_Bezel", 0.34, 0.042, 48, brass_mat, 18.0),
        ("Mid_Astrolabe", 0.275, 0.0085, 48, brass_mat, -32.0),
        ("Inner_SightRing", 0.215, 0.0045, 48, emerald_glow_mat, 24.0),
    ]
    for tag, maj_r, min_r, segs, mat_use, rot_end in ring_specs:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=maj_r,
            minor_radius=min_r,
            major_segments=segs,
            minor_segments=10,
        )
        ring = bpy.context.active_object
        ring.name = f"Astrolabe_{tag}"
        scene_kit.link_to(ring, coll)
        ring.data.materials.append(mat_use)
        ring.parent = root

        # Subtle radial degree ticks on mid ring
        if tag == "Mid_Astrolabe":
            for i in range(16):
                ang = (i / 16.0) * math.tau
                bpy.ops.mesh.primitive_cube_add(
                    size=1.0,
                    location=(math.cos(ang) * 0.255, math.sin(ang) * 0.255, 0.0),
                    rotation=(0.0, 0.0, ang),
                )
                tick = bpy.context.active_object
                tick.name = f"Astrolabe_Tick_{i:02d}"
                tick.scale = (0.032 if i % 4 == 0 else 0.016, 0.004, 0.004)
                scene_kit.link_to(tick, coll)
                tick.data.materials.append(emerald_glow_mat if i % 4 == 0 else brass_mat)
                tick.parent = ring

        scene_kit.key_transform(
            ring,
            1,
            frames,
            rot_start_deg=(0.0, 0.0, 0.0),
            rot_end_deg=(0.0, 0.0, rot_end),
        )

    # 4 cardinal emerald crosshair markers inside vignette
    for idx, ang_deg in enumerate((0.0, 90.0, 180.0, 270.0)):
        ang = math.radians(ang_deg)
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(math.cos(ang) * 0.195, math.sin(ang) * 0.195, 0.0),
            rotation=(0.0, 0.0, ang),
        )
        ret = bpy.context.active_object
        ret.name = f"Astrolabe_Reticle_{idx}"
        ret.scale = (0.038, 0.0028, 0.0028)
        scene_kit.link_to(ret, coll)
        ret.data.materials.append(emerald_glow_mat)
        ret.parent = root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0006_Env")
    col_hero = scene_kit.make_collection("CON0006_Colossi")
    col_vfx = scene_kit.make_collection("CON0006_VFX")
    col_lit = scene_kit.make_collection("CON0006_Lights")

    # Smoke-choked nocturnal storm sky in deep emerald & smoky amber-teal
    scene_kit.setup_world_sky(
        horizon_col=(0.065, 0.16, 0.10, 1.0),
        mid_col=(0.022, 0.068, 0.055, 1.0),
        zenith_col=(0.006, 0.016, 0.024, 1.0),
        strength=0.72,
        sun_dir=(0.25, 0.92, 0.28),
        sun_col=(0.95, 0.72, 0.24, 1.0),
        sun_glow_power=16.0,
    )

    mat_mud = scene_kit.make_painterly_mat(
        "Mat_Storm_Kurukshetra",
        (0.02, 0.03, 0.025, 1.0),
        (0.07, 0.09, 0.075, 1.0),
        (0.14, 0.16, 0.12, 1.0),
        roughness=0.92,
        bump_strength=0.40,
    )
    mat_silhouette = scene_kit.make_painterly_mat(
        "Mat_Colossus_Bronze",
        (0.025, 0.035, 0.035, 1.0),
        (0.09, 0.12, 0.11, 1.0),
        (0.24, 0.22, 0.15, 1.0),
        roughness=0.52,
        metallic=0.45,
        bump_strength=0.28,
    )
    mat_brass = scene_kit.make_painterly_mat(
        "Mat_Astrolabe_Brass",
        (0.12, 0.07, 0.02, 1.0),
        (0.55, 0.36, 0.10, 1.0),
        (0.92, 0.72, 0.28, 1.0),
        roughness=0.28,
        metallic=0.88,
    )
    mat_emerald_glow = scene_kit.make_emissive_mat("Mat_Emerald_Optic", (0.14, 0.98, 0.42, 1.0), strength=14.0)
    mat_thermal_whip = scene_kit.make_emissive_mat("Mat_Thermal_Whip", (1.0, 0.56, 0.12, 1.0), strength=22.0)
    mat_spark = scene_kit.make_emissive_mat("Mat_Storm_Spark", (1.0, 0.74, 0.24, 1.0), strength=18.0)

    # Storm-torn battlefield ground + camp & weapon debris
    scene_kit.add_terrain("Kurukshetra_Night_Field", size=220.0, subdivisions=72, hill_amp=2.0, seed=66, mat=mat_mud, coll=col_env)
    scene_kit.import_mesh("SM_krk_war_tent", "Camp_Tent_L", loc=(-16.0, 10.0, 0.0), rot_deg=(0, 0, 32), target_height=5.2, mat=mat_silhouette, coll=col_env)
    scene_kit.import_mesh("SM_krk_chariot_wreck", "Battle_Wreck_R", loc=(8.5, 6.0, 0.0), rot_deg=(4, -6, -40), target_height=2.8, mat=mat_silhouette, coll=col_env)
    scene_kit.import_mesh("SM_krk_arrow_cluster", "Fore_Arrows_L", loc=(-3.2, -3.5, 0.0), rot_deg=(12, 0, 18), target_height=1.6, mat=mat_silhouette, coll=col_env)
    scene_kit.import_mesh("SM_krk_great_bow", "Fore_GreatBow", loc=(2.4, -4.2, 0.15), rot_deg=(65, 12, -25), target_height=1.55, mat=mat_brass, coll=col_env)
    scene_kit.import_mesh("BowArrow", "Fore_WoodBow", loc=(-1.8, -5.0, 0.1), rot_deg=(72, -10, 20), target_height=1.2, mat=mat_silhouette, coll=col_env)

    # Small foreground scout soldiers establishing colossal scale
    for sx, sy, stem in ((-4.2, -2.0, "SM_krk_pandava_archer"), (3.6, -1.5, "SM_krk_kaurava_soldier"), (-1.4, 2.5, "SM_krk_kaurava_soldier")):
        scene_kit.import_mesh(stem, f"Scout_{sx:+.1f}", loc=(sx, sy, 0.0), rot_deg=(0, 0, 165), target_height=1.82, mat=mat_silhouette, coll=col_env)

    # Colossal looming storm clash (y = 22..28m, ~11m tall silhouettes)
    titan_l = scene_kit.import_hero(
        "hanuman",
        "Colossus_Hanuman",
        loc=(-4.2, 23.0, 0.0),
        rot_deg=(6.0, 0.0, -48.0),
        target_height=11.5,
        coll=col_hero,
    )
    titan_r = scene_kit.import_hero(
        "shalya",
        "Colossus_Adversary",
        loc=(4.5, 25.0, 0.0),
        rot_deg=(0.0, 0.0, 128.0),
        target_height=10.8,
        coll=col_hero,
    )
    scene_kit.import_mesh(
        "SM_krk_war_elephant",
        "Colossal_Beast_Flank",
        loc=(13.0, 31.0, 0.0),
        rot_deg=(0, 0, 145),
        target_height=7.5,
        mat=mat_silhouette,
        coll=col_hero,
    )

    if titan_l:
        scene_kit.key_transform(
            titan_l,
            1,
            frames,
            loc_start=(-5.2, 24.5, 0.0),
            loc_end=(-2.4, 22.0, 0.15),
            rot_start_deg=(4.0, 0.0, -58.0),
            rot_end_deg=(12.0, -6.0, -34.0),
        )
    if titan_r:
        scene_kit.key_transform(
            titan_r,
            1,
            frames,
            loc_start=(5.2, 25.5, 0.0),
            loc_end=(3.6, 24.8, 0.0),
            rot_start_deg=(0.0, 0.0, 122.0),
            rot_end_deg=(-8.0, 5.0, 138.0),
        )

    # Whip-like golden thermal strike arcing between the colossi
    whip = scene_kit.add_energy_trail(
        "Colossus_Thermal_Whip",
        p0=(-2.2, 21.5, 7.6),
        p1=(3.6, 24.4, 6.2),
        arc_lift=2.4,
        radius=0.14,
        mat=mat_thermal_whip,
        coll=col_vfx,
    )
    scene_kit.key_transform(
        whip,
        1,
        frames,
        rot_start_deg=(-14.0, 0.0, -18.0),
        rot_end_deg=(8.0, 0.0, 10.0),
    )

    # Emerald-gold atmospheric height fog + thermal explosion sparks
    scene_kit.add_volumetric_box(
        "Storm_HeightFog_Emerald",
        loc=(0.0, 16.0, 6.5),
        scale=(54.0, 52.0, 16.0),
        density=0.018,
        color=(0.34, 0.78, 0.48, 1.0),
        anisotropy=0.66,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Thermal_Strike_Sparks",
        count=70,
        origin_box=((1.0, 5.0), (20.0, 26.0), (4.0, 9.0)),
        vel_range=((-2.4, 2.4), (-2.2, 1.4), (-1.5, 3.2)),
        radius=0.075,
        mat=mat_spark,
        frames=frames,
        seed=606,
        streak_scale=(0.5, 0.5, 2.8),
        coll=col_vfx,
    )

    # Lighting: emerald-teal sky fill vs blazing amber-gold thermal backlight behind colossi
    scene_kit.add_sun("Emerald_Storm_Rim", rot_deg=(68.0, -12.0, 22.0), energy=2.8, color=(0.24, 0.92, 0.58), angle_deg=6.0, coll=col_lit)
    scene_kit.add_area_light(
        "Thermal_Gold_Backlight",
        loc=(0.5, 34.0, 8.5),
        target=(0.0, 22.0, 5.5),
        energy=22000.0,
        size=10.0,
        color=(1.0, 0.62, 0.16),
        coll=col_lit,
    )
    scene_kit.add_point_light(
        "Whip_Impact_Flash",
        loc=(1.8, 23.2, 6.8),
        energy=9000.0,
        color=(1.0, 0.68, 0.18),
        radius=1.2,
        coll=col_lit,
    )

    # Camera peering low through dust toward the colossal clash, carrying brass mandala astrolabe
    cam = scene_kit.add_animated_camera(
        "Hero_Cam_CON0006",
        loc_start=(-0.6, -11.5, 1.35),
        loc_end=(0.5, -9.2, 1.65),
        target_start=(0.0, 23.0, 5.8),
        target_end=(0.2, 23.5, 6.2),
        lens_mm=28.0,
        frames=frames,
        roll_start_deg=-2.0,
        roll_end_deg=1.5,
        shake_amp=0.03,
        fstop=5.6,
        coll=col_lit,
    )
    _build_astrolabe_overlay(cam, frames, mat_brass, mat_emerald_glow, col_vfx)

    return max(1, round(frames * 0.62))
