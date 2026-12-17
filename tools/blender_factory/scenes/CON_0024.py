"""Bespoke scene module for CON-0024: Circular Astra-Channeling Stance (EP01 A09 — Chariot Platform).

Matches REF-0008_DdTgmcXhVrp.jpg & manifest spec:
- Low 50mm heroic close-up of warrior (`arjuna_bare`) standing braced on the Kurukshetra
  chariot platform (`SM_krk_arjuna_chariot` + `SM_krk_ape_banner` + `SM_krk_horse_team`
  + distant `SM_krk_bhishma_chariot`) in cold slate storm dust mist.
- Warrior's hands/forearms weave concentric rotating golden-amber circular mudra rings
  and braided Astra energy arcs just before full release (`hero_frame = 34`), building into
  an explosive golden shockwave ring & radial palm flare at frames 36..48.
- Moody cool storm backlight + warm glowing molten-gold palm rim light illuminating the
  hero's chest, arms, face, and chariot parapet.
"""

from __future__ import annotations

import math
import random

import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_mudra_mandala_ring(
    name: str,
    radius: float,
    minor_r: float,
    spokes: int,
    mat_ring: bpy.types.Material,
    mat_core: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an ornate spinning golden mudra chakra ring with radial energy spokes."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius,
        minor_radius=minor_r,
        major_segments=48,
        minor_segments=10,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    outer = bpy.context.active_object
    outer.name = f"{name}_Outer"
    scene_kit.link_to(outer, coll)
    outer.data.materials.append(mat_ring)
    outer.parent = root

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius * 0.72,
        minor_radius=minor_r * 0.65,
        major_segments=40,
        minor_segments=8,
        rotation=(math.radians(90.0), 0.0, 0.0),
    )
    inner = bpy.context.active_object
    inner.name = f"{name}_Inner"
    scene_kit.link_to(inner, coll)
    inner.data.materials.append(mat_core)
    inner.parent = root

    for i in range(spokes):
        ang = (i / spokes) * math.tau
        r_mid = radius * 0.86
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=6,
            radius=minor_r * 0.45,
            depth=radius * 0.28,
            location=(math.cos(ang) * r_mid, 0.0, math.sin(ang) * r_mid),
            rotation=(0.0, math.radians(90.0) - ang, 0.0),
        )
        sp = bpy.context.active_object
        sp.name = f"{name}_Spoke_{i:02d}"
        scene_kit.link_to(sp, coll)
        sp.data.materials.append(mat_core)
        sp.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0024_StormKurukshetra")
    col_chariot = scene_kit.make_collection("CON0024_ChariotPlatform")
    col_vfx = scene_kit.make_collection("CON0024_CircularMudraVFX")
    col_lit = scene_kit.make_collection("CON0024_Lights")

    # Moody cold slate storm sky
    scene_kit.setup_world_sky(
        horizon_col=(0.075, 0.095, 0.130, 1.0),
        mid_col=(0.042, 0.056, 0.082, 1.0),
        zenith_col=(0.015, 0.022, 0.038, 1.0),
        strength=0.78,
        sun_dir=(-0.32, 0.82, 0.42),
        sun_col=(0.55, 0.68, 0.84, 1.0),
        sun_glow_power=16.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Cold_Dust_Plain",
        (0.03, 0.035, 0.045, 1.0),
        (0.08, 0.09, 0.11, 1.0),
        (0.16, 0.18, 0.21, 1.0),
        roughness=0.92,
    )
    mat_chariot_bronze = scene_kit.make_painterly_mat(
        "Mat_Chariot_StormBronze",
        (0.08, 0.05, 0.025, 1.0),
        (0.26, 0.17, 0.07, 1.0),
        (0.55, 0.38, 0.14, 1.0),
        roughness=0.42,
        metallic=0.72,
    )
    mat_gold_ring = scene_kit.make_emissive_mat("Mat_Mudra_GoldRing", (1.0, 0.62, 0.14, 1.0), strength=4.5)
    mat_gold_core = scene_kit.make_emissive_mat("Mat_Mudra_WhiteGold", (1.0, 0.88, 0.52, 1.0), strength=7.5)
    mat_ember = scene_kit.make_emissive_mat("Mat_Mudra_Ember", (1.0, 0.68, 0.20, 1.0), strength=6.5)

    # Cold Kurukshetra storm terrain + distant rival chariot silhouette
    scene_kit.add_terrain("Kurukshetra_StormPlain", size=200.0, subdivisions=64, hill_amp=1.8, seed=24, mat=mat_earth, coll=col_env)
    scene_kit.import_mesh("SM_krk_bhishma_chariot", "Distant_Bhishma_Chariot", loc=(11.0, 22.0, 0.0), rot_deg=(0, 0, -148), target_height=5.8, mat=mat_earth, coll=col_env)

    # Chariot Platform staging hero
    chariot = scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Hero_Chariot_Platform",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=5.8,
        mat=mat_chariot_bronze,
        coll=col_chariot,
    )
    scene_kit.import_mesh(
        "SM_krk_ape_banner",
        "Chariot_Ape_Banner",
        loc=(-0.45, 0.95, 1.65),
        rot_deg=(3.0, 0.0, 180.0),
        target_height=6.2,
        mat=mat_chariot_bronze,
        coll=col_chariot,
    )
    scene_kit.import_mesh(
        "SM_krk_horse_team",
        "Chariot_Horse_Vanguard",
        loc=(0.0, 4.6, 0.0),
        rot_deg=(8.0, 0.0, 180.0),
        target_height=2.35,
        coll=col_chariot,
    )

    # Warrior standing braced on chariot deck (`arjuna_bare`) facing camera (-Y)
    hero_root = bpy.data.objects.new("Hero_Channeling_Pivot", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_chariot)
    hero_root.location = (0.0, -0.35, 1.32)

    hero = scene_kit.import_hero(
        "arjuna_bare",
        "Hero_Warrior_Mudra",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 174.0),
        target_height=1.88,
        ground=True,
        coll=col_chariot,
    )
    if hero:
        hero.parent = hero_root

    # Subtle braced martial breathing / torque across frames before release
    f_peak = max(4, round(frames * 0.72))
    scene_kit.key_transform(hero_root, 1, f_peak, rot_start_deg=(0.0, 0.0, -6.0), rot_end_deg=(2.0, 0.0, 4.0))
    scene_kit.key_transform(hero_root, f_peak, frames, loc_start=(0.0, -0.35, 1.32), loc_end=(0.0, -0.25, 1.48), rot_start_deg=(2.0, 0.0, 4.0), rot_end_deg=(-4.0, 0.0, 0.0))

    # Circular Mudra & Forearm Chakra Rings weaving energy at chest/palm height
    palm_center = (0.04, -0.76, 2.34)
    mudra_root = bpy.data.objects.new("Circular_Mudra_VFX_Root", None)
    bpy.context.scene.collection.objects.link(mudra_root)
    scene_kit.link_to(mudra_root, col_vfx)
    mudra_root.location = palm_center

    ring_main = _build_mudra_mandala_ring("Mudra_Mandala_Main", radius=0.44, minor_r=0.006, spokes=12, mat_ring=mat_gold_ring, mat_core=mat_gold_core, coll=col_vfx)
    ring_main.parent = mudra_root
    scene_kit.key_transform(ring_main, 1, frames, rot_start_deg=(8.0, 0.0, 0.0), rot_end_deg=(8.0, 320.0, 0.0))

    ring_outer = _build_mudra_mandala_ring("Mudra_Mandala_Outer", radius=0.64, minor_r=0.005, spokes=16, mat_ring=mat_gold_ring, mat_core=mat_gold_core, coll=col_vfx)
    ring_outer.parent = mudra_root
    scene_kit.key_transform(ring_outer, 1, frames, rot_start_deg=(-10.0, 0.0, 0.0), rot_end_deg=(-10.0, -260.0, 0.0))

    # Left & right forearm circular martial rings orbiting warrior's wrists
    for side_tag, fx in (("L", -0.38), ("R", 0.40)):
        for idx in range(2):
            bpy.ops.mesh.primitive_torus_add(
                major_radius=0.14 + idx * 0.045,
                minor_radius=0.005,
                major_segments=32,
                minor_segments=8,
                location=(fx, 0.14 - idx * 0.08, -0.04),
                rotation=(math.radians(78.0), 0.0, math.radians(18.0 * idx)),
            )
            f_ring = bpy.context.active_object
            f_ring.name = f"Forearm_Ring_{side_tag}_{idx}"
            scene_kit.link_to(f_ring, col_vfx)
            f_ring.data.materials.append(mat_gold_ring)
            f_ring.parent = mudra_root
            scene_kit.key_transform(f_ring, 1, frames, rot_start_deg=(78.0, 0.0, 0.0), rot_end_deg=(78.0, 360.0 if side_tag == "L" else -360.0, 15.0))

    # Braided golden energy threads weaving circular arc between palms
    for a_idx in range(4):
        ang0 = (a_idx / 4.0) * math.tau
        ang1 = ang0 + math.pi * 0.85
        r_arc = 0.34
        arc = scene_kit.add_energy_trail(
            f"Mudra_Weave_Thread_{a_idx}",
            p0=(math.cos(ang0) * r_arc, -0.05, math.sin(ang0) * r_arc),
            p1=(math.cos(ang1) * r_arc, 0.08, math.sin(ang1) * r_arc),
            arc_lift=0.18 if a_idx % 2 == 0 else -0.18,
            radius=0.006,
            mat=mat_gold_core,
            coll=col_vfx,
        )
        arc.parent = mudra_root

    # Central palm energy core swelling into release shockwave at end of shot
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=0.045, location=(0.0, 0.0, 0.0))
    palm_core = bpy.context.active_object
    palm_core.name = "Mudra_Palm_Core"
    scene_kit.link_to(palm_core, col_vfx)
    palm_core.data.materials.append(mat_gold_core)
    palm_core.parent = mudra_root

    palm_core.scale = (0.35, 0.35, 0.35)
    palm_core.keyframe_insert("scale", frame=1)
    palm_core.scale = (1.05, 1.05, 1.05)
    palm_core.keyframe_insert("scale", frame=f_peak)
    palm_core.scale = (1.6, 1.6, 1.6)
    palm_core.keyframe_insert("scale", frame=frames)

    # Expanding shockwave ring bursting out at frames f_peak..frames
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.014, major_segments=48, minor_segments=10, rotation=(math.radians(90.0), 0.0, 0.0))
    shock = bpy.context.active_object
    shock.name = "Release_Shockwave_Ring"
    scene_kit.link_to(shock, col_vfx)
    shock.data.materials.append(mat_gold_ring)
    shock.parent = mudra_root
    shock.scale = (0.05, 0.05, 0.05)
    shock.keyframe_insert("scale", frame=1)
    shock.keyframe_insert("scale", frame=f_peak)
    shock.scale = (6.5, 6.5, 6.5)
    shock.keyframe_insert("scale", frame=frames)

    # Swirling golden sparks & cold dust mist volume
    scene_kit.add_volumetric_box("Cold_Storm_Mist", loc=(0.0, 2.0, 3.0), scale=(28.0, 28.0, 12.0), density=0.018, color=(0.40, 0.48, 0.62, 1.0), anisotropy=0.68, coll=col_vfx)
    scene_kit.add_animated_particles(
        "Mudra_Sparks",
        count=56,
        origin_box=((-1.2, 1.2), (-1.4, 0.2), (1.8, 3.3)),
        vel_range=((-1.8, 1.8), (-1.6, 0.8), (-0.8, 2.2)),
        radius=0.022,
        mat=mat_ember,
        frames=frames,
        seed=2408,
        streak_scale=(0.35, 0.35, 2.4),
        coll=col_vfx,
    )

    # Lighting: moody cool storm backlight + warm golden palm rim light
    scene_kit.add_sun("Storm_Rim_Backlight", rot_deg=(58.0, -16.0, 14.0), energy=2.4, color=(0.52, 0.66, 0.86), angle_deg=6.0, coll=col_lit)
    scene_kit.add_area_light("Cool_Storm_Raking_Rim", loc=(-3.2, 2.8, 3.6), target=(0.0, -0.35, 2.55), energy=580.0, size=3.5, color=(0.45, 0.64, 0.92), coll=col_lit)
    palm_pt = scene_kit.add_point_light("Warm_Palm_Mudra_Glow", loc=(0.04, -0.92, 2.34), energy=140.0, color=(1.0, 0.68, 0.18), radius=0.22, coll=col_lit)

    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        e_val = 95.0 + 260.0 * (t ** 1.4) + 40.0 * math.sin(f * 0.9)
        palm_pt.data.energy = e_val
        palm_pt.data.keyframe_insert("energy", frame=f)

    # Low 50mm Hero Close-Up gently pushing in on hands/mudra & determined face
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0024",
        loc_start=(0.30, -3.10, 2.28),
        loc_end=(0.16, -2.65, 2.42),
        target_start=(0.02, -0.45, 2.66),
        target_end=(0.04, -0.50, 2.60),
        lens_mm=50.0,
        frames=frames,
        roll_start_deg=-1.5,
        roll_end_deg=1.0,
        fstop=2.2,
        coll=col_lit,
    )

    return f_peak
