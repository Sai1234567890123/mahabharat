"""Bespoke scene module for CON-0002: Ghatotkacha Battlefield Silhouette Reveal (S6E20).

Night battle 24mm low push-in locked below horizon past broken chariot wreck and
foreground infantry ring up toward towering giant Ghatotkacha rising out of bright
cold-moonlit mist with billowing cape, glowing war mace, and rising embers.
"""

from __future__ import annotations

import math

import bpy
from mathutils import Euler

import scene_kit


def _build_broken_wheel_rim(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    radius: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a jagged half-shattered chariot wheel rim for foreground framing."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    bpy.ops.mesh.primitive_torus_add(
        major_radius=radius,
        minor_radius=radius * 0.075,
        major_segments=32,
        minor_segments=8,
        rotation=(0.0, math.radians(90.0), 0.0),
    )
    rim = bpy.context.active_object
    rim.name = f"{name}_Rim"
    rim.data.materials.append(mat)
    scene_kit.link_to(rim, coll)
    rim.parent = root

    for i in range(0, 12, 2):
        ang = (2.0 * math.pi * i) / 12.0
        sp_len = radius * (0.95 if i % 4 == 0 else 0.62)
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=7,
            radius=radius * 0.03,
            depth=sp_len,
            location=(0.0, math.cos(ang) * sp_len * 0.5, math.sin(ang) * sp_len * 0.5),
            rotation=(math.radians(90.0) - ang, 0.0, 0.0),
        )
        sp = bpy.context.active_object
        sp.name = f"{name}_Spoke_{i:02d}"
        sp.data.materials.append(mat)
        scene_kit.link_to(sp, coll)
        sp.parent = root

    return root


