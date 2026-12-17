"""Bespoke Blender scene module for REF-0019: Monumental Ruined Stone Torana & Cyan Core.

Matches REF-0019_Df94HgBjg7B.jpg & manifest spec:
- Monumental frame-within-frame: towering weathered carved Indian stone archway /
  ruined torana (~14m high) in pitch-dark midnight-cobalt silhouette framing a small
  lone warrior standing atop jagged foreground boulders in the lower-third center.
- Hero silhouette (`arjuna_bare`) with dark billowing cloak & raised sword blade
  angled diagonally overhead in solitary vow/victory pose.
- Blinding electric cyan-white core spot & volumetric light rays exploding from behind
  the hero & boulders, casting razor-thin cyan edge-rim highlights along the inner
  stone arch jambs, carved pilasters, and broken lintel blocks.
- Subtle panoramic camera glide across the monumental threshold (`frames`).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


# ---------------------------------------------------------------------------
# Procedural Architecture & Boulder Builders
# ---------------------------------------------------------------------------

def _build_weathered_block(
    name: str,
    loc: tuple[float, float, float],
    size_xyz: tuple[float, float, float],
    seed: int,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a chipped, weathered carved stone block for the ruined torana."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    rng = random.Random(seed)
    sx, sy, sz = size_xyz
    for v in bm.verts:
        vx, vy, vz = v.co.x * sx, v.co.y * sy, v.co.z * sz
        chip = (
            math.sin(vx * 1.9 + vz * 2.3) * 0.06
            + math.cos(vy * 2.1 - vz * 1.7) * 0.05
            + rng.uniform(-0.035, 0.035)
        )
        v.co = Vector((vx + chip, vy + chip * 0.8, vz + chip * 0.5))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def _build_ruined_torana_arch(
    stone_mat: bpy.types.Material,
    trim_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Build the towering (~13.5m) weathered stone archway with inner jambs & broken crown."""
    # Left & Right main stepped stone piers (opening width ~5.4m, total span ~12.5m)
    for side, sx in (("L", -1.0), ("R", 1.0)):
        # Stacked weathered masonry pier blocks
        for i in range(9):
            z_c = 0.7 + i * 1.15
            w_blk = 2.6 + (0.25 if i < 2 else 0.0) - (0.12 if i > 6 else 0.0)
            d_blk = 2.4 + (0.18 if i % 2 == 0 else -0.08)
            _build_weathered_block(
                f"Torana_Pier_{side}_{i:02d}",
                (sx * (3.95 + (0.08 if i % 2 else 0.0)), 0.0, z_c),
                (w_blk, d_blk, 1.12),
                seed=1900 + i * 17 + (0 if sx < 0 else 500),
                mat=stone_mat,
                coll=coll,
            )

        # Crisp inner fluted pilaster jambs specifically positioned to catch razor cyan rim-light
        for j_idx, (jx, jy, jw) in enumerate((
            (sx * 2.52, -0.45, 0.36),
            (sx * 2.68, 0.25, 0.42),
            (sx * 2.95, -0.78, 0.30),
        )):
            _build_weathered_block(
                f"Torana_InnerJamb_{side}_{j_idx}",
                (jx, jy, 4.9),
                (jw, 0.48, 9.8),
                seed=2100 + j_idx + (0 if sx < 0 else 90),
                mat=trim_mat,
                coll=coll,
            )

        # Stepped outer buttress ruins
        _build_weathered_block(
            f"Torana_Buttress_{side}",
            (sx * 5.65, 0.35, 3.2),
            (1.9, 2.1, 6.4),
            seed=2200 + (0 if sx < 0 else 40),
            mat=stone_mat,
            coll=coll,
        )

    # Arched / corbelled inner vault & broken upper lintel entablature
    arch_segs = 11
    arch_r = 2.62
    arch_cz = 8.45
    for i in range(arch_segs):
        t = i / (arch_segs - 1)
        ang = math.pi * (0.06 + 0.88 * t)
        ax = math.cos(ang) * arch_r
        az = arch_cz + math.sin(ang) * (arch_r * 0.82)
        rot_y = math.degrees(ang - math.pi * 0.5)
        blk = _build_weathered_block(
            f"Torana_ArchVoussoir_{i:02d}",
            (ax, -0.15, az),
            (0.95, 1.85, 0.85),
            seed=2300 + i,
            mat=trim_mat,
            coll=coll,
        )
        blk.rotation_euler = Euler((0.0, math.radians(-rot_y), 0.0), "XYZ")

    # Ruined upper broken entablature & flanking temple crown blocks
    crown_blocks = [
        ("Crown_L_Lower", (-3.8, 0.0, 11.4), (3.4, 2.5, 1.4), 2401),
        ("Crown_L_Upper", (-4.4, 0.1, 12.8), (2.2, 2.2, 1.5), 2402),
        ("Crown_R_Lower", (3.7, 0.0, 11.3), (3.5, 2.6, 1.35), 2403),
        ("Crown_R_Upper", (4.2, -0.1, 12.7), (2.4, 2.1, 1.6), 2404),
        ("Crown_Center_BrokenL", (-1.45, 0.0, 11.35), (1.7, 2.1, 1.2), 2405),
        ("Crown_Center_BrokenR", (1.65, 0.05, 11.2), (1.5, 2.0, 1.05), 2406),
    ]
    for cname, cloc, csz, cseed in crown_blocks:
        _build_weathered_block(cname, cloc, csz, seed=cseed, mat=stone_mat, coll=coll)

    # Carved Indian spire/amalaka ruins perched on the upper left/right shoulders
    for side, sx in (("L", -1.0), ("R", 1.0)):
        scene_kit.import_mesh(
            "amalaka-spire-stone-optimized",
            f"Torana_Amalaka_{side}",
            loc=(sx * 4.4, 0.0, 13.3),
            rot_deg=(0.0, 0.0, 18.0 * sx),
            target_height=1.6,
            ground=True,
            mat=stone_mat,
            coll=coll,
        )


