"""Bespoke scene module for REF-0029: Sheer Cliff Blade-Drag Dive & Walled Farmland City OTS.

Matches REF-0029_Deo7-1ts8AN.jpg & manifest spec:
- F1: Steep downward pan along sheer slate-blue-grey rocky canyon wall toward a
  bright turquoise river ribbon far below.
- F2: Overhead vertical velocity drop carving twin bright white dust-friction streaks
  and sparks as dual daggers are dragged down into the cliff stone.
- F3 (hero_frame): High-altitude OTS skydiving plunge above a densely packed walled
  terracotta-rooftop town (`SM_Dwaraka_palace_0` + `SM_Dwaraka_gopuram_0` + packed
  village rooftops) surrounded by emerald/ochre patchwork farmland fields.
"""

from __future__ import annotations

import math
import random

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

import scene_kit


def _set_constant_cuts(cam: bpy.types.Object, cut_frames: tuple[int, ...]) -> None:
    if not cam.animation_data or not cam.animation_data.action:
        return
    act = cam.animation_data.action
    fcurves = list(getattr(act, "fcurves", []))
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                fcurves.extend(getattr(bag, "fcurves", []))
    for fc_curve in fcurves:
        for kp in fc_curve.keyframe_points:
            if int(round(kp.co[0])) in cut_frames:
                kp.interpolation = "CONSTANT"