def _build_rakshasa_horns(
    name: str,
    head_loc: tuple[float, float, float],
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create twin curved Rakshasa warrior horns crowning Ghatotkacha's silhouette."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = head_loc

    for side in (-1.0, 1.0):
        curve = bpy.data.curves.new(f"{name}_{side:+.0f}", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = 0.14
        curve.bevel_resolution = 4
        sp = curve.splines.new("BEZIER")
        sp.bezier_points.add(2)
        pts = [
            (side * 0.35, 0.0, 0.0, 1.0),
            (side * 0.95, 0.15, 0.55, 0.55),
            (side * 1.15, -0.10, 1.35, 0.12),
        ]
        for bp, (x, y, z, rad) in zip(sp.bezier_points, pts):
            bp.co = (x, y, z)
            bp.radius = rad
            bp.handle_left_type = "AUTO"
            bp.handle_right_type = "AUTO"
        horn = bpy.data.objects.new(f"{name}_Horn_{'L' if side < 0 else 'R'}", curve)
        bpy.context.scene.collection.objects.link(horn)
        curve.materials.append(mat)
        scene_kit.link_to(horn, coll)
        horn.parent = root

    return root


def _build_billowing_cape(
    name: str,
    shoulder_loc: tuple[float, float, float],
    mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a multi-panel tattered colossal war cape animated in the night wind."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = shoulder_loc

    panels = [
        (-1.6, 0.4, 6.2, 1.4, -14.0, 18.0),
        (-0.8, 0.5, 7.0, 1.6, -7.0, 22.0),
        (0.0, 0.6, 7.4, 1.8, 0.0, 26.0),
        (0.8, 0.5, 6.9, 1.6, 7.0, 20.0),
        (1.6, 0.4, 6.0, 1.4, 14.0, 16.0),
    ]
    for idx, (ox, oy, length, width, yaw, pitch) in enumerate(panels):
        bpy.ops.mesh.primitive_plane_add(size=1.0, location=(ox, oy, -length * 0.45))
        p = bpy.context.active_object
        p.name = f"{name}_Strip_{idx}"
        p.scale = (width, 1.0, length)
        p.rotation_euler = Euler((math.radians(90.0 - pitch), 0.0, math.radians(yaw)), "XYZ")
        # Bend slightly so silhouette reads dynamically
        mod = p.modifiers.new("Wave", "SIMPLE_DEFORM")
        mod.deform_method = "BEND"
        mod.angle = math.radians(24.0 + idx * 4.0)
        p.data.materials.append(mat)
        scene_kit.link_to(p, coll)
        p.parent = root

        scene_kit.key_transform(
            p,
            1,
            frames,
            rot_start_deg=(90.0 - pitch, -4.0 + idx * 1.5, yaw - 3.0),
            rot_end_deg=(90.0 - pitch - 8.0, 5.0 - idx * 1.5, yaw + 5.0),
        )

    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("CON0002_Env")
    col_hero = scene_kit.make_collection("CON0002_Ghatotkacha")
    col_vfx = scene_kit.make_collection("CON0002_VFX")
    col_lit = scene_kit.make_collection("CON0002_Lights")

    # Bright cold-moonlit ground mist fading into deep midnight sky above
    scene_kit.setup_world_sky(
        horizon_col=(0.48, 0.64, 0.84, 1.0),
        mid_col=(0.08, 0.13, 0.25, 1.0),
        zenith_col=(0.015, 0.025, 0.06, 1.0),
        strength=1.25,
        sun_dir=(0.08, 0.88, 0.36),
        sun_col=(0.76, 0.88, 1.0, 1.0),
        sun_glow_power=20.0,
    )

    mat_charred = scene_kit.make_painterly_mat(
        "Mat_CharredField",
        (0.02, 0.02, 0.025, 1.0),
        (0.05, 0.055, 0.065, 1.0),
        (0.11, 0.11, 0.13, 1.0),
        roughness=0.92,
        bump_strength=0.42,
        noise_scale=7.0,
    )
    mat_wreck = scene_kit.make_painterly_mat(
        "Mat_WreckedWoodBronze",
        (0.03, 0.02, 0.015, 1.0),
        (0.09, 0.06, 0.035, 1.0),
        (0.18, 0.12, 0.06, 1.0),
        roughness=0.72,
        metallic=0.25,
    )
    mat_colossus = scene_kit.make_painterly_mat(
        "Mat_Ghatotkacha_Obsidian",
        (0.015, 0.015, 0.022, 1.0),
        (0.05, 0.05, 0.07, 1.0),
        (0.14, 0.16, 0.22, 1.0),
        roughness=0.45,
        metallic=0.38,
        bump_strength=0.28,
        noise_scale=10.0,
    )
    mat_cape = scene_kit.make_painterly_mat(
        "Mat_RakshasaCape",
        (0.02, 0.01, 0.015, 1.0),
        (0.08, 0.02, 0.025, 1.0),
        (0.16, 0.04, 0.04, 1.0),
        roughness=0.82,
    )
    mat_mace_glow = scene_kit.make_painterly_mat(
        "Mat_GlowingMace",
        (0.05, 0.03, 0.02, 1.0),
        (0.22, 0.12, 0.05, 1.0),
        (0.55, 0.34, 0.12, 1.0),
        roughness=0.35,
        metallic=0.75,
        emission_col=(1.0, 0.38, 0.06, 1.0),
        emission_strength=2.2,
    )
    mat_ember = scene_kit.make_emissive_mat("Mat_RisingEmber", (1.0, 0.42, 0.06, 1.0), strength=14.0)
    mat_ash = scene_kit.make_painterly_mat(
        "Mat_AshSplinter",
        (0.03, 0.02, 0.02, 1.0),
        (0.08, 0.07, 0.07, 1.0),
        (0.16, 0.14, 0.14, 1.0),
        roughness=0.85,
    )

    # Dark battlefield ground
    scene_kit.add_terrain("Night_Kurukshetra", size=200.0, subdivisions=64, hill_amp=1.4, seed=20, mat=mat_charred, coll=col_env)

    # Foreground broken chariot wreck & tilted wheel rim framing bottom-left
    scene_kit.import_mesh(
        "SM_krk_chariot_wreck",
        "FG_Chariot_Wreck",
        loc=(-3.1, -3.2, 0.0),
        rot_deg=(6.0, -14.0, 34.0),
        target_height=2.65,
        mat=mat_wreck,
        coll=col_env,
    )
    _build_broken_wheel_rim(
        "FG_Broken_Wheel_Rim",
        loc=(-1.55, -4.6, 0.55),
        rot_deg=(18.0, 22.0, -28.0),
        radius=0.92,
        mat=mat_wreck,
        coll=col_env,
    )

    # Foreground infantry ring (Kaurava soldiers & Pandava archers looking up in awe)
    ring_spots = [
        (-4.2, -4.2, -25.0, "SM_krk_kaurava_soldier", 2.25),
        (-2.6, -4.9, -15.0, "SM_krk_pandava_archer", 1.95),
        (-1.1, -3.6, -8.0, "SM_krk_kaurava_soldier", 2.20),
        (1.4, -3.9, 10.0, "SM_krk_kaurava_soldier", 2.30),
        (2.7, -4.5, 18.0, "SM_krk_pandava_archer", 1.95),
        (4.1, -3.5, 28.0, "SM_krk_kaurava_soldier", 2.25),
        (-3.6, -1.5, -38.0, "SM_krk_kaurava_soldier", 2.30),
        (3.4, -1.3, 36.0, "SM_krk_kaurava_soldier", 2.25),
        (1.8, -1.9, 14.0, "SM_krk_pandava_archer", 1.90),
    ]
    for idx, (sx, sy, yaw, stem, th) in enumerate(ring_spots):
        scene_kit.import_mesh(
            stem,
            f"Infantry_Ring_{idx:02d}",
            loc=(sx, sy, 0.0),
            rot_deg=(0.0, 0.0, yaw),
            target_height=th,
            coll=col_env,
        )

    # Colossal Ghatotkacha Root rising out of the moonlit mist
    ghat_root = bpy.data.objects.new("Ghatotkacha_Colossus_Root", None)
    bpy.context.scene.collection.objects.link(ghat_root)
    scene_kit.link_to(ghat_root, col_hero)

    colossus = scene_kit.import_hero(
        "hanuman",
        "Ghatotkacha_Body",
        loc=(0.0, 5.5, 0.0),
        rot_deg=(0.0, 0.0, 180.0),
        target_height=8.8,
        mat=mat_colossus,
        coll=col_hero,
    )
    if colossus:
        colossus.parent = ghat_root
        # Strip tree/tail meshes from Hanuman base so silhouette reads cleanly as giant Ghatotkacha
        for child in list(colossus.children_recursive):
            if any(tag in child.name for tag in ("Tree_", "TailTuft")):
                bpy.data.objects.remove(child, do_unlink=True)

    # Rakshasa crown horns & billowing war cape
    horns = _build_rakshasa_horns("Ghatotkacha_Horns", (0.15, 5.4, 8.25), mat_colossus, col_hero)
    horns.parent = ghat_root

    cape = _build_billowing_cape("Ghatotkacha_WarCape", (0.0, 6.2, 6.9), mat_cape, frames, col_hero)
    cape.parent = ghat_root

    # Colossal glowing war mace held at his flank
    mace = scene_kit.import_mesh(
        "SM_krk_gada",
        "Ghatotkacha_WarMace",
        loc=(2.75, 4.9, 0.4),
        rot_deg=(78.0, 14.0, -18.0),
        target_height=4.8,
        mat=mat_mace_glow,
        coll=col_hero,
    )
    if mace:
        mace.parent = ghat_root

    mace_core = scene_kit.add_point_light("Mace_Ember_Glow", loc=(3.0, 4.8, 4.8), energy=1200.0, color=(1.0, 0.36, 0.06), radius=0.9, coll=col_lit)
    mace_core.parent = ghat_root

    # Slow towering supernatural ascent from mist across shot
    scene_kit.key_transform(
        ghat_root,
        1,
        frames,
        loc_start=(0.0, 0.0, -2.5),
        loc_end=(0.0, 0.0, 0.25),
        rot_start_deg=(2.0, 0.0, 0.0),
        rot_end_deg=(-1.5, 0.0, 0.0),
    )

    # Lighting: cold moonlight rim + luminous mist backlight + foreground firelight embers
    scene_kit.add_sun("Cold_Moonlight", rot_deg=(128.0, 12.0, 18.0), energy=4.8, color=(0.66, 0.82, 1.0), angle_deg=2.2, coll=col_lit)
    scene_kit.add_area_light(
        "Mist_Backlight_Wall",
        loc=(0.0, 15.5, 3.8),
        target=(0.0, 4.0, 4.2),
        energy=5500.0,
        size=13.0,
        color=(0.70, 0.86, 1.0),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Ember_UnderRim",
        loc=(0.0, 1.8, 0.4),
        target=(0.0, 5.5, 4.8),
        energy=1400.0,
        size=5.0,
        color=(1.0, 0.35, 0.06),
        coll=col_lit,
    )
    # Foreground battle firelights casting warm rim on wrecked chariot & infantry ring
    scene_kit.add_point_light("FG_Wreck_Fire", loc=(-2.2, -3.5, 0.65), energy=520.0, color=(1.0, 0.38, 0.08), radius=0.5, coll=col_lit)
    scene_kit.add_point_light("FG_Ring_Fire_R", loc=(3.2, -3.2, 0.55), energy=360.0, color=(1.0, 0.40, 0.10), radius=0.4, coll=col_lit)

    # Dense moonlit mist volume + rising ember sparks & dark ash splinters
    scene_kit.add_volumetric_box(
        "Moonlit_Mist_Volume",
        loc=(0.0, 4.0, 4.8),
        scale=(36.0, 34.0, 12.0),
        density=0.022,
        color=(0.60, 0.78, 0.96, 1.0),
        anisotropy=0.72,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Rising_Ember",
        count=58,
        origin_box=((-5.5, 5.5), (-5.0, 7.0), (0.1, 3.5)),
        vel_range=((-0.5, 0.7), (-0.4, 0.4), (1.4, 3.6)),
        radius=0.032,
        mat=mat_ember,
        frames=frames,
        seed=202,
        streak_scale=(0.5, 0.5, 2.2),
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Ash_Splinter",
        count=32,
        origin_box=((-4.5, 4.5), (-5.5, 4.0), (0.3, 4.2)),
        vel_range=((-0.8, 0.8), (-0.6, 0.6), (0.6, 1.8)),
        radius=0.045,
        mat=mat_ash,
        frames=frames,
        seed=303,
        streak_scale=(0.35, 0.15, 2.6),
        coll=col_vfx,
    )

    # 24mm low push-in locked below horizon looking up past wreck & soldiers to Ghatotkacha
    scene_kit.add_animated_camera(
        "Hero_Cam_CON0002",
        loc_start=(0.30, -8.1, 0.62),
        loc_end=(0.12, -5.9, 0.70),
        target_start=(0.0, 5.5, 3.6),
        target_end=(0.0, 5.5, 5.4),
        lens_mm=24.0,
        frames=frames,
        roll_start_deg=1.5,
        roll_end_deg=0.0,
        shake_amp=0.012,
        fstop=2.8,
        coll=col_lit,
    )

    return max(1, round(frames * 0.78))