def _build_boulder_mound(stone_mat: bpy.types.Material, coll: bpy.types.Collection) -> None:
    """Build jagged foreground & threshold boulders supporting the lone hero."""
    boulder_specs = [
        ("Threshold_Hero_Boulder", (0.0, -0.35, 0.85), (1.45, 1.25, 1.15), (8, -6, 15), 3101),
        ("Threshold_Boulder_L1", (-1.55, -0.85, 0.58), (1.35, 1.15, 0.95), (-12, 18, 35), 3102),
        ("Threshold_Boulder_R1", (1.45, -0.75, 0.62), (1.40, 1.10, 0.98), (14, -15, -28), 3103),
        ("Threshold_Boulder_L2", (-2.65, -1.65, 0.42), (1.55, 1.35, 0.85), (5, 12, 55), 3104),
        ("Threshold_Boulder_R2", (2.55, -1.55, 0.45), (1.50, 1.30, 0.82), (-8, -10, -48), 3105),
        ("Threshold_Boulder_Front", (0.25, -2.15, 0.25), (1.85, 1.20, 0.62), (4, 6, 12), 3106),
    ]
    for bname, bloc, bscale, brot, bseed in boulder_specs:
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=bloc)
        b = bpy.context.active_object
        b.name = bname
        b.scale = bscale
        b.rotation_euler = Euler(tuple(math.radians(a) for a in brot), "XYZ")
        scene_kit.link_to(b, coll)

        bm = bmesh.new()
        bm.from_mesh(b.data)
        rng = random.Random(bseed)
        for v in bm.verts:
            fac = 1.0 + 0.24 * math.sin(v.co.x * 3.2 + v.co.z * 2.7) + rng.uniform(-0.10, 0.10)
            v.co *= fac
        bm.normal_update()
        bm.to_mesh(b.data)
        bm.free()
        b.data.materials.append(stone_mat)


def _build_warrior_sword_and_cape(
    dark_mat: bpy.types.Material,
    edge_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> tuple[bpy.types.Object, bpy.types.Object]:
    """Build the raised diagonal blade and billowing dark hero cape."""
    # Diagonal raised sword
    sword_root = bpy.data.objects.new("Hero_Raised_Sword", None)
    bpy.context.scene.collection.objects.link(sword_root)
    scene_kit.link_to(sword_root, coll)

    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.018, depth=0.30, location=(0.0, 0.0, 0.0))
    hilt = bpy.context.active_object
    hilt.name = "Sword_Hilt"
    hilt.data.materials.append(dark_mat)
    scene_kit.link_to(hilt, coll)
    hilt.parent = sword_root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.16))
    guard = bpy.context.active_object
    guard.name = "Sword_Guard"
    guard.scale = (0.24, 0.04, 0.04)
    guard.data.materials.append(dark_mat)
    scene_kit.link_to(guard, coll)
    guard.parent = sword_root

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.82))
    blade = bpy.context.active_object
    blade.name = "Sword_Blade"
    blade.scale = (0.048, 0.014, 1.25)
    blade.data.materials.append(edge_mat)
    scene_kit.link_to(blade, coll)
    blade.parent = sword_root

    # Flowing cape silhouette
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=12, size=1.0)
    cape = bpy.context.active_object
    cape.name = "Hero_Threshold_Cape"
    scene_kit.link_to(cape, coll)
    bm = bmesh.new()
    bm.from_mesh(cape.data)
    for v in bm.verts:
        u = v.co.x
        t = 0.5 - v.co.y
        x = u * (0.28 + 0.65 * t) - 0.35 * (t ** 1.1)
        y = -0.15 + 0.45 * t
        z = 1.38 - 1.15 * t + math.sin(u * 8.0 + t * 5.0) * 0.06
        v.co = Vector((x, y, z))
    bm.normal_update()
    bm.to_mesh(cape.data)
    bm.free()
    cape.data.materials.append(dark_mat)
    for p in cape.data.polygons:
        p.use_smooth = True

    return sword_root, cape


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------

