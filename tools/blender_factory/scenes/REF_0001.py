"""Bespoke scene module for REF-0001: Monumental Chariot & Rearing Horses Silhouette.

Matches REF-0001 contact sheet (Part A white/gold carved monument + Part B warm
bronze/sepia backlit chariot battle silhouette with flying wood splinters).
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Vector

import scene_kit


def _build_volcanic_plinth(
    name: str,
    loc: tuple[float, float, float],
    width: float,
    depth: float,
    height: float,
    mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Create a craggy dark volcanic rock plinth matching Part A's carved base."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    scene_kit.link_to(obj, coll)

    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    rng = random.Random(101)
    for v in bm.verts:
        nx = v.co.x * width
        ny = v.co.y * depth
        nz = (v.co.z + 0.5) * height
        # Taper slightly inward toward top & carve faceted basalt crags
        taper = 1.0 - 0.14 * max(0.0, v.co.z + 0.5)
        crag = (
            math.sin(nx * 1.4 + ny * 0.9) * 0.22
            + math.cos(ny * 1.7 - nz * 1.3) * 0.16
            + rng.uniform(-0.08, 0.08)
        )
        v.co = Vector((nx * taper + crag, ny * taper + crag * 0.7, nz))
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(mat)
    return obj


def _build_carved_wheel(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    radius: float,
    spokes: int,
    rim_mat: bpy.types.Material,
    gold_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build an ornate multi-spoked Balinese/Vedic carved chariot wheel."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    # Outer tire & inner carved ring
    for r_scale, tube_r, mat_use, suffix in (
        (1.0, radius * 0.085, rim_mat, "Rim"),
        (0.84, radius * 0.045, gold_mat, "InnerRing"),
    ):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=radius * r_scale,
            minor_radius=tube_r,
            major_segments=36,
            minor_segments=10,
            rotation=(0.0, math.radians(90.0), 0.0),
        )
        ring = bpy.context.active_object
        ring.name = f"{name}_{suffix}"
        ring.data.materials.append(mat_use)
        scene_kit.link_to(ring, coll)
        ring.parent = root

    # Ornate hub boss
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=18,
        radius=radius * 0.19,
        depth=radius * 0.28,
        rotation=(0.0, math.radians(90.0), 0.0),
    )
    hub = bpy.context.active_object
    hub.name = f"{name}_Hub"
    hub.data.materials.append(gold_mat)
    scene_kit.link_to(hub, coll)
    hub.parent = root

    # Radial spokes
    spoke_len = radius * 0.92
    for i in range(spokes):
        ang = (2.0 * math.pi * i) / spokes
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=8,
            radius=radius * 0.032,
            depth=spoke_len,
            location=(0.0, math.cos(ang) * spoke_len * 0.5, math.sin(ang) * spoke_len * 0.5),
            rotation=(math.radians(90.0) - ang, 0.0, 0.0),
        )
        sp = bpy.context.active_object
        sp.name = f"{name}_Spoke_{i:02d}"
        sp.data.materials.append(gold_mat if i % 2 == 0 else rim_mat)
        scene_kit.link_to(sp, coll)
        sp.parent = root

    return root


def _build_spear(
    name: str,
    loc: tuple[float, float, float],
    rot_deg: tuple[float, float, float],
    length: float,
    mat: bpy.types.Material,
    tip_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Build a heroic war spear / banner lance carried diagonally across the sky."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler(tuple(math.radians(a) for a in rot_deg), "XYZ")

    bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=0.032, depth=length)
    shaft = bpy.context.active_object
    shaft.name = f"{name}_Shaft"
    shaft.data.materials.append(mat)
    scene_kit.link_to(shaft, coll)
    shaft.parent = root

    bpy.ops.mesh.primitive_cone_add(
        vertices=8,
        radius1=0.09,
        radius2=0.005,
        depth=0.45,
        location=(0.0, 0.0, length * 0.5 + 0.20),
    )
    head = bpy.context.active_object
    head.name = f"{name}_Tip"
    head.data.materials.append(tip_mat)
    scene_kit.link_to(head, coll)
    head.parent = root
    return root


def build(spec: dict, frames: int = 48) -> int:
    col_env = scene_kit.make_collection("REF0001_Env")
    col_hero = scene_kit.make_collection("REF0001_Monument")
    col_vfx = scene_kit.make_collection("REF0001_VFX")
    col_lit = scene_kit.make_collection("REF0001_Lights")

    # High-value pale sky backlight matching Part A pale blue-cream & Part B blown sky
    scene_kit.setup_world_sky(
        horizon_col=(0.98, 0.92, 0.80, 1.0),
        mid_col=(0.88, 0.90, 0.92, 1.0),
        zenith_col=(0.66, 0.76, 0.88, 1.0),
        strength=1.45,
        sun_dir=(-0.52, -0.72, 0.34),
        sun_col=(1.0, 0.95, 0.84, 1.0),
        sun_glow_power=18.0,
    )

    # Materials blending Part A (white/gold on dark rock) and Part B (warm bronze silhouette)
    mat_rock = scene_kit.make_painterly_mat(
        "Mat_VolcanicRock",
        (0.04, 0.04, 0.045, 1.0),
        (0.09, 0.09, 0.10, 1.0),
        (0.18, 0.17, 0.16, 1.0),
        roughness=0.88,
        bump_strength=0.45,
        noise_scale=6.0,
    )
    mat_ivory_gold = scene_kit.make_painterly_mat(
        "Mat_IvoryBronze",
        (0.24, 0.17, 0.10, 1.0),
        (0.68, 0.56, 0.38, 1.0),
        (0.95, 0.90, 0.78, 1.0),
        roughness=0.42,
        metallic=0.28,
        bump_strength=0.25,
        noise_scale=10.0,
    )
    mat_burnished_gold = scene_kit.make_painterly_mat(
        "Mat_BurnishedGold",
        (0.28, 0.16, 0.04, 1.0),
        (0.74, 0.52, 0.16, 1.0),
        (1.0, 0.84, 0.38, 1.0),
        roughness=0.30,
        metallic=0.82,
        bump_strength=0.18,
        noise_scale=14.0,
    )
    mat_horse_carved = scene_kit.make_painterly_mat(
        "Mat_HorseCarved",
        (0.22, 0.15, 0.08, 1.0),
        (0.62, 0.48, 0.30, 1.0),
        (0.94, 0.88, 0.74, 1.0),
        roughness=0.48,
        metallic=0.15,
        bump_strength=0.26,
        noise_scale=12.0,
    )
    mat_foliage_dark = scene_kit.make_painterly_mat(
        "Mat_BackTrees",
        (0.04, 0.06, 0.04, 1.0),
        (0.08, 0.11, 0.07, 1.0),
        (0.14, 0.17, 0.11, 1.0),
        roughness=0.90,
    )
    mat_splinter = scene_kit.make_painterly_mat(
        "Mat_WoodSplinter",
        (0.07, 0.04, 0.02, 1.0),
        (0.18, 0.10, 0.04, 1.0),
        (0.32, 0.19, 0.08, 1.0),
        roughness=0.72,
    )
    mat_dust = scene_kit.make_emissive_mat("Mat_DustGlow", (0.98, 0.86, 0.64, 1.0), strength=1.4)

    # Terrain + dark volcanic rock pedestal + distant tree silhouettes (Part A lower third)
    scene_kit.add_terrain("Kurukshetra_Base", size=180.0, subdivisions=64, hill_amp=1.8, seed=7, mat=mat_rock, coll=col_env)
    _build_volcanic_plinth("Monument_Plinth", (0.0, 0.0, 0.0), width=11.0, depth=15.0, height=1.35, mat=mat_rock, coll=col_env)
    scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "Backdrop_Trees_L",
        loc=(-18.0, -24.0, -2.5),
        rot_deg=(0, 0, 25),
        target_height=16.0,
        mat=mat_foliage_dark,
        coll=col_env,
    )
    scene_kit.import_mesh(
        "SM_Vrindavan_banyan",
        "Backdrop_Trees_R",
        loc=(16.0, -26.0, -2.8),
        rot_deg=(0, 0, -40),
        target_height=15.0,
        mat=mat_foliage_dark,
        coll=col_env,
    )

    # Moving Monument / Chariot Surge Root angled diagonally (right-back to left-front)
    surge_root = bpy.data.objects.new("Chariot_Surge_Root", None)
    bpy.context.scene.collection.objects.link(surge_root)
    scene_kit.link_to(surge_root, col_hero)

    # Chariot positioned atop plinth, rotated 52 deg so horses surge toward upper-left
    chariot = scene_kit.import_mesh(
        "SM_krk_arjuna_chariot",
        "Monument_Chariot",
        loc=(1.6, 1.2, 1.15),
        rot_deg=(-6.0, 4.0, 52.0),
        target_height=5.6,
        mat=mat_ivory_gold,
        coll=col_hero,
    )
    if chariot:
        chariot.parent = surge_root

    # Ornate carved foreground spoked wheel anchored on the visible right-rear flank
    wheel = _build_carved_wheel(
        "Monument_SpokedWheel",
        loc=(3.25, 2.05, 2.15),
        rot_deg=(0.0, 0.0, 52.0),
        radius=1.18,
        spokes=16,
        rim_mat=mat_ivory_gold,
        gold_mat=mat_burnished_gold,
        coll=col_hero,
    )
    wheel.parent = surge_root
    scene_kit.key_transform(
        wheel,
        1,
        frames,
        rot_start_deg=(0.0, 0.0, 52.0),
        rot_end_deg=(-45.0, 0.0, 52.0),
    )

    # Rearing Horse Vanguard surging diagonally up & left
    horses_main = scene_kit.import_mesh(
        "SM_krk_horse_team",
        "Rearing_Horse_Team",
        loc=(-2.5, -2.1, 1.45),
        rot_deg=(24.0, -4.0, 52.0),
        target_height=2.85,
        mat=mat_horse_carved,
        coll=col_hero,
    )
    if horses_main:
        horses_main.parent = surge_root

    for idx, (hx, hy, hz, pitch, yaw_off) in enumerate([
        (-3.6, -1.4, 1.65, 32.0, 8.0),
        (-1.6, -3.5, 1.55, 29.0, -7.0),
    ]):
        h_extra = scene_kit.import_mesh(
            "SM_krk_horse_white",
            f"Rearing_Horse_Flank_{idx}",
            loc=(hx, hy, hz),
            rot_deg=(pitch, 0.0, 52.0 + yaw_off),
            target_height=2.95,
            mat=mat_horse_carved,
            coll=col_hero,
        )
        if h_extra:
            h_extra.parent = surge_root

    # Heroic Braced Warrior / Archer Silhouette at apex of chariot + Charioteer
    hero_archer = scene_kit.import_hero(
        "arjuna",
        "Hero_Braced_Warrior",
        loc=(1.75, 1.35, 2.85),
        rot_deg=(0.0, 0.0, 56.0),
        target_height=2.25,
        mat=mat_burnished_gold,
        coll=col_hero,
    )
    if hero_archer:
        hero_archer.parent = surge_root

    hero_driver = scene_kit.import_hero(
        "krishna",
        "Hero_Charioteer",
        loc=(0.45, 0.25, 2.45),
        rot_deg=(10.0, 0.0, 52.0),
        target_height=1.95,
        mat=mat_ivory_gold,
        coll=col_hero,
    )
    if hero_driver:
        hero_driver.parent = surge_root

    # Diagonal war spear / lance held across sky silhouette (Part B signature)
    spear = _build_spear(
        "Hero_Sky_Spear",
        loc=(1.45, 1.10, 4.45),
        rot_deg=(-46.0, 12.0, 52.0),
        length=4.4,
        mat=mat_splinter,
        tip_mat=mat_burnished_gold,
        coll=col_hero,
    )
    spear.parent = surge_root

    # Dynamic forward surge + slight monumental tilt over the shot
    scene_kit.key_transform(
        surge_root,
        1,
        frames,
        loc_start=(0.35, 0.25, 0.0),
        loc_end=(-0.75, -0.60, 0.08),
        rot_start_deg=(0.0, 0.0, 0.0),
        rot_end_deg=(1.5, -1.0, 0.0),
    )

    # Lighting: strong bright pale sky backlight casting bronze/ivory silhouettes + soft overcast fill
    scene_kit.add_sun("Sky_Backlight_Sun", rot_deg=(72.0, 12.0, 145.0), energy=6.5, color=(1.0, 0.92, 0.78), angle_deg=4.5, coll=col_lit)
    scene_kit.add_area_light(
        "Overcast_Shadow_Fill",
        loc=(6.5, 7.0, 2.5),
        target=(0.0, 0.0, 3.0),
        energy=900.0,
        size=8.0,
        color=(0.76, 0.85, 0.98),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Rim_Bronze_Glow",
        loc=(-6.0, -7.5, 4.2),
        target=(1.0, 0.8, 3.2),
        energy=1800.0,
        size=6.0,
        color=(1.0, 0.80, 0.48),
        coll=col_lit,
    )

    # Dusty haze atmosphere + flying wood splinter debris & dust motes
    scene_kit.add_volumetric_box(
        "Dust_Haze_Box",
        loc=(0.0, 0.0, 7.0),
        scale=(42.0, 42.0, 18.0),
        density=0.011,
        color=(0.94, 0.86, 0.72, 1.0),
        anisotropy=0.62,
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Wood_Splinter",
        count=46,
        origin_box=((-4.5, 3.5), (-3.5, 3.0), (1.2, 4.5)),
        vel_range=((-3.2, -0.6), (-1.8, 1.8), (0.8, 3.2)),
        radius=0.055,
        mat=mat_splinter,
        frames=frames,
        seed=17,
        streak_scale=(0.22, 0.22, 4.2),
        coll=col_vfx,
    )
    scene_kit.add_animated_particles(
        "Dust_Mote",
        count=40,
        origin_box=((-5.0, 4.5), (-4.0, 3.5), (0.6, 5.2)),
        vel_range=((-1.8, 0.4), (-1.2, 1.2), (0.4, 1.6)),
        radius=0.04,
        mat=mat_dust,
        frames=frames,
        seed=29,
        streak_scale=(1.4, 1.4, 0.8),
        coll=col_vfx,
    )

    # 20mm steep upward low-angle camera below wheel height, tracking closer & forward
    scene_kit.add_animated_camera(
        "Hero_Cam_REF0001",
        loc_start=(5.9, 5.4, 0.65),
        loc_end=(4.6, 4.1, 0.92),
        target_start=(-0.3, -0.4, 3.35),
        target_end=(-0.7, -0.8, 3.55),
        lens_mm=20.0,
        frames=frames,
        roll_start_deg=-3.5,
        roll_end_deg=-1.5,
        shake_amp=0.022,
        fstop=3.5,
        coll=col_lit,
    )

    return max(1, round(frames * 0.58))