def _build_canyon_cliff_and_river(
    cliff_mat: bpy.types.Material,
    river_mat: bpy.types.Material,
    foliage_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Zone A (x=0): Sheer fractured slate-blue-grey canyon wall rising above turquoise river."""
    # Turquoise canyon river ribbon at z = 0
    bpy.ops.mesh.primitive_plane_add(size=120.0, location=(0.0, -8.0, 0.0))
    river = bpy.context.active_object
    river.name = "Canyon_Turquoise_River"
    scene_kit.link_to(river, coll)
    river.data.materials.append(river_mat)

    # Sheer rocky cliff wall along y = +4.5..+14, z = 0..72m
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=42, y_subdivisions=48, size=68.0, location=(0.0, 5.5, 34.0))
    cliff = bpy.context.active_object
    cliff.name = "Sheer_Canyon_Cliff"
    cliff.rotation_euler = (math.radians(84.0), 0.0, 0.0)
    scene_kit.link_to(cliff, coll)

    bm = bmesh.new()
    bm.from_mesh(cliff.data)
    for v in bm.verts:
        # Faceted angular rock strata ledges & vertical fractures
        crag = (
            math.sin(v.co.x * 0.45 + v.co.y * 0.22) * 1.15
            + math.cos(v.co.x * 1.35 - v.co.y * 0.85) * 0.48
            + abs(math.sin(v.co.x * 0.8 + v.co.y * 1.6)) * 0.35
        )
        v.co.z += crag
    bm.normal_update()
    bm.to_mesh(cliff.data)
    bm.free()
    cliff.data.materials.append(cliff_mat)

    # Opposite canyon lip foliage & banyan clusters lining the river edge
    for idx, (fx, fy) in enumerate([(-14.0, -14.0), (-5.0, -15.5), (6.0, -14.8), (15.0, -13.5)]):
        scene_kit.import_mesh(
            "SM_Vrindavan_banyan",
            f"River_Bank_Tree_{idx}",
            loc=(fx, fy, -0.2),
            rot_deg=(0.0, 0.0, idx * 42.0),
            target_height=6.5,
            ground=True,
            mat=foliage_mat,
            coll=coll,
        )


def _build_cliff_diver_and_streaks(
    dagger_mat: bpy.types.Material,
    streak_mat: bpy.types.Material,
    spark_mat: bpy.types.Material,
    frames: int,
    f_cut1: int,
    f_cut2: int,
    coll: bpy.types.Collection,
) -> None:
    """Hero diving down the cliff face dragging dual daggers + white friction streaks."""
    diver = scene_kit.import_hero(
        "arjuna_bare",
        "Cliff_Diver_Hero",
        loc=(0.0, 2.2, 54.0),
        rot_deg=(162.0, 0.0, 0.0),
        target_height=1.80,
        ground=False,
        coll=coll,
    )
    if diver is None:
        diver = bpy.data.objects.new("Cliff_Diver_Hero", None)
        bpy.context.scene.collection.objects.link(diver)
        scene_kit.link_to(diver, coll)

    inv_s = 1.0 / max(0.05, diver.scale[2])
    # Dual daggers held outward pressing into the rock wall
    bm_d = bmesh.new()
    for side in (-1.0, 1.0):
        mat_dg = (
            Matrix.Translation((side * 0.56 * inv_s, -0.28 * inv_s, 0.72 * inv_s))
            @ Matrix.Rotation(math.radians(side * 18.0), 4, "Z")
            @ Matrix.Diagonal((0.05 * inv_s, 0.48 * inv_s, 0.03 * inv_s, 1.0))
        )
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=mat_dg)
    m_d = bpy.data.meshes.new("Diver_Daggers_Mesh")
    bm_d.to_mesh(m_d)
    bm_d.free()
    daggers = bpy.data.objects.new("Diver_Dual_Daggers", m_d)
    bpy.context.scene.collection.objects.link(daggers)
    scene_kit.link_to(daggers, coll)
    daggers.data.materials.append(dagger_mat)
    daggers.parent = diver

    # Rapid vertical freefall down the cliff wall across F1 & F2
    for f, z_val, tilt_x in (
        (1, 55.0, 168.0),
        (f_cut1, 39.0, 162.0),
        (f_cut1 + 1, 36.0, 158.0),
        (f_cut2, 16.0, 155.0),
    ):
        fc = max(1, min(frames, f))
        diver.location = (0.0, 2.1, z_val)
        diver.rotation_euler = Euler((math.radians(tilt_x), 0.0, 0.0), "XYZ")
        diver.keyframe_insert("location", frame=fc)
        diver.keyframe_insert("rotation_euler", frame=fc)

    # Twin long white dust-friction streaks carved into the cliff rock behind the daggers
    for side in (-0.58, 0.58):
        streak = scene_kit.add_energy_trail(
            f"Friction_Streak_{side:+.2f}",
            p0=(side, 2.95, 58.0),
            p1=(side, 2.55, 14.0),
            arc_lift=0.0,
            radius=0.075,
            mat=streak_mat,
            coll=coll,
        )
        # Keep streaks trailing behind diver
        streak.scale = (1.0, 1.0, 0.18)
        streak.keyframe_insert("scale", frame=1)
        streak.scale = (1.0, 1.0, 1.0)
        streak.keyframe_insert("scale", frame=f_cut2)

    # White dust plumes & fiery blade-drag sparks erupting along cliff wall
    scene_kit.add_animated_particles(
        "Cliff_Friction_Sparks",
        count=38,
        origin_box=((-0.8, 0.8), (2.2, 3.0), (16.0, 42.0)),
        vel_range=((-1.2, 1.2), (-2.2, -0.4), (2.5, 6.5)),
        radius=0.06,
        mat=spark_mat,
        frames=frames,
        seed=2901,
        streak_scale=(0.35, 0.35, 3.2),
        coll=coll,
    )


def _build_walled_city_and_farmland(
    center_x: float,
    wall_mat: bpy.types.Material,
    roof_mat: bpy.types.Material,
    plaster_mat: bpy.types.Material,
    road_mat: bpy.types.Material,
    coll: bpy.types.Collection,
) -> None:
    """Zone B (x=180): Densely packed walled terracotta town anchored amidst patchwork farmland."""
    rng = random.Random(2929)

    # Large patchwork green farmland plane made of varied emerald/olive/ochre rectangular plots
    farm_cols = [
        (0.06, 0.24, 0.06, 1.0),
        (0.11, 0.32, 0.08, 1.0),
        (0.16, 0.28, 0.07, 1.0),
        (0.24, 0.26, 0.09, 1.0),
    ]
    farm_mats = [scene_kit.make_flat_mat(f"Mat_FarmPlot_{i}", c, roughness=0.90) for i, c in enumerate(farm_cols)]

    # Base sunlit earth ground under patchwork fields & city
    bpy.ops.mesh.primitive_plane_add(size=240.0, location=(center_x, 0.0, -0.05))
    base = bpy.context.active_object
    base.name = "Farmland_Earth_Base"
    scene_kit.link_to(base, coll)
    base.data.materials.append(road_mat)

    # Patchwork agricultural plots surrounding the walled city
    bms = [bmesh.new() for _ in farm_mats]
    for gx in range(-9, 10):
        for gy in range(-9, 10):
            px = center_x + gx * 11.5
            py = gy * 11.5
            # Skip inner city walled core (radius ~24m)
            if math.hypot(px - center_x, py) < 23.0:
                continue
            bm_sel = bms[(gx * 7 + gy * 13) % len(bms)]
            fw = rng.uniform(9.8, 10.9)
            fd = rng.uniform(9.8, 10.9)
            mat_p = Matrix.Translation((px, py, 0.02)) @ Matrix.Diagonal((fw, fd, 0.10, 1.0))
            bmesh.ops.create_cube(bm_sel, size=1.0, matrix=mat_p)

    for idx, (bm_f, mat_f) in enumerate(zip(bms, farm_mats)):
        mesh = bpy.data.meshes.new(f"Farmland_Patch_{idx}_Mesh")
        bm_f.to_mesh(mesh)
        bm_f.free()
        obj = bpy.data.objects.new(f"Farmland_Patch_{idx}", mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_f)

    # Circular/octagonal stone city perimeter walls & watchtowers
    bm_wall = bmesh.new()
    wall_r = 24.5
    wall_segs = 28
    for i in range(wall_segs):
        a = (i / wall_segs) * math.tau
        wx = center_x + math.cos(a) * wall_r
        wy = math.sin(a) * wall_r
        seg_len = wall_r * (math.tau / wall_segs) * 1.06
        mat_w = (
            Matrix.Translation((wx, wy, 1.4))
            @ Matrix.Rotation(a + math.pi * 0.5, 4, "Z")
            @ Matrix.Diagonal((seg_len, 1.25, 2.8, 1.0))
        )
        bmesh.ops.create_cube(bm_wall, size=1.0, matrix=mat_w)
        if i % 4 == 0:
            mat_t = Matrix.Translation((wx, wy, 2.2)) @ Matrix.Diagonal((2.2, 2.2, 4.4, 1.0))
            bmesh.ops.create_cube(bm_wall, size=1.0, matrix=mat_t)

    m_wall = bpy.data.meshes.new("City_Perimeter_Walls_Mesh")
    bm_wall.to_mesh(m_wall)
    bm_wall.free()
    wall_obj = bpy.data.objects.new("City_Perimeter_Walls", m_wall)
    bpy.context.scene.collection.objects.link(wall_obj)
    scene_kit.link_to(wall_obj, coll)
    wall_obj.data.materials.append(wall_mat)

    # Real UE5 central palace citadel & gopuram landmarks inside city center
    scene_kit.import_mesh("SM_Dwaraka_palace_0", "City_Central_Palace", loc=(center_x, 2.5, 0.0), rot_deg=(0, 0, 15), target_height=7.5, ground=True, coll=coll)
    scene_kit.import_mesh("SM_Dwaraka_gopuram_0", "City_Gate_Gopuram", loc=(center_x, -21.5, 0.0), rot_deg=(0, 0, 0), target_height=6.2, ground=True, coll=coll)

    # Hundreds of densely packed terracotta-roofed town houses filling the walled city
    bm_body = bmesh.new()
    bm_roof = bmesh.new()
    for ix in range(-10, 11):
        for iy in range(-10, 11):
            hx = center_x + ix * 2.1 + rng.uniform(-0.35, 0.35)
            hy = iy * 2.1 + rng.uniform(-0.35, 0.35)
            d_center = math.hypot(hx - center_x, hy)
            if d_center > 22.0 or d_center < 5.5:
                continue
            # Leave narrow cross avenues
            if abs(hx - center_x) < 1.2 or abs(hy) < 1.2:
                continue
            bw = rng.uniform(1.3, 1.9)
            bd = rng.uniform(1.3, 1.9)
            bh = rng.uniform(1.1, 2.2)
            yaw = rng.uniform(-0.18, 0.18)
            mat_b = Matrix.Translation((hx, hy, bh * 0.5)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Diagonal((bw, bd, bh, 1.0))
            bmesh.ops.create_cube(bm_body, size=1.0, matrix=mat_b)

            mat_r = Matrix.Translation((hx, hy, bh + 0.28)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Diagonal((bw * 1.12, bd * 1.12, 0.55, 1.0))
            bmesh.ops.create_cube(bm_roof, size=1.0, matrix=mat_r)

    for bm_p, name, mat_p in ((bm_body, "City_Houses_Walls", plaster_mat), (bm_roof, "City_Houses_TerracottaRoofs", roof_mat)):
        mesh = bpy.data.meshes.new(f"{name}_Mesh")
        bm_p.to_mesh(mesh)
        bm_p.free()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        scene_kit.link_to(obj, coll)
        obj.data.materials.append(mat_p)


def build(spec: dict, frames: int = 48) -> int:
    col_canyon = scene_kit.make_collection("REF0029_CanyonCliff")
    col_city = scene_kit.make_collection("REF0029_WalledCity")
    col_cast = scene_kit.make_collection("REF0029_Divers")
    col_lit = scene_kit.make_collection("REF0029_LightsCam")

    # Crisp daytime sky contrasting cool canyon overcast with sunlit farmland city
    scene_kit.setup_world_sky(
        horizon_col=(0.76, 0.86, 0.96, 1.0),
        mid_col=(0.48, 0.68, 0.92, 1.0),
        zenith_col=(0.24, 0.46, 0.82, 1.0),
        strength=1.35,
        sun_dir=(0.42, 0.48, 0.76),
        sun_col=(1.0, 0.96, 0.88, 1.0),
        sun_glow_power=20.0,
    )

    mat_cliff = scene_kit.make_painterly_mat(
        "Mat_Slate_Cliff",
        (0.24, 0.28, 0.38, 1.0),
        (0.42, 0.48, 0.62, 1.0),
        (0.58, 0.64, 0.78, 1.0),
        roughness=0.82,
        bump_strength=0.45,
        noise_scale=5.5,
    )
    mat_river = scene_kit.make_painterly_mat(
        "Mat_Turquoise_River",
        (0.08, 0.38, 0.56, 1.0),
        (0.18, 0.62, 0.78, 1.0),
        (0.42, 0.84, 0.94, 1.0),
        roughness=0.14,
        bump_strength=0.06,
    )
    mat_foliage = scene_kit.make_painterly_mat(
        "Mat_River_Emerald",
        (0.04, 0.16, 0.04, 1.0),
        (0.10, 0.34, 0.08, 1.0),
        (0.22, 0.52, 0.14, 1.0),
        roughness=0.84,
    )
    mat_dagger = scene_kit.make_flat_mat("Mat_Iron_Dagger", (0.14, 0.16, 0.20, 1.0), roughness=0.35, metallic=0.85)
    mat_streak = scene_kit.make_emissive_mat("Mat_White_Friction_Streak", (0.96, 0.98, 1.0, 1.0), strength=4.5)
    mat_spark = scene_kit.make_emissive_mat("Mat_Friction_Spark", (1.0, 0.72, 0.28, 1.0), strength=14.0)

    mat_wall = scene_kit.make_flat_mat("Mat_City_StoneWall", (0.58, 0.50, 0.40, 1.0), roughness=0.86)
    mat_roof = scene_kit.make_painterly_mat(
        "Mat_Terracotta_Roof",
        (0.44, 0.15, 0.07, 1.0),
        (0.66, 0.26, 0.12, 1.0),
        (0.82, 0.38, 0.18, 1.0),
        roughness=0.76,
    )
    mat_plaster = scene_kit.make_flat_mat("Mat_Town_Plaster", (0.82, 0.74, 0.62, 1.0), roughness=0.84)
    mat_road = scene_kit.make_flat_mat("Mat_Farmland_Road", (0.48, 0.40, 0.26, 1.0), roughness=0.92)

    f_cut1 = max(2, round(frames * 0.32))
    f_cut2 = max(f_cut1 + 2, round(frames * 0.64))
    hero_frame = max(f_cut2 + 2, min(frames - 1, round(frames * 0.86)))

    _build_canyon_cliff_and_river(mat_cliff, mat_river, mat_foliage, col_canyon)
    _build_cliff_diver_and_streaks(mat_dagger, mat_streak, mat_spark, frames, f_cut1, f_cut2, col_cast)

    city_x = 180.0
    _build_walled_city_and_farmland(city_x, mat_wall, mat_roof, mat_plaster, mat_road, col_city)

    # High-altitude OTS skydiver plunging above the walled terracotta town in F3
    skydiver = scene_kit.import_hero(
        "arjuna",
        "HighAlt_Skydiver_OTS",
        loc=(city_x - 1.2, -13.5, 58.0),
        rot_deg=(118.0, 12.0, -14.0),
        target_height=1.80,
        ground=False,
        coll=col_cast,
    )
    if skydiver is not None:
        scene_kit.key_transform(
            skydiver,
            f_cut2 + 1,
            frames,
            loc_start=(city_x - 1.1, -14.0, 58.5),
            loc_end=(city_x - 0.6, -12.0, 49.0),
            rot_start_deg=(116.0, 10.0, -14.0),
            rot_end_deg=(124.0, 16.0, -8.0),
        )

    # Crisp daylight sun casting clear terracotta & wall shadows across the farmland town
    scene_kit.add_sun("Daylight_Sun", rot_deg=(42.0, 22.0, -48.0), energy=5.8, color=(1.0, 0.96, 0.88), angle_deg=1.8, coll=col_lit)
    scene_kit.add_area_light(
        "Canyon_Ambient_Fill",
        loc=(-12.0, -18.0, 45.0),
        target=(0.0, 2.0, 28.0),
        energy=1200.0,
        size=18.0,
        color=(0.74, 0.84, 1.0),
        coll=col_lit,
    )

    # 3-Beat Vertical Dive Camera (F1 steep cliff abyss -> F2 blade drag chase -> F3 skydiving city OTS)
    cam_data = bpy.data.cameras.new("Hero_Cam_REF0029")
    cam_data.clip_start = 0.1
    cam_data.clip_end = 500.0
    cam = bpy.data.objects.new("Hero_Cam_REF0029", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    scene_kit.link_to(cam, col_lit)
    bpy.context.scene.camera = cam

    cam_beats = [
        # F1: Steep downward pan along sheer grey rocky cliff toward turquoise river below
        (1,          Vector((-2.6, -10.5, 56.0)), Vector((0.4,  2.5,  6.0)), 26.0, -4.0),
        (f_cut1,     Vector((-2.4,  -9.2, 42.0)), Vector((0.2,  2.0,  2.0)), 26.0, -2.0),
        # F2: Overhead vertical velocity chase as diver drags dual daggers carving white streaks
        (f_cut1 + 1, Vector((-1.9,  -4.6, 40.5)), Vector((0.0,  2.2, 34.5)), 24.0,  6.0),
        (f_cut2,     Vector((-1.8,  -4.4, 21.0)), Vector((0.0,  2.2, 15.0)), 24.0,  8.0),
        # F3: High-altitude skydiving OTS above walled terracotta town & patchwork farmland
        (f_cut2 + 1, Vector((city_x - 2.4, -15.4, 60.2)), Vector((city_x + 0.5, -1.0, 2.0)), 22.0, -6.0),
        (frames,     Vector((city_x - 1.8, -13.2, 50.8)), Vector((city_x + 0.8,  1.5, 2.0)), 22.0, -4.0),
    ]
    for f, pos, tgt, lens_mm, roll_d in cam_beats:
        fc = max(1, min(frames, f))
        cam.location = pos
        rot = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        cam.rotation_euler = (rot.to_matrix() @ Matrix.Rotation(math.radians(roll_d), 3, "Z")).to_euler()
        cam.keyframe_insert("location", frame=fc)
        cam.keyframe_insert("rotation_euler", frame=fc)
        cam_data.lens = lens_mm
        cam_data.keyframe_insert("lens", frame=fc)

    _set_constant_cuts(cam, (f_cut1, f_cut2))
    return hero_frame