def build(spec: dict, frames: int = 48) -> int:
    """Build REF-0019: Monumental Ruined Stone Torana with Blinding Cyan Volumetric Core."""
    col_env = scene_kit.make_collection("REF0019_Archway")
    col_hero = scene_kit.make_collection("REF0019_Hero")
    col_vfx = scene_kit.make_collection("REF0019_Cyan_VFX")
    col_lit = scene_kit.make_collection("REF0019_Lights_Cam")

    # Midnight navy-cobalt ambient sky pierced by cyan horizon glow behind archway
    scene_kit.setup_world_sky(
        horizon_col=(0.015, 0.10, 0.22, 1.0),
        mid_col=(0.005, 0.020, 0.068, 1.0),
        zenith_col=(0.002, 0.005, 0.022, 1.0),
        strength=0.18,
        sun_dir=(0.0, 0.98, 0.12),
        sun_col=(0.25, 0.88, 1.0, 1.0),
        sun_glow_power=28.0,
    )

    mat_cobalt_stone = scene_kit.make_painterly_mat(
        "Mat_Midnight_Cobalt_Stone",
        (0.006, 0.012, 0.030, 1.0),
        (0.018, 0.042, 0.088, 1.0),
        (0.048, 0.115, 0.210, 1.0),
        roughness=0.80,
        bump_strength=0.52,
        noise_scale=9.5,
    )
    mat_jamb_rim = scene_kit.make_painterly_mat(
        "Mat_Razor_Rim_Stone",
        (0.008, 0.018, 0.042, 1.0),
        (0.025, 0.065, 0.135, 1.0),
        (0.080, 0.220, 0.380, 1.0),
        roughness=0.52,
        bump_strength=0.38,
        noise_scale=12.0,
    )
    mat_hero_silhouette = scene_kit.make_flat_mat(
        "Mat_Hero_Shadow_Silhouette",
        (0.005, 0.010, 0.025, 1.0),
        roughness=0.65,
    )
    mat_blade_edge = scene_kit.make_flat_mat(
        "Mat_Blade_Rim_Steel",
        (0.18, 0.45, 0.65, 1.0),
        roughness=0.20,
        metallic=0.92,
    )
    mat_cyan_core = scene_kit.make_emissive_mat("Mat_Electric_Cyan_Core", (0.55, 0.95, 1.0, 1.0), strength=24.0)
    mat_cyan_mote = scene_kit.make_emissive_mat("Mat_Cyan_Dust_Mote", (0.35, 0.90, 1.0, 1.0), strength=10.0)

    # 1. Ground plane + towering ruined carved torana + boulder mound
    scene_kit.add_terrain("Threshold_Ground", size=140.0, subdivisions=56, hill_amp=1.2, seed=19, mat=mat_cobalt_stone, coll=col_env)
    _build_ruined_torana_arch(mat_cobalt_stone, mat_jamb_rim, col_env)
    _build_boulder_mound(mat_cobalt_stone, col_env)

    # 2. Small lone hero silhouette standing atop the central threshold boulder raising sword
    hero_root = bpy.data.objects.new("Threshold_Warrior_Root", None)
    bpy.context.scene.collection.objects.link(hero_root)
    scene_kit.link_to(hero_root, col_hero)
    hero_root.location = (0.0, -0.35, 1.92)

    warrior = scene_kit.import_hero(
        "arjuna_bare",
        "Threshold_Warrior",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, -14.0),
        target_height=1.78,
        ground=True,
        mat=mat_hero_silhouette,
        coll=col_hero,
    )
    if warrior:
        warrior.parent = hero_root

    sword, cape = _build_warrior_sword_and_cape(mat_hero_silhouette, mat_blade_edge, col_hero)
    sword.parent = hero_root
    sword.location = (0.16, -0.05, 1.68)
    sword.rotation_euler = Euler((math.radians(-12.0), math.radians(-58.0), math.radians(15.0)), "XYZ")
    cape.parent = hero_root

    # Subtle living wind breath on cape & blade across frames
    scene_kit.key_transform(
        cape,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, -3.0),
        rot_end_deg=(2.0, -4.0, 4.0),
    )

    # 3. Blinding Cyan Core Orb + Volumetric Beam Haze + Floating Cyan Dust Motes
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=0.95, location=(0.0, 4.2, 2.75))
    core_orb = bpy.context.active_object
    core_orb.name = "Cyan_Core_Bloom_Orb"
    core_orb.data.materials.append(mat_cyan_core)
    scene_kit.link_to(core_orb, col_vfx)

    scene_kit.add_volumetric_box(
        name="Torana_Cyan_Volumetric_Haze",
        loc=(0.0, 1.5, 5.2),
        scale=(22.0, 26.0, 16.0),
        density=0.012,
        color=(0.28, 0.84, 1.0, 1.0),
        anisotropy=0.76,
        coll=col_vfx,
    )

    scene_kit.add_animated_particles(
        prefix="Cyan_Threshold_Mote",
        count=75,
        origin_box=((-3.2, 3.2), (-2.5, 4.0), (0.6, 8.5)),
        vel_range=((-0.18, 0.18), (-0.25, 0.05), (0.25, 0.75)),
        radius=0.010,
        mat=mat_cyan_mote,
        frames=frames,
        seed=1919,
        coll=col_vfx,
    )

    # 4. Intense Rear Cool Cyan-White Volumetric Spot + Core Point Lights + Subtle Cobalt Front Fill
    spot_lt = bpy.data.lights.new("Blinding_Cyan_Back_Spot", "SPOT")
    spot_lt.energy = 62000.0
    spot_lt.color = (0.36, 0.90, 1.0)
    spot_lt.spot_size = math.radians(64.0)
    spot_lt.spot_blend = 0.55
    spot_lt.shadow_soft_size = 0.45
    spot_obj = bpy.data.objects.new("Blinding_Cyan_Back_Spot", spot_lt)
    bpy.context.scene.collection.objects.link(spot_obj)
    scene_kit.link_to(spot_obj, col_lit)
    spot_obj.location = (0.0, 6.2, 2.75)
    spot_obj.rotation_euler = (Vector((0.0, -3.5, 2.3)) - spot_obj.location).to_track_quat("-Z", "Y").to_euler()

    # Core white-cyan burst right behind hero's knees/boulder crest
    scene_kit.add_point_light(
        "Cyan_Core_Burst",
        loc=(0.0, 1.65, 2.45),
        energy=8500.0,
        color=(0.55, 0.95, 1.0),
        radius=0.55,
        coll=col_lit,
    )
    # Razor rim lights grazing left & right inner stone jambs
    for side, sx in (("L", -1.0), ("R", 1.0)):
        scene_kit.add_area_light(
            f"Jamb_Cyan_Rim_{side}",
            loc=(sx * 1.4, 2.5, 5.8),
            target=(sx * 2.6, -0.3, 5.2),
            energy=2200.0,
            size=3.2,
            color=(0.24, 0.82, 1.0),
            coll=col_lit,
        )

    # Faint front cobalt ambient fill so stone texture remains readable inside shadows
    scene_kit.add_area_light(
        "Front_Cobalt_Fill",
        loc=(0.0, -14.0, 3.5),
        target=(0.0, 0.0, 5.0),
        energy=120.0,
        size=10.0,
        color=(0.10, 0.25, 0.62),
        coll=col_lit,
    )

    # 5. Monumental Panoramic Carousel Camera Drift looking up through the arch
    scene_kit.add_animated_camera(
        name="REF0019_Arch_Cam",
        loc_start=(-0.38, -20.5, 1.85),
        loc_end=(0.38, -19.5, 1.95),
        target_start=(0.0, 0.0, 6.25),
        target_end=(0.0, 0.0, 6.05),
        lens_mm=26.0,
        frames=frames,
        roll_start_deg=0.0,
        roll_end_deg=0.0,
        fstop=4.0,
        coll=col_lit,
    )

    hero_frame = max(1, min(frames, frames // 2))
    return hero_frame
