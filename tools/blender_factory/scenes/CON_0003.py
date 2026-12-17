"""Bespoke scene module for CON-0003: Colossal Vedic Gate Guardian Scale Shot (S1E05).

Arena Entrance 24mm slow crane/tilt up past foreground foliage, carved stones,
and tiny scale-reference guards toward monumental carved sandstone & bronze Vedic
gate guardians flanking a soaring Hastinapur gopuram against a crisp cream-blue
morning sky with floating golden dust motes.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler

import scene_kit


def _build_vedic_mukut(
    name: str,
    loc: tuple[float, float, float],
    scale_val: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a tiered stepped Vedic guardian crown (mukut) for colossal statues."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.scale = (scale_val, scale_val, scale_val)

    tiers = [
        (0.0, 0.42, 0.34, 0.25, 16),
        (0.24, 0.32, 0.24, 0.28, 16),
        (0.50, 0.22, 0.14, 0.30, 12),
        (0.76, 0.11, 0.02, 0.32, 12),
    ]
    for idx, (z, r1, r2, h, segs) in enumerate(tiers):
        bpy.ops.mesh.primitive_cone_add(
            vertices=segs,
            radius1=r1,
            radius2=r2,
            depth=h,
            location=(0.0, 0.0, z),
        )
        t = bpy.context.active_object
        t.name = f"{name}_Tier_{idx}"
        t.data.materials.append(mat)
        scene_kit.link_to(t, coll)
        t.parent = root

    return root


def _build_stepped_causeway(
    name: str,
    mat_stone: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build ceremonial sandstone steps leading up to the arena gate."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)

    for i in range(6):
        w = 18.0 - i * 0.6
        y = 3.0 + i * 2.2
        z = i * 0.32
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, y, z * 0.5))
        step = bpy.context.active_object
        step.name = f"{name}_Step_{i:02d}"
        step.scale = (w, 2.4, max(0.32, z + 0.32))
        step.data.materials.append(mat_stone)
        scene_kit.link_to(step, coll)
        step.parent = root

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0003_Env")
    col_gate = scene_kit.make_collection("CON0003_GateGuardians")
    col_crowd = scene_kit.make_collection("CON0003_Guards")
    col_vfx = scene_kit.make_collection("CON0003_VFX")
    col_lit = scene_kit.make_collection("CON0003_Lights")

    # Crisp morning cream-to-cerulean sky
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.91, 0.76, 1.0),
        mid_col=(0.76, 0.87, 0.96, 1.0),
        zenith_col=(0.32, 0.54, 0.84, 1.0),
        strength=1.35,
        sun_dir=(0.56, -0.46, 0.68),
        sun_col=(1.0, 0.93, 0.78, 1.0),
        sun_glow_power=26.0,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Hastinapur_Sandstone",
        (0.36, 0.24, 0.14, 1.0),
        (0.68, 0.50, 0.32, 1.0),
        (0.90, 0.76, 0.54, 1.0),
        roughness=0.76,
        bump_strength=0.35,
        noise_scale=6.5,
    )
    mat_dark_stone = scene_kit.make_painterly_mat(
        "Mat_ForegroundStone",
        (0.14, 0.11, 0.08, 1.0),
        (0.30, 0.24, 0.18, 1.0),
        (0.52, 0.43, 0.32, 1.0),
        roughness=0.84,
        bump_strength=0.40,
        noise_scale=8.0,
    )
    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Vedic_Bronze",
        (0.12, 0.10, 0.06, 1.0),
        (0.46, 0.34, 0.16, 1.0),
        (0.84, 0.68, 0.34, 1.0),
        roughness=0.36,
        metallic=0.78,
        bump_strength=0.22,
        noise_scale=11.0,
    )
    mat_foliage = scene_kit.make_painterly_mat(
        "Mat_FG_Banyan",
        (0.04, 0.08, 0.03, 1.0),
        (0.11, 0.20, 0.07, 1.0),
        (0.24, 0.36, 0.14, 1.0),
        roughness=0.82,
    )
    mat_mote = scene_kit.make_emissive_mat("Mat_GoldenMote", (1.0, 0.86, 0.48, 1.0), strength=5.0)

    # Ground + Stepped Sandstone Causeway
    scene_kit.add_terrain("Arena_Ground", size=240.0, subdivisions=72, hill_amp=1.2, seed=5, mat=mat_dark_stone, coll=col_env)
    _build_stepped_causeway("Arena_Steps", mat_sandstone, col_env)

    # Monumental Gate Terrace & Towering Vedic Gopuram
    scene_kit.import_mesh(
        "SM_colossal_plinth",
        "Gate_Main_Plinth",
        loc=(0.0, 21.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=6.8,
        mat=mat_sandstone,
        coll=col_gate,
    )
    scene_kit.import_mesh(
        "SM_Dwaraka_gopuram_0",
        "Arena_Gopuram_Gate",
        loc=(0.0, 28.0, 4.2),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=46.0,
        mat=mat_sandstone,
        coll=col_gate,
    )

    # Colossal Carved Pillars & Amalaka Spires flanking the causeway
    for side in (-1.0, 1.0):
        for py, p_scale in ((8.5, 8.2), (14.2, 9.6)):
            scene_kit.import_mesh(
                "selvF_tier_2",
                f"Causeway_Pillar_{side:+.0f}_{py:.0f}",
                loc=(side * 5.2, py, 0.8),
                rot_deg=(0.0, 0.0, 0.0),
                target_height=p_scale,
                mat=mat_sandstone,
                coll=col_gate,
            )
        scene_kit.import_mesh(
            "amalaka-spire-stone-optimized",
            f"Gate_Amalaka_{side:+.0f}",
            loc=(side * 7.4, 14.5, 3.0),
            rot_deg=(0.0, 0.0, 0.0),
            target_height=2.2,
            mat=mat_sandstone,
            coll=col_gate,
        )

    # Twin Colossal Sandstone & Bronze Vedic Gate Guardians atop pedestals
    for side, hero_key, yaw in ((-1.0, "karna", -18.0), (1.0, "shalya", 18.0)):
        gx, gy, gz = side * 7.4, 14.5, 3.2
        scene_kit.import_mesh(
            "SM_colossal_plinth",
            f"Guardian_Pedestal_{side:+.0f}",
            loc=(gx, gy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=3.4,
            mat=mat_sandstone,
            coll=col_gate,
        )
        scene_kit.import_hero(
            hero_key,
            f"Colossal_Guardian_{side:+.0f}",
            loc=(gx, gy, gz),
            rot_deg=(0.0, 0.0, yaw),
            target_height=16.0,
            mat=mat_bronze,
            coll=col_gate,
        )
        _build_vedic_mukut(
            f"Guardian_Mukut_{side:+.0f}",
            loc=(gx, gy, gz + 15.6),
            scale_val=1.65,
            mat=mat_sandstone,
            coll=col_gate,
        )
        scene_kit.import_mesh(
            "SM_krk_gada",
            f"Guardian_Mace_{side:+.0f}",
            loc=(gx - side * 2.1, gy - 1.2, gz),
            rot_deg=(84.0, 0.0, yaw),
            target_height=10.5,
            mat=mat_bronze,
            coll=col_gate,
        )

    # Foreground framing foliage (banyan trees) & carved foreground stones + sacred Urlis
    scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "FG_Banyan_L",
        loc=(-10.8, -1.2, -0.4),
        rot_deg=(0.0, 0.0, 22.0),
        target_height=11.5,
        mat=mat_foliage,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "FG_Banyan_R",
        loc=(11.4, -0.4, -0.4),
        rot_deg=(0.0, 0.0, -35.0),
        target_height=12.2,
        mat=mat_foliage,
        coll=col_env,
    )
    for sx, sy, yaw in ((-4.6, 0.8, 18.0), (4.8, 1.4, -22.0)):
        scene_kit.import_mesh(
            "plFhY_tier_2",
            f"FG_CarvedStone_{sx:+.1f}",
            loc=(sx, sy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=1.65,
            mat=mat_dark_stone,
            coll=col_env,
        )
        scene_kit.import_mesh(
            "Urli",
            f"FG_Sacred_Urli_{sx:+.1f}",
            loc=(sx * 0.72, sy + 2.2, 0.3),
            rot_deg=(0.0, 0.0, 0.0),
            target_height=1.05,
            mat=mat_bronze,
            coll=col_env,
        )
        scene_kit.add_point_light(
            f"Urli_Flame_{sx:+.1f}",
            loc=(sx * 0.72, sy + 2.2, 1.45),
            energy=180.0,
            color=(1.0, 0.55, 0.18),
            radius=0.25,
            coll=col_lit,
        )

    # Tiny scale-reference guards lining the causeway + 2 slowly patrolling guards
    guard_ranks = [
        (-2.6, 3.8, 0.32, 90.0, "SM_krk_kaurava_soldier", 2.15),
        (2.6, 3.8, 0.32, -90.0, "SM_krk_kaurava_soldier", 2.15),
        (-2.8, 6.2, 0.64, 90.0, "SM_krk_pandava_archer", 1.88),
        (2.8, 6.2, 0.64, -90.0, "SM_krk_pandava_archer", 1.88),
        (-2.9, 8.8, 0.96, 90.0, "SM_krk_kaurava_soldier", 2.15),
        (2.9, 8.8, 0.96, -90.0, "SM_krk_kaurava_soldier", 2.15),
        (-3.0, 11.4, 1.28, 90.0, "SM_krk_pandava_archer", 1.88),
        (3.0, 11.4, 1.28, -90.0, "SM_krk_pandava_archer", 1.88),
        (-1.4, 13.4, 1.60, 0.0, "SM_krk_kaurava_soldier", 2.15),
        (1.4, 13.4, 1.60, 0.0, "SM_krk_kaurava_soldier", 2.15),
    ]
    for idx, (gx, gy, gz, yaw, stem, th) in enumerate(guard_ranks):
        scene_kit.import_mesh(
            stem,
            f"Scale_Guard_{idx:02d}",
            loc=(gx, gy, gz),
            rot_deg=(0.0, 0.0, yaw),
            target_height=th,
            coll=col_crowd,
        )

    # Two walking sentinel guards moving slowly along the center steps for scale & life
    for idx, (sx, y0, y1) in enumerate([(-0.9, 4.5, 6.8), (0.85, 7.2, 9.6)]):
        walker_root = bpy.data.objects.new(f"Walker_Root_{idx}", None)
        bpy.context.scene.collection.objects.link(walker_root)
        scene_kit.link_to(walker_root, col_crowd)
        w_mesh = scene_kit.import_mesh(
            "SM_krk_pandava_archer",
            f"Scale_Walker_{idx}",
            loc=(sx, y0, 0.35 + idx * 0.45),
            rot_deg=(0.0, 0.0, 180.0),
            target_height=1.88,
            coll=col_crowd,
        )
        if w_mesh:
            w_mesh.parent = walker_root
        scene_kit.key_transform(walker_root, 1, frames, loc_start=(0.0, 0.0, 0.0), loc_end=(0.0, y1 - y0, 0.32))

    # Lighting: crisp morning sun key + cool azure sky bounce + subtle atmospheric haze
    scene_kit.add_sun("Morning_Sun_Key", rot_deg=(46.0, 18.0, -36.0), energy=6.4, color=(1.0, 0.90, 0.72), angle_deg=1.8, coll=col_lit)
    scene_kit.add_area_light(
        "Morning_Sky_Bounce",
        loc=(-14.0, -4.0, 12.0),
        target=(0.0, 16.0, 10.0),
        energy=1800.0,
        size=16.0,
        color=(0.56, 0.76, 1.0),
        coll=col_lit,
    )
    scene_kit.add_volumetric_box(
        "Morning_Haze_Box",
        loc=(0.0, 14.0, 14.0),
        scale=(54.0, 56.0, 32.0),
        density=0.0055,
        color=(0.96, 0.88, 0.72, 1.0),
        anisotropy=0.58,
        coll=col_vfx,
    )

    # Light golden dust motes drifting across morning sunbeams
    scene_kit.add_animated_particles(
        "Golden_Dust_Mote",
        count=44,
        origin_box=((-6.5, 6.5), (-3.0, 14.0), (1.0, 11.0)),
        vel_range=((-0.25, 0.35), (-0.15, 0.25), (0.15, 0.55)),
        radius=0.028,
        mat=mat_mote,
        frames=frames,
        seed=505,
        streak_scale=(1.0, 1.0, 1.0),
        coll=col_vfx,
    )

    # 24mm slow crane & steep upward tilt past foliage and guards toward colossal guardians
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0003",
        loc_start=(0.0, -7.8, 1.35),
        loc_end=(0.0, -4.1, 3.65),
        target_start=(0.0, 12.0, 3.8),
        target_end=(0.0, 18.0, 15.6),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        shake_amp=0.0,
        fstop=5.6,
        coll=col_lit,
    )

    return max(1, round(frames * 0.72))
