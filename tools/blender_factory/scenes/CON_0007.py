"""Bespoke Blender scene module for CON-0007: Vishwaroopa Silhouette Crowd Gaze (S6E06).

Matches REF-0003_DfGsllVuDTf.jpg & manifest spec:
- Low wide 24mm camera behind a horizontal line of silhouetted charioteers and
  soldiers (`SM_krk_kaurava_soldier`, `SM_krk_pandava_archer`, `arjuna`, plus
  `SM_krk_arjuna_chariot`, `SM_krk_bhishma_chariot`, `SM_krk_horse_team`,
  `SM_krk_ape_banner`) gazing up in reverent awe.
- Monumental towering luminous Vishwaroopa Krishna (`krishna`, ~24m) rising out of
  layered golden battlefield mist clouds against a blazing rear golden solar halo.
- Subtle reverent stillness & raised-hand gestures contrasting colossal divine expansion.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_reverent_silhouette(
    name: str,
    loc: tuple[float, float, float],
    scale_h: float,
    raised_arms: bool,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a grounded warrior/charioteer silhouette with optional raised awe arms."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc

    # Torso + draped dhoti lower body + head
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.28, radius2=0.16, depth=scale_h * 0.56, location=(0.0, 0.0, scale_h * 0.28))
    lower = bpy.context.active_object
    lower.name = f"{name}_Lower"
    scene_kit.link_to(lower, coll)
    lower.data.materials.append(mat)
    lower.parent = root

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.17, depth=scale_h * 0.30, location=(0.0, 0.0, scale_h * 0.68))
    chest = bpy.context.active_object
    chest.name = f"{name}_Chest"
    scene_kit.link_to(chest, coll)
    chest.data.materials.append(mat)
    chest.parent = root

    bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=8, radius=0.12, location=(0.0, 0.02, scale_h * 0.90))
    head = bpy.context.active_object
    head.name = f"{name}_Head"
    scene_kit.link_to(head, coll)
    head.data.materials.append(mat)
    head.parent = root

    # Raised arms gazing up at Vishwaroopa
    arm_pitch = math.radians(-145.0 if raised_arms else -25.0)
    for side in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=0.048,
            depth=scale_h * 0.36,
            location=(side * 0.21, 0.10 if raised_arms else 0.04, scale_h * (0.94 if raised_arms else 0.68)),
            rotation=(arm_pitch, side * math.radians(16.0), 0.0),
        )
        arm = bpy.context.active_object
        arm.name = f"{name}_Arm_{side:+.0f}"
        scene_kit.link_to(arm, coll)
        arm.data.materials.append(mat)
        arm.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0007_Env")
    col_crowd = scene_kit.make_collection("CON0007_Crowd")
    col_divine = scene_kit.make_collection("CON0007_Vishwaroopa")
    col_vfx = scene_kit.make_collection("CON0007_VFX")
    col_lit = scene_kit.make_collection("CON0007_Lights")

    # Warm golden-ochre sacred Gita-field sky with blazing solar zenith glow
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.72, 0.26, 1.0),
        mid_col=(0.68, 0.44, 0.16, 1.0),
        zenith_col=(0.18, 0.12, 0.06, 1.0),
        strength=1.25,
        sun_dir=(0.0, 0.95, 0.28),
        sun_col=(1.0, 0.88, 0.48, 1.0),
        sun_glow_power=14.0,
    )

    mat_earth = scene_kit.make_painterly_mat(
        "Mat_Gita_DustyGround",
        (0.035, 0.024, 0.014, 1.0),
        (0.11, 0.075, 0.038, 1.0),
        (0.24, 0.16, 0.07, 1.0),
        roughness=0.92,
        bump_strength=0.35,
    )
    mat_sil = scene_kit.make_painterly_mat(
        "Mat_Mortal_Silhouette",
        (0.015, 0.012, 0.010, 1.0),
        (0.045, 0.035, 0.025, 1.0),
        (0.12, 0.085, 0.045, 1.0),
        roughness=0.78,
    )
    mat_divine_gold = scene_kit.make_painterly_mat(
        "Mat_Vishwaroopa_Gold",
        (0.32, 0.18, 0.03, 1.0),
        (0.92, 0.65, 0.16, 1.0),
        (1.0, 0.94, 0.56, 1.0),
        roughness=0.25,
        metallic=0.65,
        emission_col=(1.0, 0.72, 0.22, 1.0),
        emission_strength=1.6,
    )
    mat_halo = scene_kit.make_emissive_mat("Mat_Blazing_Golden_Halo", (1.0, 0.82, 0.34, 1.0), strength=14.0)
    mat_mote = scene_kit.make_emissive_mat("Mat_Golden_Awe_Mote", (1.0, 0.85, 0.40, 1.0), strength=12.0)

    scene_kit.add_terrain("Gita_Field_Ground", size=240.0, subdivisions=72, hill_amp=1.4, seed=77, mat=mat_earth, coll=col_env)

    # Flanking silhouetted Kurukshetra chariots, horses & ape banner along the horizon line
    scene_kit.import_mesh("SM_krk_arjuna_chariot", "Gita_Arjuna_Chariot", loc=(-7.8, -4.5, 0.0), rot_deg=(0, 0, 22), target_height=4.8, mat=mat_sil, coll=col_crowd)
    scene_kit.import_mesh("SM_krk_horse_team", "Gita_Horse_Team", loc=(-6.5, -0.5, 0.0), rot_deg=(0, 0, 18), target_height=2.4, mat=mat_sil, coll=col_crowd)
    scene_kit.import_mesh("SM_krk_ape_banner", "Gita_Ape_Banner", loc=(-7.6, -3.5, 1.5), rot_deg=(0, 0, 12), target_height=5.6, mat=mat_sil, coll=col_crowd)
    scene_kit.import_mesh("SM_krk_bhishma_chariot", "Gita_Bhishma_Chariot", loc=(8.8, -3.8, 0.0), rot_deg=(0, 0, -24), target_height=4.9, mat=mat_sil, coll=col_crowd)

    # Horizontal row of silhouetted soldiers & charioteers facing +Y toward Krishna
    arjuna = scene_kit.import_hero(
        "arjuna",
        "Arjuna_Reverent_Gaze",
        loc=(-1.8, -6.8, 0.0),
        rot_deg=(-12.0, 0.0, 178.0),
        target_height=1.85,
        mat=mat_sil,
        coll=col_crowd,
    )
    if arjuna:
        scene_kit.key_transform(arjuna, 1, frames, rot_start_deg=(-10.0, 0.0, 178.0), rot_end_deg=(-16.0, 0.0, 178.0))

    crowd_x = [-5.4, -4.3, -3.2, -0.7, 0.4, 1.5, 2.7, 3.8, 4.9, 6.0]
    for idx, cx in enumerate(crowd_x):
        cy = -7.2 + 0.45 * math.sin(idx * 1.3)
        if idx % 3 == 0:
            stem = "SM_krk_pandava_archer" if idx % 2 == 0 else "SM_krk_kaurava_soldier"
            s = scene_kit.import_mesh(stem, f"Crowd_Warrior_{idx:02d}", loc=(cx, cy, 0.0), rot_deg=(-8.0, 0.0, 180.0 + (idx - 5) * 2.5), target_height=1.82, mat=mat_sil, coll=col_crowd)
        else:
            s = _build_reverent_silhouette(
                f"Crowd_Worshipper_{idx:02d}",
                loc=(cx, cy, 0.0),
                scale_h=1.78 + 0.06 * (idx % 3),
                raised_arms=(idx % 2 == 1),
                mat=mat_sil,
                coll=col_crowd,
            )
            scene_kit.key_transform(s, 1, frames, rot_start_deg=(-4.0, 0.0, 0.0), rot_end_deg=(-10.0, 0.0, 0.0))

    # Monumental Towering Luminous Vishwaroopa Krishna (y = +26m, 24m tall!)
    vishwa = scene_kit.import_hero(
        "krishna",
        "Vishwaroopa_Krishna_Colossus",
        loc=(0.0, 26.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=24.0,
        mat=mat_divine_gold,
        coll=col_divine,
    )
    if vishwa:
        base_sc = vishwa.scale[0]
        vishwa.scale = (base_sc * 0.94, base_sc * 0.94, base_sc * 0.94)
        vishwa.keyframe_insert("scale", frame=1)
        vishwa.scale = (base_sc * 1.06, base_sc * 1.06, base_sc * 1.06)
        vishwa.keyframe_insert("scale", frame=frames)

    # Blazing golden rear mandala halo rings behind Vishwaroopa's shoulders & crown
    for r_idx, (rad, thick, rot_end) in enumerate(((8.5, 0.22, 18.0), (13.0, 0.30, -14.0), (18.0, 0.24, 10.0))):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=rad,
            minor_radius=thick,
            major_segments=64,
            minor_segments=10,
            location=(0.0, 29.0 + r_idx * 0.8, 17.5),
            rotation=(math.radians(90.0), 0.0, 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"Vishwaroopa_HaloRing_{r_idx}"
        scene_kit.link_to(ring, col_vfx)
        ring.data.materials.append(mat_halo)
        scene_kit.key_transform(ring, 1, frames, rot_start_deg=(90.0, 0.0, 0.0), rot_end_deg=(90.0, rot_end, 0.0))

    # Volumetric golden mist layers obscuring Vishwaroopa's lower base (matching REF-0003)
    scene_kit.add_volumetric_box(
        "Vishwaroopa_Mist_Lower",
        loc=(0.0, 18.0, 5.0),
        scale=(62.0, 54.0, 12.0),
        density=0.018,
        color=(1.0, 0.78, 0.34, 1.0),
        anisotropy=0.70,
        coll=col_vfx,
    )
    scene_kit.add_volumetric_box(
        "Vishwaroopa_Mist_Upper",
        loc=(0.0, 26.0, 16.0),
        scale=(68.0, 48.0, 22.0),
        density=0.009,
        color=(1.0, 0.84, 0.44, 1.0),
        anisotropy=0.74,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Divine_Golden_Motes",
        count=80,
        origin_box=((-12.0, 12.0), (-4.0, 24.0), (0.5, 18.0)),
        vel_range=((-0.25, 0.25), (-0.2, 0.2), (0.5, 1.6)),
        radius=0.065,
        mat=mat_mote,
        frames=frames,
        seed=7007,
        coll=col_vfx,
    )

    # Blazing rear golden halo lighting pouring through fog over silhouetted crowd
    scene_kit.add_sun("Blazing_Golden_Sun", rot_deg=(76.0, 0.0, 180.0), energy=7.5, color=(1.0, 0.82, 0.40), angle_deg=5.0, coll=col_lit)
    scene_kit.add_area_light(
        "Vishwaroopa_Rear_Halo",
        loc=(0.0, 35.0, 17.0),
        target=(0.0, 12.0, 6.0),
        energy=45000.0,
        size=16.0,
        color=(1.0, 0.80, 0.32),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Crowd_Cool_Rim",
        loc=(0.0, -14.0, 4.0),
        target=(0.0, -7.0, 1.2),
        energy=220.0,
        size=8.0,
        color=(0.35, 0.45, 0.68),
        coll=col_lit,
    )

    # Low wide 24mm camera behind horizontal soldier line looking up in awe
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0007",
        loc_start=(0.0, -13.5, 1.25),
        loc_end=(0.0, -11.8, 1.45),
        target_start=(0.0, 20.0, 10.5),
        target_end=(0.0, 22.0, 12.2),
        lens_mm=24.0,
        frames=frames,
        fstop=5.6,
        coll=col_lit,
    )

    return max(1, round(frames * 0.65))
