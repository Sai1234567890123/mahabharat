"""Bespoke scene module for CON-0044: Gopuram Corridor Earthquake Flight (S1E08 / S6 — City Skies).

Matches work/contact_sheets/REF-0015_DgCYyshPE7v.jpg & manifest spec:
- High-speed dynamic banked rear-chase along a dramatic sky corridor flanked by
  towering carved sandstone shikharas & gopurams rising from lush jungle cliffs.
- Tectonic earthquake upheaval: uprooted carved sandstone blocks, shattered temple
  slabs, and jagged boulders hovering & spinning in mid-air while debris streams
  and lightning flickers beneath dark overcast thunderclouds.
- Animated `hanuman` hero in horizontal forward flight gripping golden `SM_krk_gada`
  at his right side, weaving in a banked S-curve through the shikhara corridor.
- Lighting: overcast slate storm key + crisp warm bronze/gold speculars on the
  hero crown, Gada, and carved sandstone shikhara tiers, plus volumetric storm haze.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _catmull_rom(pts: list[Vector], t: float) -> Vector:
    n = len(pts) - 1
    u = max(0.0, min(1.0, t)) * n
    i = min(n - 1, int(u))
    f = u - i
    p0 = pts[max(0, i - 1)]
    p1 = pts[i]
    p2 = pts[min(n, i + 1)]
    p3 = pts[min(n, i + 2)]
    f2 = f * f
    f3 = f2 * f
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * f
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * f2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * f3
    )


def _build_shikhara_tower(
    name: str,
    loc: tuple[float, float, float],
    rot_z_deg: float,
    height: float,
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    bronze_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> bpy.types.Object:
    """Assemble a monumental tapering carved sandstone shikhara/gopuram tower without overhang caps."""
    root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(root)
    scene_kit.link_to(root, coll)
    root.location = loc
    root.rotation_euler = Euler((0.0, 0.0, math.radians(rot_z_deg)), "XYZ")

    use_gopuram = (hash(name) % 2 == 0)
    stem = "SM_Dwaraka_gopuram_0" if use_gopuram else "SM_Dwaraka_gold_shikhara_0"
    tower = scene_kit.import_mesh(
        stem,
        f"{name}_Tower",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=height * 0.88,
        mat=stone_mat if use_gopuram else moss_mat,
        coll=coll,
    )
    if tower:
        tower.parent = root
        tower.location = (0.0, 0.0, 0.0)

    # Crowned amalaka & bronze kalasha finial catching slate-sky & warm bronze speculars
    amalaka = scene_kit.import_mesh(
        "amalaka-spire-stone-optimized",
        f"{name}_AmalakaCrown",
        loc=(0.0, 0.0, height * 0.84),
        rot_deg=(0.0, 0.0, 0.0),
        target_height=height * 0.16,
        mat=bronze_mat,
        coll=coll,
    )
    if amalaka:
        amalaka.parent = root
        amalaka.location = (0.0, 0.0, height * 0.84)

    return root


def _build_thunderclouds(
    cloud_mat: bpy.types.Material,
    bolt_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> bpy.types.Object | None:
    """Build towering dark thundercloud banks overhead with an internal storm lightning fork."""
    rng = random.Random(4409)
    for idx in range(28):
        cx = rng.uniform(-42.0, 42.0)
        cy = rng.uniform(5.0, 130.0)
        cz = rng.uniform(24.0, 38.0)
        rad = rng.uniform(5.5, 11.5)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rad, location=(cx, cy, cz))
        c = bpy.context.active_object
        c.name = f"Thundercloud_{idx:02d}"
        c.scale = (rng.uniform(1.3, 2.2), rng.uniform(1.1, 1.8), rng.uniform(0.38, 0.62))
        bpy.ops.object.shade_smooth()

        bm = bmesh.new()
        bm.from_mesh(c.data)
        ox, oy = rng.uniform(0.0, 40.0), rng.uniform(0.0, 40.0)
        for v in bm.verts:
            puff = 1.0 + 0.24 * math.sin((v.co.x + ox) * 0.8) * math.cos((v.co.y + oy) * 0.9)
            v.co *= puff
        bm.normal_update()
        bm.to_mesh(c.data)
        bm.free()

        c.data.materials.append(cloud_mat)
        scene_kit.link_to(c, coll)
        scene_kit.key_transform(
            c,
            1,
            frames,
            loc_start=(cx, cy, cz),
            loc_end=(cx + rng.uniform(-1.5, 1.5), cy - 1.8, cz + rng.uniform(-0.4, 0.4)),
        )

    # Jagged multi-segment storm lightning fork in the upper-right sky
    bolt_curve = bpy.data.curves.new("Storm_Lightning_Fork", "CURVE")
    bolt_curve.dimensions = "3D"
    bolt_curve.bevel_depth = 0.085
    bolt_curve.bevel_resolution = 2
    sp = bolt_curve.splines.new("POLY")
    bolt_pts = [
        (11.5, 86.0, 32.0),
        (9.2, 87.0, 28.5),
        (10.6, 87.5, 25.0),
        (7.4, 88.0, 21.5),
        (8.8, 88.5, 18.2),
        (5.2, 89.5, 14.5),
    ]
    sp.points.add(len(bolt_pts) - 1)
    for pt, co in zip(sp.points, bolt_pts):
        pt.co = (co[0], co[1], co[2], 1.0)
    bolt = bpy.data.objects.new("Storm_Lightning_Fork", bolt_curve)
    bpy.context.scene.collection.objects.link(bolt)
    bolt_curve.materials.append(bolt_mat)
    scene_kit.link_to(bolt, coll)
    flash_lt = scene_kit.add_point_light(
        "Storm_Lightning_Flash",
        loc=(7.5, 84.0, 24.0),
        energy=120.0,
        color=(0.68, 0.84, 1.0),
        radius=3.5,
        coll=coll,
    )
    flash_peak = max(2, round(frames * 0.54))
    for f, eng in (
        (1, 80.0),
        (max(1, flash_peak - 3), 120.0),
        (flash_peak, 4200.0),
        (min(frames, flash_peak + 4), 160.0),
        (frames, 90.0),
    ):
        flash_lt.data.energy = eng
        flash_lt.data.keyframe_insert("energy", frame=f)

    return bolt


def _build_uprooted_tectonic_debris(
    stone_mat: bpy.types.Material,
    moss_mat: bpy.types.Material,
    dust_mat: bpy.types.Material,
    frames: int,
    coll: bpy.types.Collection,
) -> None:
    """Create levitating uprooted sandstone monoliths, fractured plinths, and hovering boulders."""
    rng = random.Random(4417)
    for idx in range(42):
        side = -1.0 if idx % 2 == 0 else 1.0
        # Keep the center flight path clean while flanking & upper/lower spaces are packed with hovering debris
        bx = side * rng.uniform(3.4, 14.5)
        if idx % 6 == 0:
            bx = rng.uniform(-2.6, 2.6)
            bz = rng.choice([rng.uniform(-3.0, 1.2), rng.uniform(10.5, 16.0)])
        else:
            bz = rng.uniform(-2.0, 15.0)
        by = rng.uniform(6.0, 82.0)

        if idx % 3 == 0:
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(bx, by, bz))
            rock = bpy.context.active_object
            rock.name = f"Uprooted_Slab_{idx:02d}"
            rock.scale = (rng.uniform(0.6, 1.7), rng.uniform(0.6, 1.8), rng.uniform(0.45, 1.3))
            mat_use = stone_mat
        else:
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=rng.uniform(0.42, 1.35), location=(bx, by, bz))
            rock = bpy.context.active_object
            rock.name = f"Hover_Boulder_{idx:02d}"
            rock.scale = (rng.uniform(0.8, 1.3), rng.uniform(0.8, 1.3), rng.uniform(0.6, 1.15))
            bm = bmesh.new()
            bm.from_mesh(rock.data)
            for v in bm.verts:
                v.co += Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)))
            bm.normal_update()
            bm.to_mesh(rock.data)
            bm.free()
            mat_use = moss_mat

        rock.data.materials.append(mat_use)
        scene_kit.link_to(rock, coll)

        r0 = (rng.uniform(0, 50), rng.uniform(0, 50), rng.uniform(0, 50))
        r1 = (r0[0] + rng.uniform(-35, 45), r0[1] + rng.uniform(-35, 45), r0[2] + rng.uniform(-25, 35))
        scene_kit.key_transform(
            rock,
            1,
            frames,
            loc_start=(bx, by, bz),
            loc_end=(bx + rng.uniform(-0.6, 0.6), by - rng.uniform(0.5, 2.2), bz + rng.uniform(0.6, 2.6)),
            rot_start_deg=r0,
            rot_end_deg=r1,
        )

    # Streaming tectonic gravel & dust streaks rushing past camera
    scene_kit.add_animated_particles(
        prefix="Earthquake_Debris_Streak",
        count=70,
        origin_box=((-12.0, 12.0), (6.0, 72.0), (-2.0, 14.0)),
        vel_range=((-1.0, 1.0), (-14.0, -6.5), (0.2, 2.2)),
        radius=0.045,
        mat=stone_mat,
        frames=frames,
        seed=4422,
        streak_scale=(0.55, 2.8, 0.55),
        coll=coll,
    )
    scene_kit.add_animated_particles(
        prefix="Upheaval_Dust_Motes",
        count=45,
        origin_box=((-14.0, 14.0), (8.0, 70.0), (-3.0, 13.0)),
        vel_range=((-0.8, 0.8), (-9.0, -3.5), (0.6, 2.0)),
        radius=0.08,
        mat=dust_mat,
        frames=frames,
        seed=4429,
        streak_scale=(1.2, 2.4, 0.7),
        coll=coll,
    )


def _build_dhoti_ribbon(mat: bpy.types.Material, coll: bpy.types.Collection, frames: int) -> bpy.types.Object:
    """Build a slender tapered saffron-red dhoti sash fluttering behind flying Hanuman."""
    bm = bmesh.new()
    rows, cols = 12, 4
    grid: list[list[bmesh.types.BMVert]] = []
    for r in range(rows):
        t = r / (rows - 1)
        y = -t * 1.25
        z = math.sin(t * math.pi * 2.2) * 0.08 + t * 0.05
        w = 0.11 * (1.0 - 0.65 * t)
        row_v = []
        for c in range(cols):
            u = (c / (cols - 1)) - 0.5
            row_v.append(bm.verts.new((u * w * 2.0, y, z + math.cos(u * 3.0) * 0.015)))
        grid.append(row_v)
    for r in range(rows - 1):
        for c in range(cols - 1):
            bm.faces.new((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]))
    bm.normal_update()
    mesh = bpy.data.meshes.new("CON0044_Dhoti_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("CON0044_Dhoti_Tail", mesh)
    bpy.context.scene.collection.objects.link(obj)
    scene_kit.link_to(obj, coll)
    obj.data.materials.append(mat)
    for idx in range(9):
        f = 1 + round((idx / 8) * (frames - 1))
        obj.rotation_euler = Euler((math.radians(8.0 * math.sin(idx * 1.7)), 0.0, math.radians(11.0 * math.cos(idx * 1.4))), "XYZ")
        obj.keyframe_insert("rotation_euler", frame=f)
    return obj


def build(spec: dict, frames: int = 48) -> int:
    sc = bpy.context.scene
    sc.view_settings.exposure = -0.10

    col_env = scene_kit.make_collection("CON0044_ShikharaCorridor")
    col_sky = scene_kit.make_collection("CON0044_Thunderclouds")
    col_hero = scene_kit.make_collection("CON0044_Hanuman")
    col_fx = scene_kit.make_collection("CON0044_EarthquakeVFX")
    col_lit = scene_kit.make_collection("CON0044_LightsCam")

    # Overcast stormy slate sky matching REF-0015 row 3/4 thunderclouds
    scene_kit.setup_world_sky(
        horizon_col=(0.22, 0.27, 0.34, 1.0),
        mid_col=(0.09, 0.12, 0.17, 1.0),
        zenith_col=(0.024, 0.036, 0.064, 1.0),
        strength=0.95,
        sun_dir=(-0.22, 0.88, 0.34),
        sun_col=(0.86, 0.89, 0.96, 1.0),
        sun_glow_power=14.0,
    )

    mat_sandstone = scene_kit.make_painterly_mat(
        "Mat_Carved_Sandstone",
        dark_col=(0.075, 0.055, 0.042, 1.0),
        mid_col=(0.25, 0.18, 0.13, 1.0),
        bright_col=(0.46, 0.35, 0.23, 1.0),
        roughness=0.70,
        bump_strength=0.38,
        noise_scale=9.0,
    )
    mat_moss_rock = scene_kit.make_painterly_mat(
        "Mat_Mossy_Earthquake_Stone",
        dark_col=(0.04, 0.048, 0.042, 1.0),
        mid_col=(0.13, 0.135, 0.115, 1.0),
        bright_col=(0.26, 0.24, 0.19, 1.0),
        roughness=0.86,
        bump_strength=0.45,
        noise_scale=6.0,
    )
    mat_bronze = scene_kit.make_painterly_mat(
        "Mat_Temple_Bronze",
        dark_col=(0.14, 0.08, 0.025, 1.0),
        mid_col=(0.54, 0.35, 0.11, 1.0),
        bright_col=(0.95, 0.74, 0.32, 1.0),
        roughness=0.22,
        metallic=0.88,
        bump_strength=0.16,
        noise_scale=12.0,
    )
    mat_gold = scene_kit.make_painterly_mat(
        "Mat_Gada_Gold",
        dark_col=(0.24, 0.14, 0.03, 1.0),
        mid_col=(0.78, 0.54, 0.14, 1.0),
        bright_col=(1.0, 0.88, 0.42, 1.0),
        roughness=0.20,
        metallic=0.92,
        bump_strength=0.12,
        noise_scale=14.0,
    )
    mat_jungle = scene_kit.make_painterly_mat(
        "Mat_Corridor_Jungle",
        dark_col=(0.018, 0.042, 0.022, 1.0),
        mid_col=(0.055, 0.115, 0.052, 1.0),
        bright_col=(0.12, 0.20, 0.085, 1.0),
        roughness=0.88,
        bump_strength=0.35,
    )
    mat_cloud = scene_kit.make_painterly_mat(
        "Mat_Storm_Thundercloud",
        dark_col=(0.028, 0.036, 0.052, 1.0),
        mid_col=(0.075, 0.095, 0.125, 1.0),
        bright_col=(0.18, 0.22, 0.28, 1.0),
        roughness=0.96,
        bump_strength=0.22,
        noise_scale=3.5,
    )
    mat_dhoti = scene_kit.make_painterly_mat(
        "Mat_Saffron_Dhoti",
        dark_col=(0.30, 0.035, 0.02, 1.0),
        mid_col=(0.80, 0.15, 0.04, 1.0),
        bright_col=(1.0, 0.48, 0.09, 1.0),
        roughness=0.50,
    )
    mat_dust = scene_kit.make_emissive_mat("Mat_Quake_Dust", (0.52, 0.58, 0.66, 1.0), strength=0.65)
    mat_bolt = scene_kit.make_emissive_mat("Mat_Storm_Lightning", (0.72, 0.88, 1.0, 1.0), strength=24.0)

    # 1. Fractured canyon floor & lush green jungle ridges along the shikhara avenue
    terrain = scene_kit.add_terrain(
        "Quake_Valley_Floor",
        size=260.0,
        subdivisions=72,
        hill_amp=4.2,
        seed=44,
        mat=mat_moss_rock,
        coll=col_env,
    )
    terrain.location = (0.0, 60.0, -14.0)

    for idx, (jx, jy, jz, jh) in enumerate((
        (-14.5, 14.0, -12.0, 14.0),
        (14.5, 18.0, -12.0, 14.5),
        (-16.0, 34.0, -12.5, 15.5),
        (15.5, 38.0, -12.5, 15.0),
        (-14.0, 56.0, -12.0, 14.5),
        (14.0, 62.0, -12.0, 15.5),
        (-17.0, 82.0, -13.0, 16.0),
        (17.0, 88.0, -13.0, 16.0),
    )):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"Corridor_Jungle_{idx:02d}",
            loc=(jx, jy, jz),
            rot_deg=(0.0, 0.0, idx * 42.0),
            target_height=jh,
            mat=mat_jungle,
            coll=col_env,
        )

    # 2. Towering staggered carved sandstone shikharas & gopurams forming a wide dramatic corridor
    tower_specs = [
        ("Shikhara_L1", (-12.5, 18.0, -11.5), 14.0, 26.0),
        ("Shikhara_R1", (12.8, 24.0, -11.5), -16.0, 27.5),
        ("Shikhara_L2", (-11.2, 38.0, -11.0), 8.0, 29.0),
        ("Shikhara_R2", (11.6, 44.0, -11.0), -11.0, 30.5),
        ("Shikhara_L3", (-12.5, 58.0, -11.5), 18.0, 31.0),
        ("Shikhara_R3", (11.0, 64.0, -11.0), -8.0, 32.0),
        ("Shikhara_L4", (-13.5, 80.0, -12.0), 10.0, 33.5),
        ("Shikhara_R4", (13.8, 86.0, -12.0), -14.0, 34.0),
        ("Shikhara_Distant_C", (0.8, 108.0, -13.0), 4.0, 36.0),
    ]
    for t_name, t_loc, t_rot, t_h in tower_specs:
        _build_shikhara_tower(
            t_name,
            t_loc,
            t_rot,
            t_h,
            stone_mat=mat_sandstone,
            moss_mat=mat_moss_rock,
            bronze_mat=mat_bronze,
            coll=col_env,
        )

    # 3. Thunderclouds & lightning fork overhead
    _build_thunderclouds(mat_cloud, mat_bolt, frames, col_sky)

    # 4. Uprooted hovering stones & streaming earthquake debris
    _build_uprooted_tectonic_debris(mat_sandstone, mat_moss_rock, mat_dust, frames, col_fx)

    # 5. Hero Hanuman weaving in horizontal forward flight gripping golden Gada at his right side
    hero_frame = max(1, min(frames, round(frames * 0.52)))
    flight_root = bpy.data.objects.new("Hanuman_Corridor_Flight", None)
    bpy.context.scene.collection.objects.link(flight_root)
    scene_kit.link_to(flight_root, col_hero)

    hanuman = scene_kit.import_hero(
        "hanuman",
        "Hero_Hanuman",
        loc=(0.0, 0.0, 0.0),
        rot_deg=(80.0, 0.0, 180.0),
        target_height=1.85,
        ground=False,
        coll=col_hero,
    )
    if hanuman:
        hanuman.parent = flight_root

    # Use target_size=1.08 and place cleanly beside Hanuman's right flank so the golden Gada silhouettes clearly
    gada = scene_kit.import_mesh(
        "SM_krk_gada",
        "Hero_Golden_Gada",
        loc=(0.68, 0.24, -0.10),
        rot_deg=(82.0, 0.0, 168.0),
        target_size=1.08,
        ground=False,
        mat=mat_gold,
        coll=col_hero,
    )
    if gada:
        gada.parent = flight_root

    dhoti_tail = _build_dhoti_ribbon(mat_dhoti, col_hero, frames)
    dhoti_tail.parent = flight_root
    dhoti_tail.location = (0.0, -0.52, 0.12)

    # Weaving S-curve flight path between staggered L/R sandstone shikharas
    flight_pts = [
        Vector((-2.2, 4.0, 4.2)),
        Vector((2.1, 18.5, 5.4)),
        Vector((-1.6, 33.5, 4.8)),   # hero_frame: banking through the wide shikhara corridor
        Vector((2.2, 48.5, 6.2)),
        Vector((-0.5, 64.0, 7.4)),
    ]
    bank_angles = [-14.0, 16.0, -15.0, 14.0, -6.0]
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        pos = _catmull_rom(flight_pts, t)
        pos_next = _catmull_rom(flight_pts, min(1.0, t + 0.02))
        fwd = pos_next - pos
        pitch = math.degrees(math.atan2(fwd.z, max(0.01, fwd.y))) * 0.72
        yaw = -math.degrees(math.atan2(fwd.x, max(0.01, fwd.y))) * 0.65
        b_idx = min(len(bank_angles) - 2, int(t * (len(bank_angles) - 1)))
        b_u = t * (len(bank_angles) - 1) - b_idx
        bank = bank_angles[b_idx] + (bank_angles[b_idx + 1] - bank_angles[b_idx]) * b_u

        flight_root.location = pos
        flight_root.rotation_euler = Euler((math.radians(pitch), math.radians(bank), math.radians(yaw)), "XYZ")
        flight_root.keyframe_insert("location", frame=f)
        flight_root.keyframe_insert("rotation_euler", frame=f)

    # 6. Lighting: Overcast slate key + crisp bronze crown & Gada speculars
    scene_kit.add_sun(
        "Overcast_Slate_Key",
        rot_deg=(50.0, -22.0, 148.0),
        energy=3.6,
        color=(0.76, 0.84, 0.96),
        angle_deg=14.0,
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Storm_Sky_SoftFill",
        loc=(-12.0, 26.0, 24.0),
        target=(0.0, 34.0, 4.0),
        energy=2600.0,
        size=16.0,
        color=(0.68, 0.78, 0.92),
        coll=col_lit,
    )
    scene_kit.add_area_light(
        "Corridor_Bronze_Specular_Rim",
        loc=(14.0, 42.0, 15.0),
        target=(0.0, 32.0, 5.0),
        energy=3000.0,
        size=9.0,
        color=(1.0, 0.74, 0.36),
        coll=col_lit,
    )

    crown_spec = scene_kit.add_point_light(
        "Hanuman_Bronze_Crown_Spec",
        loc=(1.0, 4.0, 6.2),
        energy=560.0,
        color=(1.0, 0.78, 0.38),
        radius=0.55,
        coll=col_lit,
    )
    for f in range(1, frames + 1, max(1, frames // 8)):
        t = (f - 1) / max(1, frames - 1)
        p = _catmull_rom(flight_pts, t)
        crown_spec.location = (p.x + 1.15, p.y - 0.85, p.z + 1.45)
        crown_spec.keyframe_insert("location", frame=f)

    # 7. Volumetric tectonic storm dust haze
    scene_kit.add_volumetric_box(
        name="Corridor_Storm_Haze",
        loc=(0.0, 48.0, 4.0),
        scale=(58.0, 115.0, 38.0),
        density=0.0046,
        color=(0.50, 0.58, 0.68, 1.0),
        anisotropy=0.55,
        coll=col_fx,
    )

    # 8. Dynamic banked 21mm chase camera with subtle tectonic tremor
    cam_data = bpy.data.cameras.new("CON0044_BankedChaseCam")
    cam_data.lens = 21.0
    cam_data.clip_start = 0.2
    cam_data.clip_end = 500.0
    cam_data.dof.use_dof = True
    cam_data.dof.aperture_fstop = 4.0
    cam_data.dof.focus_distance = 4.5

    cam = bpy.data.objects.new("CON0044_BankedChaseCam", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    rng_cam = random.Random(4499)
    for f in range(1, frames + 1):
        t = (f - 1) / max(1, frames - 1)
        h_pos = _catmull_rom(flight_pts, t)
        h_ahead = _catmull_rom(flight_pts, min(1.0, t + 0.08))
        tremor = Vector((
            rng_cam.uniform(-0.04, 0.04),
            rng_cam.uniform(-0.025, 0.025),
            rng_cam.uniform(-0.04, 0.04),
        ))
        cam_pos = h_pos + Vector((-0.65 * math.sin(t * math.pi * 2.0), -4.35, 0.75 - 0.22 * math.cos(t * math.pi * 2.0))) + tremor
        tgt_pos = h_pos.lerp(h_ahead, 0.58) + Vector((0.0, 5.0, 0.25))
        cam.location = cam_pos
        rot = (tgt_pos - cam_pos).to_track_quat("-Z", "Y").to_euler()
        roll_deg = -12.0 * math.sin(t * math.pi * 2.2)
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_deg), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)

    return hero_frame
